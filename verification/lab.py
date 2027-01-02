"""Check the public sPlan lab locally, including touch measurements and PDF output."""
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import pymupdf
from playwright.sync_api import expect, sync_playwright

from sharing import BASE
from terminal_spacing import MM
from viewer import check_a4
from xlsx import serve


def check_worksheet(tab, url):
    # Answers and classroom controls are deliberately expanded on screen.
    expect(tab.locator("#lab-print")).to_be_visible()
    tab.evaluate("() => { window.print = () => { window.printCalled = true }; }")
    assert not tab.evaluate("window.printCalled")
    tab.click("#lab-print")
    assert tab.evaluate("window.printCalled")
    with pymupdf.open(stream=tab.pdf(prefer_css_page_size=True), filetype="pdf") as doc:
        assert len(doc) == 1
        page = doc[0]
        assert abs(page.rect.width * MM - 210) < .25 and abs(page.rect.height * MM - 297) < .25
        text = page.get_text()
        assert url in "".join(text.split())
        assert "Светодиод красный" in " ".join(text.split())
        assert not any(s in text for s in ("102", "HL1", "private", "GitHub", "185 ×"))
        for prompt in tab.locator(".lab-field").all_text_contents():
            assert "".join(prompt.split()) in "".join(text.split())


def check_copy(tab, url):
    task = tab.locator("#lab-task")
    text = task.input_value()
    assert text.splitlines()[-1] == url and text.count("https://") == 1
    assert "XT1" in text and "XT2" in text and "Светодиод красный" in text
    assert all(s not in text for s in ("private", "#worksheet", "102", "HL1"))
    button = tab.locator("#lab-copy")
    status = tab.locator("#lab-copy-status")
    tab.evaluate("""Object.defineProperty(navigator, 'clipboard', {configurable:true,
        value:{writeText: async text => { window.copied = text; }}})""")
    button.click()
    expect(status).to_have_text(button.get_attribute("data-copied"))
    assert tab.evaluate("window.copied") == text
    tab.evaluate("() => { navigator.clipboard.writeText = async () => { throw new Error('denied') }; }")
    button.click()
    expect(status).to_have_text(button.get_attribute("data-manual"))
    assert task.evaluate("t => t.value.slice(t.selectionStart, t.selectionEnd)") == text
    assert tab.evaluate("document.documentElement.scrollWidth <= innerWidth")


def check_handout(tab, lang, url):
    expect(tab.locator("html")).to_have_attribute("lang", lang)
    expect(tab.locator("footer a")).to_have_attribute("href", url + "#worksheet")
    expect(tab.locator("html")).to_have_attribute("data-theme", "blue")
    assert tab.evaluate("document.fonts.ready.then(() => document.fonts.check('16px Montserrat'))")
    tab.click("#settings-open")
    for theme, color in (("graphite", "rgb(191, 55, 27)"), ("classic", "rgb(0, 108, 90)"),
                         ("mint", "rgb(0, 108, 90)"), ("blue", "rgb(0, 99, 190)")):
        tab.locator(f'#settings input[value="{theme}"]').check()
        expect(tab.locator("html")).to_have_attribute("data-theme", theme)
        expect(tab.locator("#viewer")).to_have_css("background-color", color)
        assert tab.locator("#settings").evaluate("p => p.scrollWidth <= p.clientWidth + 1")
    tab.keyboard.press("Escape")
    expect(tab.locator("#settings")).to_be_hidden()
    assert tab.locator("img").evaluate("e => e.naturalWidth > 0")
    assert tab.evaluate("document.documentElement.scrollWidth <= innerWidth")
    tab.click("summary")
    expect(tab.locator("details")).to_contain_text("HL1")
    expect(tab.locator("details")).to_contain_text("680")
    expect(tab.locator("section a[href$='.pdf']")).to_have_attribute("href", "indicator-reference.pdf")
    with pymupdf.open(stream=tab.pdf(prefer_css_page_size=True), filetype="pdf") as doc:
        assert len(doc) == 1, (lang, len(doc))
        page = doc[0]
        assert abs(page.rect.width * MM - 210) < .25 and abs(page.rect.height * MM - 297) < .25
        text = " ".join(page.get_text().split())
        assert all(s in text for s in ("Светодиод красный", "SPlanViewer.html", "DXFCheck.html", "MTEXT", "GROUP")), text
        assert all(s not in text for s in ("102", "HL1", "162", "66", "680")), text


