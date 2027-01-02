"""Check tool navigation and download placement after building the site."""
import functools
import http.server
import os
from pathlib import Path
import sys
import threading

from playwright.sync_api import expect, sync_playwright

ROUTES = [
    ("", "spl8-viewer/", "splan-to-pdf/", "splan-to-dxf/#inspect"),
    ("ru/", "ru/otkryt-spl8/", "ru/splan-v-pdf/", "ru/splan-v-dxf/#inspect"),
    ("de/", "de/spl8-oeffnen/", "de/splan-als-pdf/", "de/splan-in-dxf/#inspect"),
]


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def choose_theme(tab, theme):
    tab.click("#settings-open")
    panel = tab.locator("#settings")
    panel.locator(f'input[value="{theme}"]').check()
    expect(tab.locator("html")).to_have_attribute("data-theme", theme)
    assert panel.evaluate("p => p.scrollWidth <= p.clientWidth + 1")
    tab.keyboard.press("Escape")
    expect(panel).to_be_hidden()
    assert tab.evaluate("document.documentElement.scrollWidth <= innerWidth")


def check_themes(browser, base):
    context = browser.new_context(viewport={"width": 320, "height": 720})
    tab = context.new_page()
    tab.set_default_timeout(8000)
    root = tab.locator("html")
    tab.goto(base + "ru/")
    expect(root).to_have_attribute("data-theme", "blue")
    tab.click("#demo")
    link = tab.locator("#status a[download]")
    href = link.get_attribute("href")
    peer = context.new_page()
    peer.goto(base + "de/")
    for theme, graphic, colour in [
        ("graphite", "demo-graphite.svg", "rgb(191, 55, 27)"),
        ("classic", "demo.svg", "rgb(0, 108, 90)"),
        ("mint", "demo.svg", "rgb(0, 108, 90)"),
        ("blue", "demo-plot.svg", "rgb(0, 99, 190)"),
    ]:
        choose_theme(tab, theme)
        expect(peer.locator("html")).to_have_attribute("data-theme", theme)
        assert tab.locator(".drawing-sample image").get_attribute("href").endswith(graphic)
        tab.mouse.move(0, 0)
        expect(tab.locator("#choose")).to_have_css("background-color", colour)
        assert link.get_attribute("href") == href
        assert tab.evaluate("localStorage.getItem('splan2dxf.theme')") == theme
    choose_theme(tab, "mint")
    tab.goto(base + ROUTES[0][1])
    expect(root).to_have_attribute("data-theme", "mint")
    tab.evaluate("localStorage.setItem('splan2dxf.theme', 'retired')")
    tab.reload()
    expect(root).to_have_attribute("data-theme", "blue")
    peer.close()
    tab.add_init_script("""Object.defineProperty(window, 'localStorage', {
        get() { throw new DOMException('Disabled', 'SecurityError'); }
    })""")
    tab.goto(base)
    choose_theme(tab, "graphite")
    tab.click("#settings-open")
    expect(tab.locator("#theme-temporary")).to_be_visible()
    tab.click("#settings-close")
    tab.click("#demo")
    expect(link).to_have_attribute("download", "demo.dxf")
    context.close()
    print("PASS  Themes, cross-tab updates, language navigation, blocked storage and preserved DXF")


def check(tab, base, routes, width):
    for index, route in enumerate(routes):
        tab.goto(base + route)
        assert tab.evaluate("""async () => {
            await document.fonts.ready;
            return [...document.fonts].some(f => f.family === "Montserrat" && f.status === "loaded");
        }"""), route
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
            preview = tab.locator(".model")
            assert preview.is_visible() and preview.evaluate("a => a.href") == base + routes[1] + "#demo"
            demo = tab.locator("#demo")
            assert "demo.dxf" in demo.inner_text()
            assert tab.locator("#convert #demo").count() == 0
            for target in (preview, demo, choose):
                rect = target.bounding_box()
                assert min(rect["height"], rect["width"]) >= 44, (route, width, rect)
            if width < 800:
                demo.tap()
            else:
                preview.focus()
                tab.keyboard.press("Tab")
                expect(demo).to_be_focused()
                tab.keyboard.press("Enter")
            link = tab.locator("#status a[download]")
            link.wait_for()
            assert link.get_attribute("download") == "demo.dxf"
            box = link.bounding_box()
            assert box["x"] >= 0 and box["x"] + box["width"] <= width, box
            if width >= 375:
                assert 0 <= box["y"] <= tab.viewport_size["height"] - box["height"], (route, width, box)

            # A preference is not a new conversion. Keep the download intact.
            href = link.get_attribute("href")
            mode = tab.locator("#librecad")
            note = tab.locator("#profile-note")
            expect(note).to_be_empty()
            mode.check()
            expect(note).to_be_visible()
            expect(note).not_to_be_empty()
            expect(link).to_have_attribute("href", href)
            mode.uncheck()
            expect(note).to_be_empty()
            check_plot = tab.locator(".drawing-sample image")
            assert check_plot.evaluate("el => el.getAttribute('href').endsWith('demo-plot.svg')")
            checks = tab.locator("#challenge > div > details")
            expect(checks).to_have_count(4)
            answer = checks.first.locator("details")
            expect(answer.locator("p")).not_to_be_visible()
            for item in checks.all():
                summary = item.locator(":scope > summary")
                if width < 800:
                    summary.tap()
                else:
                    summary.focus()
                    tab.keyboard.press("Enter")
                expect(item.locator(":scope > p")).to_be_visible()
            answer.locator("summary").click()
            expect(answer.locator("p")).to_contain_text("470")
            assert tab.locator("#challenge a[href$='indicator.pdf']").count() == 1
            assert tab.evaluate("document.documentElement.scrollWidth <= innerWidth")
            if width == 320:
                # Enlarged text spacing must not require horizontal panning.
                tab.evaluate("""() => {
                    for (const el of document.querySelectorAll('body *')) {
                        el.style.setProperty('letter-spacing', '0.12em', 'important');
                        el.style.setProperty('word-spacing', '0.16em', 'important');
                        el.style.setProperty('line-height', '1.5', 'important');
                        if (el.tagName === 'P') el.style.setProperty('margin-bottom', '2em', 'important');
                    }
                }""")
                assert tab.evaluate("document.documentElement.scrollWidth <= innerWidth"), route
                assert tools.evaluate("e => e.scrollWidth <= e.clientWidth + 1"), route


def check_sizes(browser, base):
    check_themes(browser, base)
    for width, height in [(320, 640), (375, 812), (768, 1024), (1366, 768)]:
        tab = browser.new_page(viewport={"width": width, "height": height}, has_touch=width < 800)
        tab.set_default_timeout(10000)
        for routes in ROUTES:
            check(tab, base, routes, width)
        tab.close()
        print("PASS", width, "px, navigation, sample preview, DXF download and LibreCAD setting in EN, RU and DE")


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
