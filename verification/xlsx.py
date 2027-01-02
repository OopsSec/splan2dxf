"""Export workbooks in Chromium from the generated website and standalone viewer."""
import argparse
from contextlib import contextmanager
import csv
import functools
import http.server
import io
import os
from pathlib import Path
import threading
import xml.etree.ElementTree as ET
import zipfile

import ezdxf
from playwright.sync_api import expect, sync_playwright

from dxf_regression import check_reference
from fixtures import BOX, label, line, page, part, points, project, text
from viewer import Local, open_file


def placed_part(ref, value, slot=0, visible=True):
    # Give each test part its own label position, including repeated references.
    box = points(*[(x + slot % 10 * 250, y + slot // 10 * 200) for x, y in BOX])
    return (part(visible).replace(points(*BOX), box).replace(text("K8"), text(ref))
            .replace(text("24 В"), text(value)))


def workbook(tab, expected_reviews=None):
    with tab.expect_download() as result:
        tab.click("#save-xlsx")
    assert result.value.suggested_filename.endswith(".xlsx")
    with zipfile.ZipFile(result.value.path()) as book:
        assert book.testzip() is None
        sheet = ET.fromstring(book.read("xl/worksheets/sheet1.xml"))
        counts = ET.fromstring(book.read("xl/worksheets/sheet2.xml"))
    assert counts.find(".//{*}f") is None
    groups = counts.findall("{*}sheetData/{*}row")[1:]
    assert sum(int(r.find("{*}c[4]/{*}v").text) if r.find("{*}c[4]/{*}v") is not None
               else 1 for r in groups) == len(sheet.findall("{*}sheetData/{*}row")) - 1
    if expected_reviews is not None:
        assert ["".join(row.findall("{*}c")[5].itertext()) for row in groups] == expected_reviews
    assert sheet.find(".//{*}f") is None
    rows = []
    for row in sheet.findall("{*}sheetData/{*}row"):
        cells = {}
        for cell in row.findall("{*}c"):
            cells[cell.get("r").rstrip("0123456789")] = "".join(cell.itertext())
        rows.append([cells.get(col, "") for col in "ABCDEFG"])
    assert sheet.find("{*}autoFilter").get("ref") == f"A1:G{len(rows)}"
    return rows[0], rows[1:]


def check_variants(tab, lang):
    tab.wait_for_selector("#drawing[open] #save-xlsx:enabled")
    expect(tab.locator("html")).to_have_attribute("lang", lang)
    tab.fill("#print-range", "3,1,3")
    header, rows = workbook(tab)
    assert header[2] == {"en": "Reference", "de": "Kennzeichen", "ru": "Обозначение"}[lang]
    assert [r[0] for r in rows] == ["3"] * 3 + ["1"] * 3, rows
    assert [r[3] for r in rows if r[2] == "R1"] == ["680 Ω", "330 Ω"], rows
    assert all(not r[6] for r in rows), rows  # Reuse on another sheet is valid.
    expect(tab.locator("#export-status a")).to_be_visible()
    tab.fill("#print-range", "4")
    expect(tab.locator("#save-xlsx")).to_be_disabled()
    expect(tab.locator("#export-status a")).to_have_count(0)


def check_fields(tab):
    literal = part().replace(text("K8"), text("0008")).replace(text("24 В"), text("=1+1"))
    open_file(tab, project(page(literal, literal, part(visible=False)), page(line())))
    tab.fill("#print-range", "1")
    header, rows = workbook(tab)
    assert len(rows) == 3
    assert all(r[2:4] == ["0008", "=1+1"] and r[6] for r in rows[:2]), rows
    assert rows[2][2:5] == ["", "", ""] and not rows[2][6], rows
    assert all(name in rows[2][5] for name in header[2:4]), rows
    tab.click("#parts-toggle")
    expect(tab.locator("#count-issues")).to_have_text("3")
    expect(tab.locator("#count-good")).to_have_text("0")
    tab.check("#count-flag")
    expect(tab.locator("#count-body tr.check")).to_have_count(3)
    tab.fill("#print-range", "2")
    expect(tab.locator("#count-message")).to_have_text(tab.locator("#export-status").get_attribute("data-empty"))
    expect(tab.locator("#save-xlsx")).to_be_disabled()
    tab.click("#parts-toggle")
    tab.click("#save-xlsx")
    status = tab.locator("#export-status")
    expect(status).to_have_text(status.get_attribute("data-empty"))
    expect(status.locator("a")).to_have_count(0)


def check_archive(tab):
    with tab.expect_download() as result:
        tab.click("#save-selection")
    assert result.value.suggested_filename.endswith(".zip")
    with zipfile.ZipFile(result.value.path()) as archive:
        names = archive.namelist()
        assert names == ["Sheet_003.dxf", "Sheet_001.dxf"], names
        assert archive.testzip() is None
        for name, value in zip(names, ["680 Ω", "330 Ω"]):
            data = archive.read(name)
            doc = ezdxf.read(io.StringIO(data.decode("utf-8"), newline=None))
            audit = doc.audit()
            assert not audit.errors and not audit.fixes, (name, audit.errors, audit.fixes)
            labels = [e.dxf.text for e in doc.modelspace().query("TEXT")]
            assert labels.count("R1") == 1, (name, labels)
            assert [t for t in labels if t.endswith(" Ω")] == [value], (name, labels)
            check_reference(name.replace("Sheet_", "variants_"), data)


def check_downloads(tab, query="R1"):
    tab.click("#pick-sheets")
    tab.click("#pick-none")
    for i in [2, 0]:
        tab.locator("#pick-list label").nth(i).click()
    tab.click("#pick-apply")
    expect(tab.locator("#print-range")).to_have_value("3,1")
    expect(tab.locator("#count-good")).to_have_text("6")
    expect(tab.locator("#count-total")).to_have_text("6")
    tab.fill("#count-find", query)
    expect(tab.locator("#count-body tr")).to_have_count(2)
    expect(tab.locator("#count-filter-note")).to_be_visible()
    expect(tab.locator("#count-body td:nth-child(1)")).to_have_text(["3", "1"])
    expect(tab.locator("#count-body td:nth-child(2)")).to_have_text(["R1", "R1"])
    values = tab.locator("#count-body td:nth-child(3)")
    expect(values).to_have_text(["680 Ω", "330 Ω"])
    for cell in values.all():
        expect(cell).to_be_visible()
    _, rows = workbook(tab)
    # The text filter narrows the view only. Both files must still cover both complete sheets.
    assert [(r[0], r[2], r[3]) for r in rows] == [
        (number, ref, value)
        for number, rating in [("3", "680 Ω"), ("1", "330 Ω")]
        for ref, value in [("S1", "Ключ"), ("R1", rating), ("VD1", "Красный")]
    ], rows
    references = tab.locator("#count-body td:nth-child(2) button")
    expect(references).to_have_text(["R1", "R1"])
    references.first.click()
    expect(tab.locator("#sheet")).to_have_value("2")
    expect(tab.locator("#print-range")).to_have_value("3,1")
    expect(tab.locator("#match")).to_have_text("1 / 1")
    check_archive(tab)
    tab.click("#parts-toggle")
    expect(tab.locator("#count-body tr")).to_have_count(2)
    expect(references.first).to_be_focused()
    expect(tab.locator("#count-find")).to_have_value(query)
    tab.click("#count-reset")
    expect(tab.locator("#count-body tr")).to_have_count(6)


def check_reasons(tab, lang):
    # A numeric duplicate with DNP has three warnings but contributes to just one filter.
    duplicate, unusual, missing, hidden, uncertain = {
        "en": ("Duplicate reference", "Check reference", "Missing value", "Hidden fields", "Check value"),
        "de": ("Kennzeichen doppelt", "Kennzeichen prüfen", "Wert fehlt", "Ausgeblendete Felder", "Wert prüfen"),
        "ru": ("Повтор обозначения", "Уточните обозначение", "Нет значения", "Скрытые поля", "Уточните значение"),
    }[lang]

    first = page(placed_part("0008", "DNP", 1), placed_part("0008", "TBD", 2),
                 placed_part("0099", "", 3), placed_part("V1", "", 4),
                 placed_part("SECRET1", "SECRET2", visible=False), part())
    second = page(placed_part("K2", "12 V"), part(visible=False))
    open_file(tab, project(first, second, page(placed_part("K3", "15 V"))))
    if not tab.locator("#parts-panel").is_visible():
        tab.click("#parts-toggle")
    tab.fill("#print-range", "1")
    expect(tab.locator("#count-total")).to_have_text("6")
    expect(tab.locator("#count-good")).to_have_text("1")
    expect(tab.locator("#count-issues")).to_have_text("5")
    reason = tab.locator("#count-reason")
    expect(reason).to_be_visible()
    options = reason.locator("option").evaluate_all("opts => opts.filter(o => o.value).map(o => [o.value, o.text])")
    assert sorted(options) == sorted([[name, f"{name} ({n})"] for name, n in
                                     [(duplicate, 2), (unusual, 1), (missing, 1), (hidden, 1)]]), options
    assert "SECRET" not in tab.locator("#count-view").text_content()
    expect(tab.locator("#count-reason-note")).to_be_visible()
    visible_warning = tab.locator("#count-body td:last-child:visible")
    reason.select_option(unusual)
    expect(tab.locator("#count-flag")).to_be_checked()
    expect(tab.locator("#count-body tr")).to_have_count(1)
    expect(tab.locator("#count-body tr")).to_contain_text("0099")
    expect(visible_warning).to_have_text(unusual + " · " + missing)
    reason.select_option(duplicate)
    expect(tab.locator("#count-body tr")).to_have_count(2)
    tab.fill("#count-find", "dnp")
    expect(tab.locator("#count-body tr")).to_have_count(1)
    expect(tab.locator("#count-body td:nth-child(3)")).to_have_text("DNP")
    expect(visible_warning).to_contain_text(" · ".join([duplicate, unusual, uncertain]))
    assert visible_warning.inner_text().strip().endswith("1")
    expect(tab.locator("#count-filter-note")).to_be_visible()
    assert tab.locator("#drawing").evaluate("el => el.scrollWidth <= el.clientWidth + 1")
    if tab.viewport_size["width"] <= 650:
        assert visible_warning.evaluate("el => el.offsetWidth >= el.parentElement.clientWidth - 1")
        assert tab.locator("#count-scroll").evaluate("el => el.scrollWidth <= el.clientWidth + 1")
    # Inspecting the drawing and returning to the same selection preserves both filters.
    expect(tab.locator("#count-body td:nth-child(2) button")).to_have_text("0008")
    tab.click("#count-body td:first-child button")
    expect(tab.locator("#parts-panel")).to_be_hidden()
    tab.click("#parts-toggle")
    expect(visible_warning).to_be_visible()
    expect(reason).to_have_value(duplicate)
    expect(tab.locator("#count-find")).to_have_value("dnp")
    expect(tab.locator("#count-body tr")).to_have_count(1)

    # Both exports include the six records on sheet 1 only, without hidden data.
    _, rows = workbook(tab, [duplicate, duplicate, unusual, missing, hidden, ""])
    assert [r[2:4] for r in rows] == [["0008", "DNP"], ["0008", "TBD"], ["0099", ""], ["V1", ""],
                                      ["", ""], ["K8", "24 В"]], rows
    assert all("SECRET" not in cell for row in rows for cell in row)
    with tab.expect_download() as result:
        tab.click("#save-parts")
    with result.value.path().open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, delimiter="," if lang == "en" else ";")
        next(reader)
        assert list(reader) == [r[:6] for r in rows]
    tab.uncheck("#count-flag")
    expect(reason).to_have_value("")
    tab.click("#count-reset")
    expect(tab.locator("#count-body tr")).to_have_count(6)
    reason.select_option(hidden)
    expect(tab.locator("#count-body tr")).to_have_count(1)
    # Changing sheets resets even a reason present on both sheets.
    tab.fill("#print-range", "2")
    expect(tab.locator("#count-total")).to_have_text("2")
    expect(reason).to_be_visible()
    expect(reason).to_have_value("")
    expect(tab.locator("#count-flag")).not_to_be_checked()
    expect(tab.locator("#count-reason-note")).to_be_hidden()
    expect(tab.locator("#count-body tr")).to_have_count(2)
    reason.select_option(hidden)
    expect(tab.locator("#count-body tr")).to_have_count(1)
    expect(tab.locator("#count-body td:nth-child(2) button")).to_have_count(0)
    tab.fill("#print-range", "3")
    expect(tab.locator("#count-good")).to_have_text("1")
    expect(tab.locator("#count-issues")).to_have_text("0")
    expect(reason).to_be_hidden()
    expect(tab.locator("#count-body tr")).to_contain_text("K3")


def check_value_search(tab):
    values = ["4,7 кОм", "4,7\u00a0кОм", "4,7\u202fкОм"]
    open_file(tab, project(page(*(placed_part(f"R{i}", v, i) for i, v in enumerate(values, 1)))))
    for query in values:
        tab.fill("#find-label", query)
        tab.press("#find-label", "Enter")
        expect(tab.locator("#match")).to_have_text("1 / 3")
    tab.fill("#find-label", "4,7кОм")
    expect(tab.locator("#next-match")).to_be_disabled()
    tab.click("#parts-toggle")
    cells = tab.locator("#count-body td:nth-child(3)")
    for query in values:
        tab.fill("#count-find", query)
        expect(cells).to_have_count(3)
        assert sorted(cells.all_text_contents()) == values
        tab.fill("#count-find", "4.7 кОм")
        expect(tab.locator("#count-empty")).to_be_visible()
    _, rows = workbook(tab)
    assert [row[3] for row in rows] == values


def check_unit_case(tab):
    values = ["1 mA", "1 MA", "1 мА", "1 МА"]
    open_file(tab, project(*(page(placed_part(f"R{i}", value, i))
                             for i, value in enumerate(values, 1))))
    tab.fill("#find-label", values[0])
    expect(tab.locator("#match")).to_have_text("1 / 2")
    tab.press("#find-case", "Space")
    expect(tab.locator("#match")).to_have_text("1 / 1")
    for i, value in enumerate(values):
        tab.fill("#find-label", value)
        tab.press("#find-label", "Enter")
        expect(tab.locator("#sheet")).to_have_value(str(i))
        expect(tab.locator("#match")).to_have_text("1 / 1")
    tab.click("#find-case")
    expect(tab.locator("#match")).to_have_text("1 / 2")
    tab.fill("#print-range", "*")
    tab.click("#parts-toggle")
    tab.fill("#count-find", "1 мА")
    cells = tab.locator("#count-body td:nth-child(3)")
    expect(cells).to_have_count(2)
    tab.click("#count-case")
    expect(cells).to_have_text(["1 мА"])
    tab.fill("#count-find", "1 МА")
    expect(cells).to_have_text(["1 МА"])
    tab.click("#count-reset")
    expect(tab.locator("#count-case")).to_have_attribute("aria-pressed", "false")
    expect(cells).to_have_count(4)


def check_exact_search(tab):
    # A comma can be a literal part of a label or a separator added by Counts.
    group = [placed_part(f"R{n}", "47 Ω", n) for n in range(1, 17)]
    first = page(*group, placed_part("R1, R2", "470 Ω", 17), placed_part("R100", "1 MA", 18))
    second = page(placed_part("R1", "47\u202fΩ", 1), placed_part("R10", "1 mA", 2))
    open_file(tab, project(first, second))
    tab.fill("#find-label", "r1")
    expect(tab.locator("#match")).to_have_text("1 / 12")
    tab.press("#find-exact", "Space")
    expect(tab.locator("#match")).to_have_text("1 / 2")
    expect(tab.locator("#match-detail")).to_have_text("47 Ω")
    tab.click("#next-match")
    expect(tab.locator("#sheet")).to_have_value("1")
    assert tab.text_content("#match-detail") == "47\u202fΩ"
    tab.uncheck("#all-sheets")
    expect(tab.locator("#match")).to_have_text("1 / 1")
    tab.click("#find-case")
    expect(tab.locator("#match")).not_to_contain_text("/")
    expect(tab.locator("#match-detail")).to_be_hidden()
    tab.fill("#find-label", "R1")
    check_highlight(tab, "R1")
    tab.fill("#find-label", "1 mA")
    expect(tab.locator("#match-detail")).to_have_text("R10")
    tab.fill("#print-range", "*")
    tab.click("#parts-toggle")
    tab.fill("#count-find", "r1")
    tab.click("#count-exact")
    hits = tab.locator("#count-body .search-hit")
    expect(hits).to_have_text(["R1", "R1"])
    expect(tab.locator("#count-matched")).to_have_text("2 / 5")
    expect(tab.locator("#count-body td:nth-child(4)")).to_have_text(["16", "1"])
    tab.fill("#count-find", "R1, R2")
    expect(tab.locator("#count-body tr")).to_have_count(1)
    expect(hits).to_have_text(["R1, R2"])
    tab.fill("#count-find", "47 Ω")
    expect(hits).to_have_text(["47 Ω", "47 Ω"])
    tab.fill("#count-find", "R15")
    expect(hits).to_have_text(["R15"])
    hits.press("Enter")
    check_highlight(tab, "R15")
    tab.click("#parts-toggle")
    expect(hits).to_be_focused()
    _, records = workbook(tab)
    assert len(records) == 20
    tab.click("#count-reset")
    expect(tab.locator("#count-exact")).to_have_attribute("aria-pressed", "false")
    expect(hits).to_have_count(0)
    open_file(tab, project(first))
    for name in ("find-case", "find-exact", "count-case", "count-exact"):
        expect(tab.locator("#" + name)).to_have_attribute("aria-pressed", "false")


def check_pages(tab):
    different = [placed_part(f"R{n}", str(n), n) for n in range(3, 43)]
    open_file(tab, project(page(placed_part("R1", "330 Ω", 1), placed_part("R2", "330 Ω", 2),
                                *different, part(visible=False))))
    tab.click("#parts-toggle")
    expect(tab.locator("#count-good")).to_have_text("42")
    expect(tab.locator("#count-issues")).to_have_text("1")
    expect(tab.locator("#count-body tr")).to_have_count(40)
    expect(tab.locator("#count-body tr:first-child td:nth-child(4)")).to_have_text("2")
    expect(tab.locator("#count-body tr:first-child td:nth-child(2) button")).to_have_text(["R1", "R2"])
    _, rows = workbook(tab)
    assert len(rows) == 43
    tab.click("#count-next")
    expect(tab.locator("#count-body tr")).to_have_count(2)
    tab.check("#count-flag")
    expect(tab.locator("#count-body tr")).to_have_count(1)
    expect(tab.locator("#count-nav")).to_be_hidden()
    tab.fill("#count-find", "not present")
    expect(tab.locator("#count-empty")).to_be_visible()
    tab.click("#count-reset")
    expect(tab.locator("#count-body tr")).to_have_count(40)


def check_large_group(tab):
    items = [placed_part(f"R{n}", "47 Ω", n) for n in range(1, 26)]
    open_file(tab, project(page(*items)))
    if not tab.locator("#parts-panel").is_visible():
        tab.click("#parts-toggle")
    expect(tab.locator("#count-total")).to_have_text("25")
    cell = tab.locator("#count-body td:nth-child(2)")
    links = cell.locator("button[data-part]")
    expect(links).to_have_count(12)
    expect(cell.locator("output")).to_have_text("1–12 / 25")
    assert tab.locator("#count-scroll").evaluate("el => el.scrollWidth <= el.clientWidth + 1")
    cell.locator(".ref-nav button").last.click()
    expect(links.first).to_have_text("R13")
    links.nth(2).press("Enter")
    check_highlight(tab, "R15")
    tab.click("#parts-toggle")
    expect(links.nth(2)).to_be_focused()
    expect(links.nth(2)).to_have_text("R15")
    # Open the old row before the delayed search can redraw it. On return the
    # new query wins over the saved group page and the old button's focus.
    links.first.evaluate("""button => {
        const search = document.querySelector("#count-find");
        search.value = "r25";
        search.dispatchEvent(new Event("input", {bubbles:true}));
        button.click();
    }""")
    check_highlight(tab, "R13")
    tab.click("#parts-toggle")
    expect(links).to_have_text(["R25"])
    tab.fill("#count-find", "r15")
    expect(links.nth(2)).to_have_text("R15")
    tab.fill("#count-find", "r25")
    expect(links).to_have_text(["R25"])
    expect(cell.locator("output")).to_have_text("25–25 / 25")
    _, data = workbook(tab)
    assert len(data) == 25


def check_highlight(tab, ref, occurrence=0, counter="1 / 1"):
    # Read the displayed blob independently of the SVG download.
    expect(tab.locator("#match")).to_have_text(counter)
    with tab.expect_download() as marked:
        tab.locator("#drawing-image").evaluate("""img => {
            const a = document.createElement("a");
            a.href = img.src;
            a.download = "preview.svg";
            a.click();
        }""")
    svg = ET.parse(marked.value.path()).getroot()
    target = [e for e in svg.findall("{*}text") if e.text == ref][occurrence]
    markers = [i for i, e in enumerate(svg) if e.get("fill") == "#ffdf63"]
    assert len(markers) == 1 and svg[markers[0] + 1] is target
    assert svg[markers[0]].get("transform") == target.get("transform")


def check_repeated_reference(tab):
    # A note, a nominal value and a different sheet also say R1. The parts
    # list should step between the two real R1 references on sheet 1 only.
    long = "100 kΩ ±0.1% 0.25 W 0805 RMCF0805FT100K"
    code = "W" * 72
    first = page(label("R1"), placed_part("R1", code, 1), placed_part("R1", long, 2),
                 placed_part("R10", "R1", 3))
    open_file(tab, project(first, page(placed_part("R1", "220 Ω", 1))))
    if not tab.locator("#parts-panel").is_visible():
        tab.click("#parts-toggle")
    tab.fill("#print-range", "*")
    expect(tab.locator("#count-total")).to_have_text("4")
    tab.fill("#count-find", "RMCF0805")
    ref = tab.locator("#count-body button[data-part]")
    expect(ref).to_have_text(["R1"])
    ref.press("Enter")
    detail = tab.locator("#match-detail")
    for index, value in ((2, long), (1, code)):
        check_highlight(tab, "R1", index, f"{index} / 2")
        expect(detail).to_have_text(value)
        expect(tab.locator("#sheet")).to_have_value("0")
        for el in (detail, tab.locator("#drawing")):
            assert el.evaluate("el => el.scrollWidth <= el.clientWidth + 1")
        assert detail.evaluate("el => el.scrollHeight <= el.clientHeight + 1")
        tab.click("#next-match")
    expect(detail).to_have_text(long)
    tab.press("#find-label", "Shift+Enter")
    expect(detail).to_have_text(code)
    tab.click("#parts-toggle")
    expect(ref).to_be_focused()
    expect(tab.locator("#count-find")).to_have_value("RMCF0805")
    expect(tab.locator("#print-range")).to_have_value("*")
    _, rows = workbook(tab)
    assert [row[3] for row in rows if row[2] == "R1"] == [code, long, "220 Ω"]


def check_long_hint(tab):
    long = "W" * 2048
    open_file(tab, project(page(placed_part("R1", long, 1), placed_part("R2", "470 Ω", 2))))
    if tab.locator("#parts-panel").is_visible():
        tab.click("#parts-toggle")
    tab.fill("#find-label", "R")
    tab.press("#find-label", "Enter")
    hint = tab.locator("#match-detail")
    expect(hint).to_have_text(long)
    expect(hint).to_have_attribute("tabindex", "0")
    assert hint.evaluate("""e => e.scrollHeight > e.clientHeight && e.clientHeight <= innerHeight * .22 + 1
        && e.scrollWidth <= e.clientWidth + 1""")
    assert tab.locator("#paper").bounding_box()["y"] < tab.viewport_size["height"]
    hint.focus()
    hint.evaluate("e => e.scrollTop = e.scrollHeight")
    assert hint.evaluate("e => e.scrollTop > 0")
    tab.click("#next-match")
    expect(hint).to_have_text("470 Ω")
    assert hint.get_attribute("tabindex") is None
    tab.click("#prev-match")
    expect(hint).to_have_text(long)
    assert hint.evaluate("e => e.scrollTop == 0")


def check_mixed_references(tab):
    # Two interleaved sets of duplicates. Ignore the caption, the R10 value
    # and the same reference on the second sheet, even in reversed order.
    first = page(label("R1"), placed_part("R1", "10 Ω", 1), placed_part(" r1 ", "15 Ω", 2),
                 placed_part("R10", "R1", 3), placed_part("r1", "22 Ω", 4),
                 placed_part("R10", "100 kΩ", 5))
    open_file(tab, project(first, page(placed_part("R1", "220 Ω", 1))))
    if not tab.locator("#parts-panel").is_visible():
        tab.click("#parts-toggle")
    tab.fill("#print-range", "2,1")
    expect(tab.locator("#count-total")).to_have_text("6")
    expect(tab.locator("#count-issues")).to_have_text("5")
    _, rows = workbook(tab)
    assert [r[2] for r in rows] == ["R1", "R1", " r1 ", "R10", "r1", "R10"]
    assert [bool(r[6]) for r in rows] == [False, True, True, True, True, True]
    tab.fill("#count-find", "15 Ω")
    button = tab.locator("#count-body button[data-part]")
    expect(button).to_have_count(1)
    button.press("Enter")
    for n, ref, value in [(2, " r1 ", "15 Ω"), (3, "r1", "22 Ω"), (1, "R1", "10 Ω")]:
        check_highlight(tab, ref, int(ref == "R1"), f"{n} / 3")
        expect(tab.locator("#find-label")).to_have_value(ref)
        expect(tab.locator("#match-detail")).to_have_text(value)
        expect(tab.locator("#sheet")).to_have_value("0")
        tab.click("#next-match")
    # A new query wins over an immediate arrow press on the old group.
    tab.evaluate("""() => {
        const field = document.getElementById("find-label");
        field.value = "100 kΩ";
        field.dispatchEvent(new Event("input", {bubbles: true}));
        document.getElementById("prev-match").click();
    }""")
    check_highlight(tab, "100 kΩ")
    expect(tab.locator("#match-detail")).to_have_text("R10")
    tab.click("#parts-toggle")
    expect(button).to_be_focused()
    expect(tab.locator("#count-find")).to_have_value("15 Ω")


def check_part_targets(tab):
    # Rows list the parent before its child, but SVG draws the child first.
    # Both use the same reference AND value, as does a part on the other sheet.
    child = placed_part("R5", "10 Ω", 3)
    parent = placed_part("R5", "10 Ω", 4).replace(line(), child, 1)
    second = page(label("R5"), placed_part("R1", "330 Ω", 1), parent,
                  placed_part("", "12 Ω", 5), placed_part("SECRET1", "SECRET2", 6, visible=False),
                  placed_part("R2", "330 Ω", 2), placed_part("R1, R2", "15 Ω", 7))
    open_file(tab, project(page(placed_part("R5", "10 Ω")), second))
    if not tab.locator("#parts-panel").is_visible():
        tab.click("#parts-toggle")
    tab.fill("#print-range", "2,1")
    expect(tab.locator("#count-total")).to_have_text("8")
    expect(tab.locator("#count-issues")).to_have_text("5")
    refs = tab.locator("#count-body td:nth-child(2)")
    omitted = refs.filter(has_text="—")
    expect(omitted).to_have_count(2)
    expect(omitted.locator("button")).to_have_count(0)
    assert "SECRET" not in tab.locator("#count-body").inner_html()
    group = refs.first.locator("button")
    expect(group).to_have_text(["R1", "R2"])
    # Punctuation in one literal label must not create two phantom links.
    literal = refs.locator("button").filter(has_text="R1, R2")
    expect(literal).to_have_text("R1, R2")
    assert tab.locator("#count-scroll").evaluate("el => el.scrollWidth <= el.clientWidth + 1")
    for target, ref in ((group.first, "R1"), (group.last, "R2"), (literal, "R1, R2")):
        target.press("Enter")
        expect(tab.locator("#sheet")).to_have_value("1")
        check_highlight(tab, ref)
        tab.click("#parts-toggle")
        expect(target).to_be_focused()

    tab.check("#count-flag")
    tab.fill("#count-find", "r5")
    expect(refs).to_have_count(2)
    buttons = refs.locator("button")
    expect(buttons).to_have_text(["R5", "R5"])
    names = [button.get_attribute("aria-label") for button in buttons.all()]
    assert names[0] != names[1] and all(name and "R5" in name and "2" in name for name in names), names
    warnings = tab.locator("#count-body td:last-child").all_inner_texts()
    assert [warning.strip()[-1:] for warning in warnings] == ["1", "2"], warnings
    for i, occurrence in enumerate((2, 1)):  # Skip the free-standing R5 at index zero.
        target = buttons.nth(i)
        target.click()
        expect(tab.locator("#sheet")).to_have_value("1")
        check_highlight(tab, "R5", occurrence, f"{i + 1} / 2")
        if i == 1:
            with tab.expect_download() as clean:
                tab.click("#save-svg")
            raw = clean.value.path().read_bytes()
            assert b"#ffdf63" not in raw and b"SECRET" not in raw
            labels = ET.fromstring(raw).findall("{*}text")
            assert len({e.get("transform") for e in labels if e.text == "R5"}) == 3
        tab.click("#parts-toggle")
        expect(target).to_be_focused()
        expect(tab.locator("#count-flag")).to_be_checked()
        expect(tab.locator("#count-find")).to_have_value("r5")
        expect(tab.locator("#print-range")).to_have_value("2,1")


def check_navigation(tab):
    def resistor(n):
        return placed_part(f"R{n}", f"{n} Ω", n)

    first = page(resistor(1))
    second = page(label("R7"), resistor(7), resistor(10), resistor(11), part(),
                  *(resistor(n) for n in range(20, 75)), resistor(1))
    open_file(tab, project(first, second))
    if not tab.locator("#parts-panel").is_visible():
        tab.click("#parts-toggle")
    tab.fill("#print-range", "2,1")
    expect(tab.locator("#count-total")).to_have_text("61")
    # A free-standing R7 caption comes before the real part.
    part_links = tab.locator("#count-body td:nth-child(2)")
    part_links.get_by_text("R7", exact=True).click()
    check_highlight(tab, "R7", occurrence=1)
    tab.click("#parts-toggle")
    expect(tab.locator("#count-view")).to_be_visible()
    tab.fill("#count-find", "r")
    expect(tab.locator("#count-position")).to_have_text("1–40 / 60")
    tab.click("#count-next")
    position = tab.locator("#count-position")
    expect(position).to_have_text("41–60 / 60")
    target = part_links.get_by_text("R1", exact=True).first
    target.scroll_into_view_if_needed()
    target.focus()
    scroll = tab.locator("#count-scroll")
    offset = scroll.evaluate("el => el.scrollTop")
    assert offset > 0
    tab.keyboard.press("Enter")
    expect(tab.locator("#sheet")).to_have_value("1")
    expect(tab.locator("#print-range")).to_have_value("2,1")
    check_highlight(tab, "R1")
    expect(tab.locator("#paper")).not_to_have_attribute("data-zoom", "0")

    with tab.expect_download() as clean:
        tab.click("#save-svg")
    raw = clean.value.path().read_bytes()
    assert b"#ffdf63" not in raw
    assert [e.text for e in ET.fromstring(raw).findall("{*}text") if e.text.startswith("R1")] == ["R10", "R11", "R1"]
    tab.uncheck("#all-sheets")
    tab.fill("#find-label", "r1")
    expect(tab.locator("#match")).to_have_text("1 / 3")
    tab.click("#parts-toggle")
    expect(target).to_be_focused()
    expect(position).to_have_text("41–60 / 60")
    expect(tab.locator("#count-find")).to_have_value("r")
    expect(tab.locator("#print-range")).to_have_value("2,1")
    assert abs(scroll.evaluate("el => el.scrollTop") - offset) <= 1


def check_full(tab, lang, base):
    check_variants(tab, lang)
    if not base:
        check_fields(tab)
        check_exact_search(tab)
        check_unit_case(tab)
        check_value_search(tab)
        check_pages(tab)
        check_large_group(tab)
        return
    parts_route = {"en": "splan-to-excel/", "ru": "ru/splan-v-excel/", "de": "de/splan-stueckliste/"}
    tab.goto(base + parts_route[lang])
    assert tab.evaluate("document.documentElement.scrollWidth <= innerWidth")
    tab.click("#demo" if tab.viewport_size["width"] < 741 else "#variants")
    tab.wait_for_selector("#drawing[open] #save-xlsx:enabled")
    expect(tab.locator("#print-range")).to_have_value("*")
    _, data = workbook(tab)
    assert len(data) == 9
    expect(tab.locator("#count-total")).to_have_text("9")
    expect(tab.locator("#save-cad")).to_be_hidden()
    tab.click("#pick-sheets")
    tab.click("#pick-none")
    expect(tab.locator("#pick-apply")).to_be_disabled()
    tab.click("#pick-cancel")
    expect(tab.locator("#print-range")).to_have_value("*")
    check_downloads(tab, "r1")
    tab.click("#share-example")
    assert tab.input_value("#share-url").endswith(parts_route[lang] + "#sheets")
    tab.click("#share-close")


@contextmanager
def serve(root):
    if root.is_file():
        yield None
        return
    handler = functools.partial(Local, directory=root)
    with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            yield f"http://127.0.0.1:{server.server_port}/"
        finally:
            server.shutdown()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, nargs="?", default=Path("build/pages"),
                        help="Site directory or an extracted SPlanViewer.html")
    parser.add_argument("--downloads", action="store_true", help="Run only the publication check")
    args = parser.parse_args()
    root = args.path.resolve(strict=True)
    viewer = root / "SPlanViewer.html" if root.is_dir() else root
    routes = [("en", "spl8-viewer/", 1366), ("de", "de/spl8-oeffnen/", 320), ("ru", "ru/otkryt-spl8/", 390)]
    if args.downloads:
        routes = [("ru", "ru/splan-v-excel/", 390)]
    expect.set_options(timeout=25000)
    with serve(root) as base, sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"), args=["--disable-webgl"])
        try:
            for lang, route, width in routes:
                for origin in ([base, None] if base else [None]):
                    tab = browser.new_page(viewport=dict(width=width, height=800), has_touch=width < 600,
                                           locale=lang, offline=not origin)
                    tab.set_default_timeout(25000)
                    errors = []
                    allowed = (origin or viewer.as_uri(), "blob:", "data:")
                    tab.on("pageerror", lambda error: errors.append(str(error)))
                    tab.on("request", lambda req: errors.append(req.url) if req.method != "GET" or
                           not req.url.startswith(allowed) else None)
                    if origin:
                        tab.goto(origin + route + "#sheets")
                    else:
                        tab.goto(viewer.as_uri() + "#" + lang)
                        tab.click("#variants")
                    if args.downloads:
                        if not origin:
                            tab.click("#parts-toggle")
                        expect(tab.locator("#count-total")).to_have_text("9" if origin else "3")
                        check_downloads(tab)
                    else:
                        check_full(tab, lang, origin)
                        check_navigation(tab)
                    check_reasons(tab, lang)
                    check_part_targets(tab)
                    check_repeated_reference(tab)
                    check_mixed_references(tab)
                    check_long_hint(tab)
                    tab.close()
                    assert not errors, errors
                    print("PASS", lang, "website" if origin else viewer.name, width, "px",
                          "grouped and nested parts, review reasons, XLSX, CSV",
                          "and selected DXFs (3,1)" if args.downloads else "", flush=True)
        finally:
            browser.close()


if __name__ == "__main__":
    main()
