"""Check the standalone drawing controls in Chromium without a network."""
import csv
import os
import zipfile
from pathlib import Path
import sys

from playwright.sync_api import expect, sync_playwright

from viewer import point


def centre(tab):
    """Convert viewport centre to millimetres on the A4 example."""
    box = tab.locator("#paper").bounding_box()
    x, y = point(tab, 105, 148.5, 210, 297)
    dx = point(tab, 106, 148.5, 210, 297)[0] - x
    return ((box["x"] + box["width"] / 2 - x) / dx,
            (box["y"] + box["height"] / 2 - y) / dx)


def check(tab, width, height):
    assert tab.evaluate("document.documentElement.scrollWidth <= innerWidth")
    tab.click("#indicator")
    tab.wait_for_selector("#drawing[open] #print-sheet:enabled")
    expand = tab.locator("#expand")
    paper = tab.locator("#paper")
    normal = paper.bounding_box()["height"]
    tab.keyboard.press("f")
    expect(expand).to_have_attribute("aria-pressed", "true")
    assert paper.bounding_box()["height"] > max(normal, height * .8)
    assert tab.locator("#drawing").evaluate("d => d.scrollWidth <= d.clientWidth + 1"), width
    for key, level in [("=", 1), ("+", 2), ("-", 1), ("0", 0)]:
        tab.keyboard.press(key)
        expect(paper).to_have_attribute("data-zoom", str(level))
    tab.keyboard.press("Escape")
    expect(expand).to_have_attribute("aria-pressed", "false")
    expect(tab.locator("#drawing")).to_be_visible()
    for _ in range(2):
        tab.click("#larger")
    paper.evaluate("p => { p.scrollLeft += 27; p.scrollTop += 35; }")
    start = centre(tab)
    for _ in range(2):
        expand.click()
        now = centre(tab)
        assert max(abs(a - b) for a, b in zip(now, start)) < .4, (width, start, now)
    expand.click()
    tab.keyboard.press("Control+f")
    query = tab.locator("#find-label")
    expect(query).to_be_focused()
    tab.keyboard.type("f0-")
    expect(query).to_have_value("f0-")
    expect(expand).to_have_attribute("aria-pressed", "false")
    tab.click("#close")

    tab.click("#demo")
    tab.wait_for_selector("#drawing[open] #print-sheet:enabled")
    expand.click()
    tab.click("#measure")
    for y in (26, 60):
        (tab.touchscreen.tap if width < 600 else tab.mouse.click)(*point(tab, 14, y))
    length = tab.inner_text("#length").replace(",", ".")
    assert length.startswith("34.00"), length
    tab.keyboard.press("Escape")
    expect(tab.locator("#measure")).to_have_attribute("aria-pressed", "false")
    expect(expand).to_have_attribute("aria-pressed", "true")
    tab.keyboard.press("Escape")
    expect(expand).to_have_attribute("aria-pressed", "false")
    expand.click()
    tab.eval_on_selector("#drawing", "dialog => dialog.close()")
    tab.click("#view")
    expect(expand).to_have_attribute("aria-pressed", "false")
    tab.click("#close")

    tab.click("#variants")
    tab.wait_for_selector("#drawing[open] #print-sheet:enabled")
    tab.fill("#print-range", "3,1,3")
    with tab.expect_download() as archive:
        tab.click("#save-selection")
    with zipfile.ZipFile(archive.value.path()) as output:
        assert output.namelist() == ["Sheet_003.dxf", "Sheet_001.dxf"]
        assert output.testzip() is None
    with tab.expect_download() as parts:
        tab.click("#save-parts")
    with parts.value.path().open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f, delimiter="," if tab.locator("html").get_attribute("lang") == "en" else ";"))[1:]
    assert [r[0] for r in rows] == ["3"] * 3 + ["1"] * 3, rows
    assert [r[3] for r in rows if r[2] == "R1"] == ["680 Ω", "330 Ω"], rows
    expect(tab.locator("#export-status a")).to_be_visible()
    tab.fill("#print-range", "4")
    expect(tab.locator("#save-selection")).to_be_disabled()
    expect(tab.locator("#save-parts")).to_be_disabled()
    expect(tab.locator("#export-status a")).to_have_count(0)
    expect(tab.locator("#print-sheet")).to_be_disabled()
    expand.click()
    tab.keyboard.press("Control+p")
    expect(tab.locator("#print-range")).to_be_focused()
    expect(expand).to_have_attribute("aria-pressed", "false")
    tab.click("#compare")
    expect(expand).to_be_hidden()
    tab.keyboard.press("f")
    expect(expand).to_have_attribute("aria-pressed", "false")


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "build/pages/SPlanViewer.html"
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"), args=["--disable-webgl"])
        for lang, width, height in [("ru", 1366, 768), ("de", 390, 844), ("en", 320, 640)]:
            tab = browser.new_page(viewport=dict(width=width, height=height), offline=True,
                                   locale=lang, has_touch=width < 600)
            tab.set_default_timeout(10000)
            errors = []
            tab.on("pageerror", lambda error: errors.append(str(error)))
            tab.on("request", lambda r: errors.append(r.url)
                   if not r.url.startswith(("file:", "blob:", "data:")) else None)
            tab.goto(Path(name).resolve().as_uri() + "#" + lang)
            expect(tab.locator("html")).to_have_attribute("lang", lang)
            check(tab, width, height)
            tab.close()
            assert not errors, errors
            print("PASS", lang, width, "px, zoom centre, shortcuts, 34 mm ruler, print and comparison")
        browser.close()


if __name__ == "__main__":
    main()
