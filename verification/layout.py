"""Check tool navigation and download placement after building the site."""
import functools
import http.server
import os
from pathlib import Path
import sys
import threading

from playwright.sync_api import sync_playwright

ROUTES = [
    ("", "spl8-viewer/", "splan-to-pdf/", "splan-to-dxf/#inspect"),
    ("ru/", "ru/otkryt-spl8/", "ru/splan-v-pdf/", "ru/splan-v-dxf/#inspect"),
    ("de/", "de/spl8-oeffnen/", "de/splan-als-pdf/", "de/splan-in-dxf/#inspect"),
]


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def check(tab, base, routes, width):
    for index, route in enumerate(routes):
        tab.goto(base + route)
        tools = tab.locator("nav.tools")
        assert tools.locator("a").evaluate_all("a => a.map(x => x.href)") == [base + p for p in routes]
        assert tools.locator("[aria-current=page]").evaluate("e => e.href") == base + route
        assert tab.evaluate("document.documentElement.scrollWidth <= innerWidth"), (route, width)
        assert tools.evaluate("e => e.scrollWidth <= e.clientWidth + 1"), (route, width)
        if index == 0:
            choose = tab.locator("#choose")
            assert choose.is_visible()
            box = choose.bounding_box()
            assert box["y"] + box["height"] <= tab.viewport_size["height"], (route, width, box)
            if width > 740:
                assert tab.locator(".model").is_visible()
                assert tab.locator(".model").evaluate("a => a.href") == base + routes[1] + "#demo"
            assert "demo.dxf" in tab.locator("#demo").inner_text()
            tab.click("#demo")
            link = tab.locator("#status a[download]")
            link.wait_for()
            assert link.get_attribute("download") == "demo.dxf"
            box = link.bounding_box()
            assert box["x"] >= 0 and box["x"] + box["width"] <= width, box
            if width >= 375:
                assert 0 <= box["y"] <= tab.viewport_size["height"] - box["height"], (route, width, box)


def check_sizes(browser, base):
    for width, height in [(320, 640), (375, 812), (768, 1024), (1366, 768)]:
        tab = browser.new_page(viewport={"width": width, "height": height}, has_touch=width < 800)
        tab.set_default_timeout(10000)
        for routes in ROUTES:
            check(tab, base, routes, width)
        tab.close()
        print("PASS", width, "px, navigation and DXF download in EN, RU and DE")


def main():
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("build/pages")
    handler = functools.partial(Handler, directory=root)
    with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as server, sync_playwright() as pw:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
        try:
            base = f"http://127.0.0.1:{server.server_port}/"
            check_sizes(browser, base)
        finally:
            browser.close()
            server.shutdown()


if __name__ == "__main__":
    main()
