"""Verify public links, example selection, clipboard and native sharing on Pages."""
import functools
import http.server
import os
from pathlib import Path
import sys
import threading

from playwright.sync_api import expect, sync_playwright

BASE = "https://oopssec.github.io/splan2dxf/"


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def verify(tab, base, route, width):
    # Replace only browser sharing APIs. No calls to external apps or the OS clipboard.
    tab.add_init_script("""(() => {
      Object.defineProperty(navigator, 'share', {value: async data => { window.sent = data }});
      Object.defineProperty(navigator, 'clipboard', {value: {writeText: async value => {
        if (window.refuse) throw Error('blocked');
        window.copied = value;
      }}});
    })()""")
    tab.goto(base + route + "?local=private.spl8#compare")
    # This first view includes compilation of the WebAssembly converter.
    expect(tab.locator("#drawing.comparing[open]")).to_be_visible(timeout=25000)
    expect(tab.locator("#diff-text")).to_contain_text("330 Ω")
    expect(tab.locator("#diff-text")).to_contain_text("470 Ω")
    tab.select_option("#diff-b", index=2)
    expect(tab.locator("#diff-text")).to_contain_text("680 Ω")
    tab.click("#share-example")
    panel = tab.locator("#public-links")
    expect(panel).to_be_visible()
    assert panel.evaluate("d => d.scrollWidth <= d.clientWidth + 1")
    destination = BASE + route + "#compare"
    expect(tab.locator("#share-url")).to_have_value(destination)
    tab.click("#share")
    tab.wait_for_function("() => window.copied")
    assert tab.evaluate("window.copied") == destination
    tab.click("#share-native")
    expect(panel).not_to_be_visible()
    assert tab.evaluate("window.sent") == {"title": "splan2dxf", "url": destination}
    tab.click("#close")
    assert tab.locator(".languages a").evaluate_all("a => a.every(x=>x.hash === '#compare' && !x.search)")
    tab.click("#share-open")
    tab.evaluate("window.refuse = true")
    tab.select_option("#share-target", index=5)
    tab.click("#share")
    expect(tab.locator("#share-status")).not_to_be_empty()
    assert tab.locator("#share-url").input_value().endswith("/#search")
    tab.keyboard.press("Escape")
    expect(panel).not_to_be_visible()
    # A local file must not carry the earlier sample through to a new link.
    tab.set_input_files("#file", {"name": "личная.spl8", "mimeType": "application/octet-stream",
                                  "buffer": Path("examples/variants.spl8").read_bytes()})
    tab.wait_for_selector("#drawing[open]")
    expect(tab.locator("#share-example")).to_be_hidden()
    tab.click("#close")
    tab.click("#share-open")
    expect(tab.locator("#share-url")).to_have_value(BASE + route)
    if width < 600:
        tab.click("#share-close")
        tab.click("#demo")
        expect(tab.locator("#drawing.comparing[open]")).to_be_visible()
    print("PASS", route, width, "px, comparison, share targets, manual copying and local files")


def verify_relay(tab, base, route, direct):
    requests = []
    tab.on("request", lambda r: requests.append(r.url) if r.url.endswith("/relay.spl7") else None)
    tab.goto(base + route + "?local=private.spl7" + ("#spl7" if direct else ""))
    if not direct:
        tab.focus("#relay")
        tab.keyboard.press("Enter")
    for i, code in enumerate(("1251", "1252", "1251")):
        if i:
            tab.select_option("#encoding", code)
        expect(tab.locator("#drawing[open] #encoding")).to_have_value(code, timeout=25000)
        expect(tab.locator("#drawing-file")).to_have_text("relay.spl7")
        caption = "Ключ" if code == "1251" else "Êëþ÷"
        tab.fill("#find-label", caption)
        expect(tab.locator("#match")).to_have_text("1 / 1")
        with tab.expect_download() as saved:
            tab.click("#save-cad")
        assert saved.value.suggested_filename == "relay.dxf"
        data = saved.value.path().read_text(encoding="utf-8").split("\nENTITIES\n")[1]
        assert data.count("\nTEXT\n") == 10 and "\n  1\n" + caption + "\n" in data
    assert requests == [base + "relay.spl7"], requests
    tab.click("#share-example")
    expect(tab.locator("#share-url")).to_have_value(BASE + route + "#spl7")
    tab.click("#share-close")
    tab.click("#close")
    with tab.expect_download() as source:
        tab.locator('a[download][href$="relay.spl7"]').click()
    assert source.value.path().read_bytes().startswith(b"\x07SPLAN70")
    tab.set_input_files("#file", {"name": "private.spl7", "mimeType": "application/octet-stream",
                                  "buffer": source.value.path().read_bytes()})
    expect(tab.locator("#drawing[open] #drawing-file")).to_have_text("private.spl7")
    expect(tab.locator("#share-example")).to_be_hidden()
    tab.click("#close")
    tab.click("#share-open")
    expect(tab.locator("#share-url")).to_have_value(BASE + route)
    print("PASS", route, "relay.spl7, one fetch, three DXF downloads and safe public link")


