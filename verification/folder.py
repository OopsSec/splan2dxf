"""Check folder navigation in the portable viewer after python site/build.py."""
import os
from pathlib import Path
import tempfile

from playwright.sync_api import expect, sync_playwright

from fixtures import label, legacy7, page, project


def check(browser, tmp):
    # The HTML is the only app asset. The selected directory is separate.
    viewer = tmp / "SPlanViewer.html"
    root = Path(__file__).resolve().parents[1]
    viewer.write_bytes((root / "build/pages" / viewer.name).read_bytes())
    folder = tmp / "Папка"
    sub = folder / "Архив"
    sub.mkdir(parents=True)
    (sub / "2.SPL7").write_bytes(legacy7("Лист", "Ключ"))
    (sub / "10.spl8").write_bytes(project(page(label("Десять"))))
    (folder / "10.spl8").write_bytes(project(page(label("Другое"))))
    (folder / "bad.spl8").write_bytes(b"invalid")
    (folder / "skip.spl8.txt").write_text("ignore")
    many = tmp / "large"
    many.mkdir()
    for i in range(1, 31):
        (many / f"{i}.spl8").write_bytes(project(page(label(str(i)))))

    tab = browser.new_page(offline=True, viewport={"width": 375, "height": 812})
    tab.set_default_timeout(10000)
    errors = []
    tab.on("pageerror", lambda e: errors.append(str(e)))
    tab.context.on("request", lambda req: errors.append(req.url[:120]) if
                   req.url.split("#")[0] != viewer.as_uri() and not req.url.startswith(("data:", "blob:")) else None)
    # Observe actual reads. Selecting, filtering and paging use metadata only.
    tab.add_init_script("""
      window.reads = [];
      const read = File.prototype.arrayBuffer;
      File.prototype.arrayBuffer = function () {
        window.reads.push(this.webkitRelativePath);
        return read.call(this);
      };
    """)
    tab.goto(viewer.as_uri() + "#ru")
    with tab.expect_file_chooser() as picker:
        tab.click("#folder-open")
    picker.value.set_files(folder)
    rows = tab.locator("#folder-files button")
    expect(rows).to_have_count(4)
    tab.fill("#folder-filter", "АрХИВ")
    expect(rows).to_have_count(2)
    expect(rows.first).to_contain_text("2.SPL7")
    assert tab.evaluate("window.reads") == []
    rows.first.click()
    expect(tab.locator("#drawing[open] #drawing-file")).to_have_text("2.SPL7")
    expect(tab.locator("#folder-prev")).to_be_disabled()
    assert tab.evaluate("window.reads") == ["Папка/Архив/2.SPL7"]
    # Recode the first snapshot even if the file on disk has been replaced.
    (sub / "2.SPL7").write_bytes(b"changed on disk")
    tab.select_option("#encoding", "1252")
    expect(tab.locator("#drawing[open] #encoding")).to_have_value("1252")
    assert tab.evaluate("window.reads") == ["Папка/Архив/2.SPL7"]
    tab.click("#folder-next")
    expect(tab.locator("#drawing[open] #drawing-file")).to_have_text("10.spl8")
    expect(tab.locator("#folder-next")).to_be_disabled()
    expect(tab.locator("#encoding")).to_be_hidden()
    assert tab.evaluate("window.reads") == ["Папка/Архив/2.SPL7", "Папка/Архив/10.spl8"]
    assert tab.locator("#drawing").evaluate("d => d.scrollWidth <= d.clientWidth + 1")
    tab.click("#close")

    tab.fill("#folder-filter", "bad")
    tab.press("#folder-filter", "Enter")
    expect(tab.locator("#status.error")).to_be_visible()
    expect(tab.locator("#drawing")).to_be_hidden()
    expect(tab.locator("#folder-open")).to_be_enabled()
    tab.set_input_files("#folder-input", many)
    expect(rows).to_have_count(25)
    tab.click("#folder-more")
    expect(rows).to_have_count(5)
    assert tab.evaluate("window.reads") == ["Папка/Архив/2.SPL7", "Папка/Архив/10.spl8", "Папка/bad.spl8"]
    rows.first.click()
    expect(tab.locator("#drawing[open] #drawing-file")).to_have_text("26.spl8")
    tab.click("#folder-prev")
    expect(tab.locator("#drawing[open] #drawing-file")).to_have_text("25.spl8")
    tab.click("#close")
    expect(rows.last).to_have_attribute("aria-current", "true")
    tab.click("#demo")
    expect(tab.locator("#drawing[open] #drawing-file")).to_have_text("demo.spl8")
    expect(tab.locator("#folder-nav")).to_be_hidden()
    tab.click("#close")
    tab.click("#folder-close")
    expect(rows).to_have_count(0)
    expect(tab.locator("#folder-panel")).to_be_hidden()
    assert not tab.input_value("#folder-input")
    tab.close()
    assert not errors, errors
    print("PASS  Offline folder selection, lazy reads, filter, SPL7 encoding, navigation and cleanup")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder, sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"), args=["--disable-webgl"])
        try:
            check(browser, Path(folder))
        finally:
            browser.close()
