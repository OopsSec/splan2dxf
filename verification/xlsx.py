"""Export workbooks in Chromium from the generated website and standalone viewer."""
import functools
import http.server
import os
from pathlib import Path
import sys
import threading
import xml.etree.ElementTree as ET
import zipfile

from playwright.sync_api import expect, sync_playwright

from fixtures import line, page, part, project, text
from viewer import Local, open_file


def workbook(tab):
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


def check_selection(tab):
    expect(tab.locator("#count-total")).to_have_text("9")
    expect(tab.locator("#save-cad")).to_be_hidden()
    tab.click("#pick-sheets")
    tab.click("#pick-none")
    expect(tab.locator("#pick-apply")).to_be_disabled()
    tab.click("#pick-cancel")
    expect(tab.locator("#print-range")).to_have_value("*")
    tab.click("#pick-sheets")
    tab.click("#pick-none")
    for i in [2, 0]:
        tab.locator("#pick-list label").nth(i).click()
    tab.click("#pick-apply")
    expect(tab.locator("#print-range")).to_have_value("3,1")
    expect(tab.locator("#count-good")).to_have_text("6")
    tab.fill("#count-find", "r1")
    expect(tab.locator("#count-body tr")).to_have_count(2)
    expect(tab.locator("#count-filter-note")).to_be_visible()
    _, rows = workbook(tab)
    assert [r[0] for r in rows] == ["3"] * 3 + ["1"] * 3, rows
    tab.locator("#count-body tr button").first.click()
    expect(tab.locator("#sheet")).to_have_value("2")
    expect(tab.locator("#print-range")).to_have_value("3,1")
    tab.click("#parts-toggle")
    expect(tab.locator("#count-body tr")).to_have_count(2)
    tab.click("#count-reset")
    expect(tab.locator("#count-body tr")).to_have_count(6)


def check_pages(tab):
    def item(n, value):
        return part().replace(text("K8"), text(f"R{n}")).replace(text("24 В"), text(value))

    different = [item(n, str(n)) for n in range(3, 43)]
    open_file(tab, project(page(item(1, "330 Ω"), item(2, "330 Ω"), *different, part(visible=False))))
    tab.click("#parts-toggle")
    expect(tab.locator("#count-good")).to_have_text("42")
    expect(tab.locator("#count-issues")).to_have_text("1")
    expect(tab.locator("#count-body tr")).to_have_count(40)
    expect(tab.locator("#count-body tr:first-child td:nth-child(4)")).to_have_text("2")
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


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else "build/pages").resolve()
    handler = functools.partial(Local, directory=root)
    with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as server, sync_playwright() as pw:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{server.server_port}/"
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"), args=["--disable-webgl"])
        try:
            for lang, route, width in [("en", "spl8-viewer/", 1366), ("de", "de/spl8-oeffnen/", 320),
                                       ("ru", "ru/otkryt-spl8/", 390)]:
                for offline in (False, True):
                    tab = browser.new_page(viewport=dict(width=width, height=800), has_touch=width < 600,
                                           locale=lang, offline=offline)
                    tab.set_default_timeout(15000)
                    errors = []
                    tab.on("pageerror", lambda error: errors.append(str(error)))
                    tab.on("request", lambda req: errors.append(req.url) if req.method != "GET" or
                           not req.url.startswith((base, "file:", "blob:", "data:")) else None)
                    if offline:
                        tab.goto((root / "SPlanViewer.html").as_uri() + "#" + lang)
                        tab.click("#variants")
                    else:
                        tab.goto(base + route + "#sheets")
                    check_variants(tab, lang)
                    if offline:
                        check_fields(tab)
                        check_pages(tab)
                    else:
                        parts_route = {"en": "splan-to-excel/", "ru": "ru/splan-v-excel/", "de": "de/splan-stueckliste/"}
                        tab.goto(base + parts_route[lang])
                        assert tab.evaluate("document.documentElement.scrollWidth <= innerWidth")
                        tab.click("#demo" if width < 741 else "#variants")
                        tab.wait_for_selector("#drawing[open] #save-xlsx:enabled")
                        expect(tab.locator("#print-range")).to_have_value("*")
                        _, data = workbook(tab)
                        assert len(data) == 9
                        check_selection(tab)
                        tab.click("#share-example")
                        assert tab.input_value("#share-url").endswith(parts_route[lang] + "#sheets")
                    tab.close()
                    assert not errors, errors
                    print("PASS", lang, "offline" if offline else "web", width, "px, XLSX")
        finally:
            browser.close()
            server.shutdown()


if __name__ == "__main__":
    main()
