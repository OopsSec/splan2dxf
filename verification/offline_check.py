"""Exercise an isolated copy of DXFCheck.html with Chromium offline."""
import os
from pathlib import Path
import shutil
import sys
import tempfile

from playwright.sync_api import expect, sync_playwright

from layout import choose_theme


def drop(tab, *files):
    transfer = tab.evaluate_handle("""entries => {
        const dt = new DataTransfer();
        for (const [name, text] of entries) dt.items.add(new File([text], name));
        return dt;
    }""", files)
    tab.dispatch_event("#inspect", "drop", {"dataTransfer": transfer})
    transfer.dispose()


def check(tab, path, lang):
    tab.goto(path.as_uri() + "#" + lang)
    expect(tab.locator("html")).to_have_attribute("lang", lang)
    reference = tab.locator("#dxf-reference")
    stats = tab.locator("#dxf-results dd")

    def check_download(name):
        with tab.expect_download() as received:
            reference.locator("a[download]").click()
        assert received.value.suggested_filename == name + ".dxf"
        assert received.value.path().read_bytes() == Path("examples", name + ".dxf").read_bytes()

    tab.click("#try-indicator")
    choose_theme(tab, "mint")
    choose_theme(tab, "blue")
    expect(stats).to_have_text(["162", "66", "4", "11", "0", "0", "6", "0", "mm"])
    expect(reference).to_have_attribute("data-sample", "indicator")
    expect(reference).to_have_attribute("data-match", "true")
    expect(reference).to_contain_text("102")
    check_download("indicator")
    assert tab.evaluate("document.documentElement.scrollWidth <= innerWidth")
    tab.click("#try-dxf")
    expect(reference).to_have_attribute("data-sample", "demo")
    expect(reference).to_have_attribute("data-match", "true")
    expect(reference).to_contain_text("34")
    check_download("demo")
    assert tab.url.endswith("#" + lang)
    expect(stats).to_have_text(["26", "8", "2", "3", "0", "0", "2", "0", "mm"])
    tab.set_input_files("#second-dxf", "examples/demo.dxf")
    delta = tab.locator("#dxf-comparison")
    expect(delta).to_have_text(delta.get_attribute("data-same"))
    assert tab.evaluate("document.documentElement.scrollWidth <= innerWidth")

    def sample(name, kind):
        return (name, "0\nSECTION\n2\nENTITIES\n0\n" + kind + "\n0\nTEXT\n1\nprivate\n0\nENDSEC\n0\nEOF")

    a = sample("Исходник.dxf", "ARC")
    b = sample("Copy.DXF", "LINE")
    status = tab.locator("#dxf-status")
    drop(tab, a, b)
    expect(status).to_have_text("Исходник.dxf → Copy.DXF")
    expect(reference).to_be_hidden()
    expect(tab.locator("#dxf-types li")).to_have_text(["ARC 1 → 0", "LINE 0 → 1"])
    expect(delta).to_have_text(delta.get_attribute("data-changed"))
    tab.evaluate("Object.defineProperty(navigator, 'clipboard', {value:undefined})")
    tab.click("#copy-dxf")
    note = tab.inner_text("#copy-note")
    assert "LINE 0 → 1" in note and "private" not in note and ".dxf" not in note
    drop(tab, ("error.dxf", "bad"))
    expect(tab.locator("#dxf-status[data-error]")).to_contain_text(a[0])
    expect(stats.first).to_have_text("2")
    expect(delta).to_be_hidden()
    drop(tab, a)
    expect(delta).to_have_text(delta.get_attribute("data-same"))
    drop(tab, b, a, b)
    expect(tab.locator("#drop-note[data-error]")).to_be_visible()
    expect(delta).to_have_text(delta.get_attribute("data-same"))
    tab.set_input_files("#dxf-input", {"name": "bad.dxf", "mimeType": "application/octet-stream",
                                      "buffer": b"AutoCAD Binary DXF\r\n\x1a\x00"})
    expect(tab.locator("#dxf-status[data-error]")).to_be_visible()
    expect(tab.locator("#dxf-results")).to_be_hidden()
    drop(tab, a)
    expect(status).to_have_text(a[0])
    drop(tab, b)
    expect(status).to_have_text(a[0] + " → " + b[0])
    expect(delta).to_have_text(delta.get_attribute("data-changed"))
    assert tab.evaluate("document.documentElement.scrollWidth <= innerWidth")
    other = "ru" if lang == "en" else "en"
    tab.once("dialog", lambda dialog: dialog.dismiss())
    tab.select_option("#language", other)
    expect(tab.locator("#language")).to_have_value(lang)
    expect(delta).to_have_text(delta.get_attribute("data-changed"))
    tab.once("dialog", lambda dialog: dialog.accept())
    tab.select_option("#language", other)
    expect(tab.locator("html")).to_have_attribute("lang", other)
    expect(status).to_be_empty()
    expect(tab.locator("#dxf-results")).to_be_hidden()

    # Two separate drops in one task arrive before the first worker can respond.
    tab.evaluate("""entries => {
        for (const [name, text] of entries) {
            const dt = new DataTransfer();
            dt.items.add(new File([text], name));
            document.dispatchEvent(new DragEvent("drop", {dataTransfer: dt}));
        }
    }""", [a, b])
    expect(status).to_have_text(a[0] + " → " + b[0])
    expect(delta).to_have_text(delta.get_attribute("data-changed"))

    if lang == "ru":
        # Construct a large File without moving the contents over the test protocol.
        tab.eval_on_selector("#dxf-input", """el => {
          const dt = new DataTransfer();
          dt.items.add(new File([new Uint8Array(32 * 1024 * 1024 + 1)], "large.dxf"));
          el.files = dt.files;
          el.dispatchEvent(new Event("change"));
        }""")
        expect(tab.locator("#dxf-status[data-error]")).to_contain_text("32 MiB")


def main():
    html = Path(sys.argv[1] if len(sys.argv) > 1 else "dist/DXFCheck.html")
    with tempfile.TemporaryDirectory() as folder, sync_playwright() as pw:
        path = Path(folder).resolve() / "Проверка DXF.html"
        shutil.copyfile(html, path)
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
        for lang, width in [("de", 320), ("ru", 390), ("en", 1280)]:
            tab = browser.new_page(viewport={"width": width, "height": 800}, offline=True)
            tab.set_default_timeout(8000)
            errors = []
            tab.on("pageerror", lambda e: errors.append(str(e)))
            tab.on("request", lambda r: errors.append(r.url) if
                   r.url != path.as_uri() and not r.url.startswith(("blob:", "data:")) else None)
            check(tab, path, lang)
            tab.close()
            assert not errors, errors
            print("PASS", lang, width, "px, offline DXF, two-file drop, comparison, retry, privacy")
        browser.close()


if __name__ == "__main__":
    main()
