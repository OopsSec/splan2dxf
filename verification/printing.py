"""Measure the offline viewer's PDF output in Chromium after running site/build.py."""
import os
from pathlib import Path
import re

from playwright.sync_api import expect, sync_playwright

from fixtures import line, page, project
from viewer import open_file, pdf


MM = 25.4 / 72
VIEWER = Path(__file__).resolve().parents[1] / "build/pages/SPlanViewer.html"


def check_size(sheet, width, height):
    # Chromium rounds CSS page dimensions to printer units.
    actual = sheet.rect.width * MM, sheet.rect.height * MM
    assert abs(actual[0] - width) < .4 and abs(actual[1] - height) < .4, (actual, width, height)


def check_scale(tab, count, *percentages):
    # Ignore localized whitespace, decimal separators and label wording.
    summary = tab.inner_text("#print-scale").replace(",", ".")
    numbers = [float(n) for n in re.findall(r"\d+(?:\.\d+)?", summary)]
    assert numbers == [count, *percentages] and summary.count("%") == len(percentages), summary


def check_terminals(tab, scale):
    with pdf(tab) as doc:
        assert len(doc) == 1, len(doc)
        sheet = doc[0]
        check_size(sheet, 210, 297)
        assert not sheet.get_images()
        paths = [p["rect"] for p in sheet.get_drawings() if p["type"] == "s"]
        circles = [r for r in paths if abs(r.width * MM - 3 * scale) < .02
                   and abs(r.height * MM - 3 * scale) < .02]
        assert len(circles) == 2, circles
        pitch = abs(circles[1].y0 - circles[0].y0) * MM
        assert abs(pitch - 102 * scale) < .1, (pitch, 102 * scale)
        return pitch


def check_indicator(tab):
    tab.click("#indicator")
    tab.wait_for_selector("#drawing[open] #print-sheet:enabled")
    expect(tab.locator("#paper-size")).to_have_value("source")
    expect(tab.locator("#margin-setting")).to_be_hidden()
    check_scale(tab, 1, 100)
    original = check_terminals(tab, 1)
    tab.select_option("#paper-size", "a4")
    margin = tab.locator("#paper-margin")
    expect(margin).to_be_visible()
    expect(margin).to_have_value("5")
    check_scale(tab, 1, 95.24)
    fitted = check_terminals(tab, 200 / 210)
    for invalid in ("0.01", "", "-1", "50.1"):
        margin.fill(invalid)
        expect(margin).to_have_attribute("aria-invalid", "true")
        expect(tab.locator("#print-sheet")).to_be_disabled()
        expect(tab.locator("#print-output")).to_have_count(0)
        assert tab.inner_text("#print-error") and not tab.inner_text("#print-scale")
        tab.press("#paper-size", "Control+p")
        expect(margin).to_be_focused()
        margin.fill("5")
        expect(tab.locator("#print-sheet")).to_be_enabled()
        assert not margin.get_attribute("aria-invalid") and not tab.inner_text("#print-error")
    for value in (0, .1, 50, 5):
        margin.fill(str(value))
        check_terminals(tab, (210 - 2 * value) / 210)
    print(f"PASS  Terminal spacing {original:.2f} mm at source size, {fitted:.2f} mm on A4 with 5 mm margins")


def marked_project(sizes):
    # A diagonal from 10% to 90% tests scale and centring on both axes.
    return project(*(page(line((w, h), (9 * w, 9 * h), width=1), width=w, height=h) for w, h in sizes))


def check_mark(sheet, size, paper, scale):
    width, height = paper
    check_size(sheet, width, height)
    marks = [p["rect"] for p in sheet.get_drawings() if p["type"] == "s"]
    assert len(marks) == 1, marks
    dx, dy = (length * .4 * scale for length in size)
    expected = (width / 2 - dx, height / 2 - dy, width / 2 + dx, height / 2 + dy)
    actual = tuple(v * MM for v in marks[0])
    assert all(abs(a - b) < .4 for a, b in zip(actual, expected)), (size, paper, actual, expected)