def main():
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("build/pages")
    handler = functools.partial(Handler, directory=root)
    with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as server, sync_playwright() as pw:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
        try:
            base = f"http://127.0.0.1:{server.server_port}/"
            for route, width in [("ru/sravnit-shemy-splan/", 375), ("de/splan-vergleichen/", 320),
                                 ("compare-splan/", 1366)]:
                tab = browser.new_page(viewport={"width": width, "height": 812}, has_touch=width < 600)
                tab.set_default_timeout(12000)
                issues = []
                tab.on("pageerror", lambda err: issues.append(str(err)))
                tab.on("request", lambda r: issues.append(r.url) if r.method != "GET" or
                       not r.url.startswith((base, "blob:", "data:")) else None)
                verify(tab, base, route, width)
                tab.close()
                assert not issues, issues
            for route, width in [("ru/otkryt-spl8/", 375), ("de/spl8-oeffnen/", 320), ("spl8-viewer/", 1366)]:
                tab = browser.new_page(viewport={"width": width, "height": 812}, has_touch=width < 600)
                issues = []
                tab.on("pageerror", lambda err: issues.append(str(err)))
                tab.on("request", lambda r: issues.append(r.url) if r.method != "GET" or
                       not r.url.startswith((base, "blob:", "data:")) else None)
                verify_relay(tab, base, route, direct=width < 600)
                tab.close()
                assert not issues, issues
            tab = browser.new_page()
            for path, fragment in [("ru/splan-v-dxf/", "#inspect"), ("splan-to-pdf/", "#search"),
                                   ("ru/splan-v-kompas/", "#steps"), ("splan-to-kompas/", "#formats"),
                                   ("de/splan-in-kompas/", "#a4"), ("splan-to-kompas/", "#steps?file=test"),
                                   ("de/", "#unrecognised"), ("ru/otkryt-spl8/", "#sheets"), ("spl8-viewer/", "#a4")]:
                tab.goto(base + path + "?file=test" + fragment)
                tab.wait_for_selector("#share-open")
                if fragment in ("#sheets", "#a4"):
                    tab.wait_for_selector("#drawing[open]")
                    tab.click("#close")
                tab.click("#share-open")
                safe = "" if fragment in ("#unrecognised", "#steps?file=test") else fragment
                expect(tab.locator("#share-url")).to_have_value(BASE + path + safe)
                assert tab.locator(".languages a").evaluate_all("a => a.map(x => x.search + x.hash)") == [safe] * 3
            for path in ("ru/", "de/", ""):
                tab.goto(base + path + "?local=private.spl8#challenge")
                tab.click("#share-open")
                expected = BASE + path + "#challenge"
                expect(tab.locator("#share-url")).to_have_value(expected)
                tab.click("#share-close")
                assert tab.locator(".languages a").evaluate_all("a => a.map(x => x.search + x.hash)") == ["#challenge"] * 3
                tab.goto(base + path + "?file=private.spl8#unrecognised")
                tab.click("#share-trial")
                expect(tab.locator("#share-url")).to_have_value(expected)
                tab.click("#share-close")
                tab.click("#share-open")
                expect(tab.locator("#share-url")).to_have_value(BASE + path)
                tab.click("#share-close")
            print("PASS  Community tests use a fixed public link in each language")
            print("PASS  Support links, language changes and unknown URL fragments")
        finally:
            browser.close()
            server.shutdown()


if __name__ == "__main__":
    main()
