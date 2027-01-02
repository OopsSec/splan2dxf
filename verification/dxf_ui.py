"""Interaction checks for the DXF inventory. Requires Chromium and Playwright."""
import functools
import http.server
import os
import re
from pathlib import Path
import threading

from playwright.sync_api import expect, sync_playwright


class Local(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


DEMO = ["26", "8", "2", "3", "0", "0", "2", "0", "mm"]
INDICATOR = ["162", "66", "4", "11", "0", "0", "6", "0", "mm"]


def samples(tab, url):
    reference = tab.locator("#dxf-reference")
    stats = tab.locator("#dxf-results dd")
    status = tab.locator("#dxf-status")

    examples = {"demo": ("#try-dxf", DEMO, "34"), "indicator": ("#try-indicator", INDICATOR, "102")}

    def verify(name):
        _, counts, distance = examples[name]
        expect(status).to_have_text(name + ".dxf")
        expect(stats).to_have_text(counts)
        expect(reference).to_be_visible()
        expect(reference).to_have_attribute("data-sample", name)
        expect(reference).to_have_attribute("data-match", "true")
        for n in (counts[0], counts[1], counts[3], distance):
            expect(reference).to_contain_text(re.compile(rf"(?<![0-9]){n}(?![0-9])"))
        assert tab.evaluate("document.documentElement.scrollWidth <= innerWidth")

    canonical = tab.locator('link[rel="canonical"]')

    # Enter each example through a fresh document, then use the other button.
    # A same-page fragment change alone would not exercise initial loading.
    for name, other in [("indicator", "demo"), ("demo", "indicator")]:
        tab.goto("about:blank")
        tab.goto(url + "#" + name)
        verify(name)
        # Downloads must be the exact files whose counts are shown.
        with tab.expect_download() as received:
            reference.locator("a[download]").click()
        assert received.value.suggested_filename == name + ".dxf"
        assert received.value.path().read_bytes() == Path("examples", name + ".dxf").read_bytes()
        tab.locator(examples[other][0]).click()
        verify(other)
        tab.click("#share-open")
        expect(tab.locator("#share-url")).to_have_value(canonical.get_attribute("href") + "#" + other)
        assert tab.locator(".languages a").evaluate_all("a => a.map(x => x.hash)") == ["#" + other] * 3
        tab.click("#share-close")

    # A comparison belongs to the selected original. A new local original
    # never inherits a sample's reference, even if it has the same filename.
    tab.set_input_files("#second-dxf", "examples/demo.dxf")
    expect(stats.first).to_have_text("162 → 26")
    expect(reference).to_have_attribute("data-sample", "indicator")
    tab.set_input_files("#dxf-input", {"name": "indicator.dxf", "mimeType": "application/octet-stream",
                                      "buffer": Path("examples/demo.dxf").read_bytes()})
    expect(status).to_have_text("indicator.dxf")
    expect(stats).to_have_text(DEMO)
    expect(reference).to_be_hidden()
    assert reference.get_attribute("data-sample") is None and reference.get_attribute("data-match") is None
    assert tab.evaluate("!['#demo', '#indicator'].includes(location.hash)")

    tab.click("#share-open")
    expect(tab.locator("#share-url")).to_have_value(canonical.get_attribute("href"))
    tab.click("#share-close")

    # Keep interception stable while Chromium starts each new DXF worker.
    # Removing a one-shot route during startup can stall the module request.
    samples_url = re.compile(r"/(?:indicator|demo)\.dxf(?:\?.*)?$")
    response = Path("examples/demo.dxf").read_bytes()

    def serve_example(route):
        if response is None:
            route.continue_()
        else:
            route.fulfill(body=response)

    # A valid DXF at the wrong URL must not get a green reference check.
    tab.route(samples_url, serve_example)
    tab.click("#try-indicator")
    expect(reference).to_be_visible()
    expect(reference).to_have_attribute("data-match", "false")
    expect(stats).to_have_text(DEMO)

    # Keep every drawing entity intact and change only the insertion units.
    # Serve the modified examples from memory instead of changing files on disk.
    field = b"  9\r\n$INSUNITS\r\n 70\r\n4\r\n"
    unset = tab.locator("#inspect").evaluate("el => JSON.parse(el.dataset.labels).unknown")
    warning = tab.locator("#dxf-samples").get_attribute("data-unit-mismatch")
    assert warning
    for name, (button, counts, _) in examples.items():
        original = Path("examples", name + ".dxf").read_bytes()
        assert original.count(field) == 1
        for replacement, units in ((field.replace(b"4", b"1"), "in"), (field.replace(b"4", b"0"), unset), (b"", unset)):
            response = original.replace(field, replacement)
            tab.click(button)
            expect(status).to_have_text(name + ".dxf")
            expect(stats).to_have_text([*counts[:-1], units])
            expect(reference).to_have_attribute("data-sample", name)
            expect(reference).to_have_attribute("data-match", "false")
            expect(reference.locator("strong")).to_have_text(warning)
            expect(tab.locator("#check-unit")).to_be_visible()
        response = None
        tab.click(button)
        verify(name)
        expect(tab.locator("#check-unit")).to_be_hidden()
    tab.unroute(samples_url, serve_example)


def check_cad(tab, url):
    tab.goto(url + "?local=private.spl8#autocad")
    expect(tab.locator("#steps")).to_be_in_viewport()
    for command in ("_DIST", "_SAVEAS"):
        expect(tab.locator("#autocad ol")).to_contain_text(command)
    for question in tab.locator("#autocad summary").all():
        question.click()
    for command in ("_ZOOM", "_Extents", "INSUNITS", "R1"):
        expect(tab.locator("#autocad")).to_contain_text(command)
    for name in ("demo", "indicator"):
        with tab.expect_download() as ready:
            tab.locator(f'#dist a[href$="/{name}.dxf"]').click()
        assert ready.value.path().read_bytes() == Path("examples", name + ".dxf").read_bytes()
    panel = tab.locator("#dist-result")
    for ref, dist, kind in (
        ("34", "34.0", "same"), ("102", "102,00", "same"), ("102", "2590,8", "inch"),
        ("102", "4.0157", "inch"), ("102", "0.102", "metric"), ("34", "34000", "metric"),
        ("34", "1,34", "inch"), ("102", "4.02", "inch"), ("34", "1.33", "other"),
        ("102", "4.03", "other"), ("0.2", "0.01", "other"), ("34", "1.3400", "other"),
        ("102", "97.14", "other"), ("0", "1", "invalid"), ("34", "-2", "invalid"),
        ("102", "34mm", "invalid"), ("102", "1,2.3", "invalid"), ("102", "", "empty"),
    ):
        tab.fill("#known", ref)
        tab.fill("#measured", dist)
        expect(panel).to_have_attribute("data-kind", kind)
        if kind == "inch":
            expect(panel).to_contain_text("INSUNITS")
        assert tab.evaluate("document.documentElement.scrollWidth <= innerWidth")
    tab.click("#share-open")
    canonical = tab.locator('link[rel="canonical"]').get_attribute("href")
    expect(tab.locator("#share-url")).to_have_value(canonical + "#autocad")
    tab.click("#share-close")
    assert tab.locator(".languages a").evaluate_all("links => links.every(a => a.hash === '#autocad' && !a.search)")
    tab.locator('#autocad a[href="#dist"]').click()
    tab.click("#share-open")
    expect(tab.locator("#share-url")).to_have_value(canonical + "#dist")
    tab.click("#share-close")
    print("PASS  AutoCAD guide, example downloads, DIST ratios, invalid input and clean links", url)


def check(tab, url, width):
    tab.set_viewport_size({"width": width, "height": 850})
    check_cad(tab, url)
    samples(tab, url)
    tab.goto("about:blank")
    tab.goto(url + "#inspect")
    compare_button = tab.locator("#compare-dxf")
    expect(compare_button).to_be_hidden()
    tab.click("#try-dxf")
    expect(compare_button).to_be_visible()
    expect(tab.locator("#dxf-actions .primary:visible")).to_have_id("compare-dxf")
    stats = tab.locator("#dxf-results dd")
    expect(stats).to_have_text(DEMO)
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
        expect(stats).to_have_text(DEMO)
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
        expect(stats).to_have_text(DEMO)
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
    print("PASS ", width, url, "demo and A4 buttons, deep links, mismatched DXF, record type changes, retry, keyboard focus, no upload")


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

    # Run the same content checks on hosted guides and the offline bundle.
    from dxf_changes import main as check_content
    check_content()