def check_mixed(tab):
    large, small, portrait = (420, 297), (180, 120), (80, 140)
    open_file(tab, marked_project([large, small, portrait]))
    tab.fill("#print-range", "3,1–2,1")
    tab.select_option("#paper-size", "source")
    with pdf(tab) as doc:
        assert len(doc) == 3 and tab.inner_text("#print-note")
        for sheet, size in zip(doc, [portrait, large, small]):
            check_mark(sheet, size, size, 1)
    for stock, paper, scale, percent in (
        ("a4", (297, 210), 200 / 297, 67.34),
        ("a3", (420, 297), 287 / 297, 96.63),
        ("letter", (279.4, 215.9), 269.4 / 420, 64.14),
    ):
        tab.select_option("#paper-size", stock)
        with pdf(tab) as doc:
            assert len(doc) == 3 and not tab.inner_text("#print-note")
            check_scale(tab, 3, percent, 100)
            check_mark(doc[0], portrait, paper[::-1], 1)
            check_mark(doc[1], large, paper, scale)
            check_mark(doc[2], small, paper, 1)
    tab.fill("#print-range", "2–4")
    tab.select_option("#paper-size", "a4")
    expect(tab.locator("#print-sheet")).to_be_disabled()
    expect(tab.locator("#print-output")).to_have_count(0)
    tab.select_option("#sheet", "1")
    tab.fill("#print-range", "")
    with pdf(tab) as doc:
        assert len(doc) == 1
        check_mark(doc[0], small, (297, 210), 1)
    print("PASS  A3 landscape on A4, A3 and Letter, smaller sheets at 100%, ordered ranges")


def check_limits(tab):
    sizes = [(1, 5080), (5080, 1)]
    open_file(tab, marked_project(sizes))
    tab.fill("#print-range", "*")
    for stock in ("a4", "source"):
        tab.select_option("#paper-size", stock)
        with pdf(tab) as doc:
            assert len(doc) == 2, (stock, len(doc))
            for sheet, size, paper in zip(doc, sizes, [(210, 297), (297, 210)]):
                if stock == "source":
                    check_mark(sheet, size, size, 1)
                else:
                    check_mark(sheet, size, paper, 287 / 5080)
    print("PASS  1 × 5080 and 5080 × 1 mm sheets, two marked PDF pages at source size and on A4")


def check_batch(tab):
    # Exercise the viewer limit with varying orientations and sizes, including
    # 100 as the first selection and the same sheet repeated at the end.
    sizes = [(100 + i, 297) if i % 2 else (297, 100 + i) for i in range(100)]
    open_file(tab, marked_project(sizes))
    tab.select_option("#paper-size", "a4")
    tab.fill("#paper-margin", "5")
    tab.fill("#print-range", "100,1-99,100")
    with pdf(tab) as doc:
        assert len(doc) == 100
        for sheet, size in zip(doc, sizes[-1:] + sizes[:-1]):
            paper = (210, 297) if size[0] < size[1] else (297, 210)
            check_mark(sheet, size, paper, 287 / 297)
    print("PASS  100 sheets in selection order, alternating portrait and landscape")


def main():
    with sync_playwright() as runner:
        browser = runner.chromium.launch(executable_path=os.getenv("CHROMIUM"), args=["--disable-webgl"])
        try:
            tab = browser.new_page(offline=True)
            tab.set_default_timeout(10000)
            errors = []
            tab.on("pageerror", lambda err: errors.append(str(err)))
            tab.goto(VIEWER.as_uri() + "#ru")
            check_indicator(tab)
            check_mixed(tab)
            check_limits(tab)
            check_batch(tab)
            assert not errors, errors
        finally:
            browser.close()


if __name__ == "__main__":
    main()