def check_kit(browser, tab, lang, url):
    with tab.expect_download() as download:
        tab.click("#lab-kit")
    assert download.value.suggested_filename == f"splan-lab-{lang}.zip"
    with TemporaryDirectory() as temp, ZipFile(download.value.path()) as kit:
        names = {"START.html", "SPlanViewer.html", "DXFCheck.html", "indicator.spl8",
                 "indicator-reference.pdf", "indicator-reference.dxf", "variants.spl8", "LICENSE", "NOTICES.txt"}
        assert len(kit.namelist()) == len(names) and set(kit.namelist()) == names
        assert kit.testzip() is None
        for ext in ("dxf", "pdf"):
            assert kit.read(f"indicator-reference.{ext}") == Path(f"examples/indicator.{ext}").read_bytes()
        kit.extractall(temp)
        root = Path(temp).resolve()
        offline = browser.new_page(offline=True, viewport={"width": 320, "height": 820})
        errors = []
        offline.on("pageerror", lambda error: errors.append(str(error)))
        offline.on("request", lambda r: errors.append(r.url) if r.url.startswith(("http:", "https:")) else None)
        offline.goto((root / "START.html").as_uri())
        check_handout(offline, lang, url)
        viewer = offline.locator("#viewer").evaluate("a => a.href")
        checker = offline.locator("#checker").evaluate("a => a.href")
        assert viewer == (root / "SPlanViewer.html").as_uri() + "#" + lang
        assert checker == (root / "DXFCheck.html").as_uri() + "#" + lang
        offline.goto(viewer)
        expect(offline.locator("html")).to_have_attribute("lang", lang)
        offline.click("#indicator")
        expect(offline.locator("#drawing[open] #drawing-file")).to_have_text("indicator.spl8")
        with offline.expect_download() as exported:
            offline.click("#save-cad")
        assert exported.value.suggested_filename == "indicator.dxf"
        exported.value.save_as(root / "indicator.dxf")
        offline.goto(checker)
        expect(offline.locator("html")).to_have_attribute("lang", lang)
        offline.set_input_files("#dxf-input", root / "indicator.dxf")
        for field, count in (("model", "162"), ("text", "66"), ("groups", "11")):
            expect(offline.locator(f'dd[data-field="{field}"]')).to_have_text(count)
        offline.close()
        assert not errors, errors
        print("PASS", lang, "offline ZIP, A4 worksheet, local export and DXF counts 162/66/11")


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

    def check_share(fragment=""):
        tab.click("#share-open")
        expect(tab.locator("#share-url")).to_have_value(BASE + route + fragment)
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
        "href", "https://github.com/OopsSec/splan2dxf/issues/17")
    tab.click(".lab-class summary")
    qr = tab.locator("#lab-qr")
    expect(qr).to_be_visible()
    assert qr.evaluate("e => e.naturalWidth > 0 && e.src") == base + f"lab-{lang}.svg"
    with tab.expect_download() as saved:
        qr.click()
    assert f"<title>{BASE}{route}</title>" in saved.value.path().read_text(encoding="utf-8")
    assert tab.evaluate("document.documentElement.scrollWidth <= innerWidth")
    check_worksheet(tab, BASE + route)
    tab.goto(base + route + "?file=private.spl8#worksheet")
    expect(tab.locator("#lab-print")).to_be_visible()
    check_share("#worksheet")
    check_copy(tab, BASE + route)
    check_kit(browser, tab, lang, BASE + route)
    tab.goto(base + route + "?file=private.spl8#eskd")
    check_share("#eskd")
    assert tab.locator(".languages a").evaluate_all("links => links.every(a => a.hash === '#eskd' && !a.search)")
    expect(tab.locator("#eskd input[name=detail]")).to_have_count(4)
    for part in ("frame", "list", "block", "field26"):
        tab.check(f'#eskd input[value="{part}"]')
        expect(tab.locator("#eskd figure > svg:visible")).to_have_count(1)
        expect(tab.locator(".dim-" + part)).to_be_visible()
        assert tab.evaluate("document.documentElement.scrollWidth <= innerWidth")
    field = tab.locator('#eskd label:has(input[value="field26"])')
    for fragment in ("180°", "УЧ.001.Э3", "70 × 14", "7 мм" if lang == "ru" else "7 mm"):
        expect(field).to_contain_text(fragment)
    crop = tab.locator(".dim-field26 > svg")
    expect(crop).to_have_attribute("viewBox", "20 5 70 14")
    assert crop.locator("image").evaluate("img => new URL(img.href.baseVal, document.baseURI).href") == base + "indicator.svg"
    assert tab.locator("#eskd .eskd-grid, #eskd figure, #eskd fieldset").evaluate_all(
        "nodes => nodes.every(node => node.scrollWidth <= node.clientWidth + 1)")
    tab.close()
    assert not errors, errors
    print("PASS", lang, width, "px, lab, 102 mm, PDF, worksheet, A4 details and clean links")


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
