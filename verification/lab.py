"""Check the public sPlan lab locally, including touch measurements and PDF output."""
import os
from pathlib import Path
import sys

from playwright.sync_api import expect, sync_playwright

from sharing import BASE
from viewer import check_a4
from xlsx import serve


def check_lab(browser, base, lang, route, width):
    touch = width < 600
    tab = browser.new_page(viewport={"width": width, "height": 820}, has_touch=touch, locale=lang)
    tab.set_default_timeout(25000)
    errors = []

    def local_only(intercept):
        request = intercept.request
        if request.method == "GET" and request.url.startswith((base, "blob:", "data:")):
            return intercept.continue_()
        errors.append(request.url)
        intercept.abort()

    def check_share():
        tab.click("#share-open")
        expect(tab.locator("#share-url")).to_have_value(BASE + route)
        assert tab.locator("#public-links").evaluate("d => d.scrollWidth <= d.clientWidth + 1")
        tab.click("#share-close")

    tab.context.route("**/*", local_only)
    tab.on("pageerror", lambda err: errors.append(str(err)))
    tab.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    tab.goto(base + route + "?file=private.spl8#unknown")
    expect(tab.locator("html")).to_have_attribute("lang", lang)
    expect(tab.locator("#drawing")).to_be_hidden()
    expect(tab.locator("#indicator")).to_be_enabled()
    assert tab.evaluate("document.documentElement.scrollWidth <= innerWidth")
    check_share()
    tab.click("#indicator")
    check_a4(tab, touch)
    tab.click("#close")
    expect(tab.locator("#drawing")).to_be_hidden()
    check_share()
    tab.click("details#lab-answer > summary")
    expect(tab.locator("#lab-answer")).to_have_js_property("open", True)
    expect(tab.locator("#lab-answer")).to_contain_text("102")
    assert tab.locator("a#lab-pdf").evaluate("a => a.href") == base + "indicator.pdf"
    expect(tab.locator("a#lab-report")).to_have_attribute(
        "href", "https://github.com/aleksandrgapeev824/splan2dxf/issues/17")
    tab.click(".lab-class summary")
    qr = tab.locator("#lab-qr")
    expect(qr).to_be_visible()
    assert qr.evaluate("e => e.naturalWidth > 0 && e.src") == base + f"lab-{lang}.svg"
    with tab.expect_download() as saved:
        qr.click()
    assert f"<title>{BASE}{route}</title>" in saved.value.path().read_text(encoding="utf-8")
    assert tab.evaluate("document.documentElement.scrollWidth <= innerWidth")
    tab.close()
    assert not errors, errors
    print("PASS", lang, width, "px, lab, 102 mm, PDF, report and clean share link")


def main():
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("build/pages")
    expect.set_options(timeout=25000)
    with serve(root.resolve(strict=True)) as base, sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"), args=["--disable-webgl"])
        try:
            check_lab(browser, base, "en", "splan-lab/", 1280)
            check_lab(browser, base, "ru", "ru/praktikum-splan/", 390)
            check_lab(browser, base, "de", "de/splan-uebung/", 320)
        finally:
            browser.close()


if __name__ == "__main__":
    main()
