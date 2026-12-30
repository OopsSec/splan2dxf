"""Interaction checks for the DXF inventory. Requires Chromium and Playwright."""
import functools
import http.server
import os
from pathlib import Path
import threading

from playwright.sync_api import expect, sync_playwright


class Local(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def check(tab, url, width):
    tab.set_viewport_size({"width": width, "height": 850})
    tab.goto(url + "#inspect")
    compare_button = tab.locator("#compare-dxf")
    expect(compare_button).to_be_hidden()
    tab.click("#try-dxf")
    expect(compare_button).to_be_visible()
    expect(tab.locator("#dxf-actions .primary:visible")).to_have_id("compare-dxf")
    stats = tab.locator("#dxf-results dd")
    expected = ["26", "8", "2", "3", "0", "0", "2", "0", "mm"]
    expect(stats).to_have_text(expected)
    expect(tab.locator("#dxf-results")).to_be_visible()
    expect(tab.locator("#dxf-results p:visible")).to_have_count(0)
    assert tab.evaluate("document.documentElement.scrollWidth <= innerWidth")
    requests = []
    tab.on("request", lambda req: requests.append((req.method, req.url)))

    def select(data, name="схема.dxf"):
        tab.set_input_files("#dxf-input", {"name": name, "mimeType": "application/octet-stream", "buffer": data})

    for bad, name in [(b"no", "x.zip"), (b"", "x.dxf"), (b"AutoCAD Binary DXF\r\n\x1a\x00", "x.dxf")]:
        select(bad, name)
        expect(tab.locator("#dxf-status[data-error]")).to_be_visible()
        expect(tab.locator("#dxf-results")).to_be_hidden()
        expect(compare_button).to_be_hidden()
        expect(tab.locator("#dxf-actions .primary:visible")).to_have_id("choose-dxf")
    select(b"0\nSECTION\n2\nENTITIES\n0\nINSERT\n0\nIMAGE\n0\nENDSEC\n0\nEOF")
    expect(stats.first).to_have_text("2")
    expect(tab.locator("#dxf-results p:visible")).to_have_count(4)
    demo = Path("examples/demo.dxf").read_bytes()
    for _ in range(2):
        select(demo)
        expect(tab.locator("#dxf-status")).to_have_text("схема.dxf")
        expect(tab.locator("#dxf-results")).to_be_visible()
        expect(stats).to_have_text(expected)
    tab.evaluate("Object.defineProperty(navigator, 'clipboard', {value:undefined})")
    tab.click("#copy-dxf")
    expect(tab.locator("#copy-note")).to_have_text(
        "splan2dxf DXF · model=26 · text=8 · hatches=2 · groups=3 · images=0 · masks=0 · solids=2 · inserts=0 · units=mm")
    # Re-saving may change units and remove fills. After an invalid
    # comparison, a retry must still compare against the original DXF.
    delta = tab.locator("#dxf-comparison")
    second = tab.locator("#second-dxf")
    types = tab.locator("#dxf-types")

    def compare(data):
        second.set_input_files({"name": "copy.dxf", "mimeType": "application/octet-stream", "buffer": data})

    compare_button.focus()
    compare(demo)
    expect(delta).to_have_text(delta.get_attribute("data-same"))
    expect(tab.locator("#dxf-results .changed")).to_have_count(0)
    expect(types).to_be_hidden()
    expect(compare_button).to_be_focused()
    edited = b"0\nSECTION\n2\nHEADER\n9\n$INSUNITS\n70\n1\n0\nENDSEC\n0\nSECTION\n2\nENTITIES\n0\nWIPEOUT\n0\nENDSEC\n0\nEOF"
    for run in range(2):
        compare(edited)
        expect(delta).to_have_text(delta.get_attribute("data-changed"))
        expect(stats).to_have_text(["26 → 1", "8 → 0", "2 → 0", "3 → 0", "0", "0 → 1", "2 → 0", "0", "mm → in"])
        expect(tab.locator("#has-masks")).to_be_visible()
        assert tab.evaluate("document.documentElement.scrollWidth <= innerWidth")
        tab.click("#copy-dxf")
        note = tab.inner_text("#copy-note")
        assert "masks=0 → 1" in note and ".dxf" not in note
        compare(b"no")
        expect(tab.locator("#dxf-status[data-error]")).to_be_visible()
        expect(delta).to_be_hidden()
        expect(types).to_be_hidden()
        expect(tab.locator("#dxf-status")).to_contain_text("copy.dxf")
        expect(tab.locator("#dxf-status")).to_contain_text("схема.dxf")
        expect(stats).to_have_text(expected)
    select(edited)
    expect(stats.first).to_have_text("1")
    expect(delta).to_be_hidden()
    compare(demo)
    expect(stats.first).to_have_text("1 → 26")
    expect(tab.locator("#has-masks")).to_be_hidden()

    # All nine totals can remain equal despite different record types.
    def drawing(body):
        return b"0\nSECTION\n2\nENTITIES\n" + body + b"0\nENDSEC\n0\nEOF\n"

    before = drawing(b"0\nLINE\n0\nTEXT\n1\nprivate-label\n0\nARC\n67\n1\n")
    after = drawing(b"0\nARC\n0\nMTEXT\n1\nprivate-label\n0\nLINE\n67\n1\n")
    select(before)
    expect(delta).to_be_hidden()
    expect(stats.first).to_have_text("2")
    compare_button.focus()
    compare(after)
    expect(delta).to_have_text(delta.get_attribute("data-changed"))
    expect(tab.locator("#dxf-results .changed")).to_have_count(0)
    expect(types.locator("li")).to_have_text(["ARC 0 → 1", "LINE 1 → 0", "MTEXT 0 → 1", "TEXT 1 → 0"])
    expect(compare_button).to_be_focused()
    tab.click("#copy-dxf")
    note = tab.inner_text("#copy-note")
    assert "LINE 1 → 0" in note and "private-label" not in note and ".dxf" not in note
    # Corrupt flags and incomplete units must not be silently counted as equivalent.
    for bad in (drawing(b"0\nTEXT\n67\nfoo\n"), drawing(b"0\nLINE\n67\n2\n"),
                b"0\nSECTION\n2\nHEADER\n9\n$INSUNITS\n0\nENDSEC\n" + before):
        compare_button.focus()
        compare(bad)
        expect(tab.locator("#dxf-status[data-error]")).to_be_visible()
        expect(compare_button).to_be_focused()
        expect(types).to_be_hidden()
        expect(delta).to_be_hidden()
        expect(stats.first).to_have_text("2")
        compare(before)
        expect(delta).to_have_text(delta.get_attribute("data-same"))
    assert all(method == "GET" and "/inspect.mjs?v=" in path for method, path in requests), requests
    print("PASS ", width, url, "demo, record type changes, retry, keyboard focus, no upload")


if __name__ == "__main__":
    handler = functools.partial(Local, directory="build/pages")
    with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as server, sync_playwright() as p:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM"))
        for path, width in [("splan-to-dxf/", 320), ("ru/splan-v-dxf/", 390), ("de/splan-in-dxf/", 1280)]:
            tab = browser.new_page()
            errors = []
            tab.on("pageerror", lambda error: errors.append(str(error)))
            check(tab, f"http://127.0.0.1:{server.server_port}/" + path, width)
            assert not errors, errors
            tab.close()
        browser.close()
        server.shutdown()
