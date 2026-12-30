"""Compare synthetic drawings in the actual offline viewer. No HTTP server."""
import os
from pathlib import Path
import tempfile

from playwright.sync_api import expect, sync_playwright
import pymupdf

from fixtures import label, legacy7, legacy7_project, line, page, project


def source(data, name="B.spl8"):
    return {"name": name, "buffer": data, "mimeType": "application/octet-stream"}


def verify(browser, viewer):
    tab = browser.new_page(offline=True, locale="ru-RU", viewport={"width": 375, "height": 812})
    tab.set_default_timeout(8000)
    errors = []
    tab.on("pageerror", lambda err: errors.append(str(err)))
    tab.context.on("request", lambda req: errors.append(req.url[:100]) if
                   req.url.split("#")[0] != viewer and not req.url.startswith(("blob:", "data:")) else None)
    tab.goto(viewer + "#compare")
    item = tab.locator

    def ready():
        tab.wait_for_selector("#diff-print:enabled")
        tab.eval_on_selector("#drawing-image", "img => img.decode()")

    def check_counts(old, new):
        ready()
        expect(item("#diff-removed")).to_have_text(f"Убрано {old}")
        expect(item("#diff-added")).to_have_text(f"Добавлено {new}")

    def second(data, name="B.spl8"):
        tab.set_input_files("#diff-file", source(data, name))
        expect(item("#diff-status")).to_have_text("")
        expect(item("#diff-name-b")).to_contain_text(name)

    def drawing():
        tab.eval_on_selector("#drawing-image", "img => img.decode()")
        return item("#drawing-image").screenshot()

    check_counts(1, 1)
    expect(item("#diff-text")).to_contain_text("330 Ω")
    expect(item("#diff-text")).to_contain_text("470 Ω")
    views = []
    for mode in ("old", "new"):
        tab.click("#diff-next")
        expect(item("#diff-" + mode)).to_have_attribute("aria-pressed", "true")
        expect(item("#diff-focus")).to_be_visible()
        views.append(drawing())
    assert views[0] != views[1]
    with pymupdf.open(stream=tab.pdf(prefer_css_page_size=True), filetype="pdf") as pdf:
        assert len(pdf) == 1
        content = pdf[0].get_text()
        assert "330 Ω" in content and "470 Ω" in content and "splan2dxf" in content
    tab.set_input_files("#diff-file", source(project(page(line()))))
    expect(item("#diff-reset")).to_be_visible()
    tab.set_input_files("#diff-file", source(b"broken"))
    expect(item("#diff-status.problem")).to_be_visible()
    tab.click("#diff-reset")
    check_counts(1, 1)
    expect(item("#diff-status")).to_be_empty()
    tab.keyboard.press("Escape")
    expect(item("#drawing[open] #compare")).to_be_visible()
    tab.click("#close")

    caption = '<img src="bad"> & 100 Ω'
    before = project(page(line(), label(caption)))
    tab.set_input_files("#file", source(before, "A.spl8"))
    tab.wait_for_selector("#drawing[open]")
    target = item("#save-cad").get_attribute("href")
    tab.click("#compare")
    second(project(page(line(), line(), label(caption)), page(label("extra"))))
    check_counts(0, 1)
    tab.click("#diff-pages button:nth-of-type(2)")
    check_counts(0, 1)
    expect(item("#diff-old")).to_be_disabled()
    expect(item("#diff-note")).to_contain_text("Нет листа")
    tab.click("#diff-pages button:nth-of-type(1)")
    # A1 and B2 form a deliberately unaligned pair. Decoding B again
    # must not silently switch to B1 or change the printed report.
    second(legacy7_project(("One", "A"), ("Two", "Ключ")), "pair.spl7")
    tab.select_option("#diff-b", "1")
    expect(item("#diff-text")).to_contain_text("Ключ")
    tab.select_option("#diff-code", "1252")
    expect(item("#diff-name-b")).to_contain_text("1252")
    expect(item("#diff-a")).to_have_value("0")
    expect(item("#diff-b")).to_have_value("1")
    expect(item("#diff-text")).to_contain_text("Êëþ÷")
    ready()
    with pymupdf.open(stream=tab.pdf(prefer_css_page_size=True), filetype="pdf") as pdf:
        assert "Êëþ÷" in pdf[0].get_text()
    second(project(page(label(caption), line())), "reversed.spl8")
    check_counts(0, 0)
    expect(item("#diff-note")).to_contain_text("Порядок")
    second(project(page(line(), label(caption), width=310)), "wide.spl8")
    check_counts(0, 0)
    expect(item("#diff-note")).to_contain_text("Размеры")
    second(legacy7("Плата", "Ключ"), "B.SPL7")
    check_counts(2, 1)
    expect(item("#diff-text")).to_contain_text(caption)
    expect(item("#diff-text img")).to_have_count(0)
    expect(item("#diff-text")).to_contain_text("Ключ")
    tab.select_option("#diff-code", "1252")
    expect(item("#diff-text")).to_contain_text("Êëþ÷")
    tab.set_input_files("#diff-file", source(b"not a schematic"))
    expect(item("#diff-status.problem")).to_be_visible()
    expect(item("#diff-name-b")).to_contain_text("B.SPL7")
    expect(item("#diff-text")).to_contain_text("Êëþ÷")
    tab.click("#diff-back")
    expect(item("#save-cad")).to_have_attribute("href", target)
    expect(item("#drawing-file")).to_have_text("A.spl8")
    expect(item("#diff-report")).to_have_count(0)
    expect(item("#print-sheet")).to_be_enabled()

    # Unsupported line ends disappear from the preview. An identical SVG
    # must not mask conversion warnings in the viewer or the printed report.
    def first_line(end):
        tab.click("#close")
        tab.set_input_files("#file", source(project(page(line(end=end))), f"A-{end}.spl8"))
        tab.wait_for_selector("#drawing[open]")
        tab.click("#compare")

    def compare_line(end, *warnings):
        second(project(page(line(end=end))), f"B-{end}.spl8")
        check_counts(0, 0)
        note = item("#diff-note")
        expect(note).to_be_visible()
        assert note.evaluate("el => el.scrollWidth <= el.clientWidth + 1")
        with pymupdf.open(stream=tab.pdf(prefer_css_page_size=True), filetype="pdf") as pdf:
            assert len(pdf) == 1
            printed = pdf[0].get_text()
        for text in (note.inner_text(), printed):
            text = " ".join(text.split())
            assert text.count("Неизвестное окончание линии") == len(warnings), text
            assert ("В объектах предпросмотра различий нет." in text) == (not warnings), text
            for warning in warnings:
                assert warning in text, text

    first_line(13)
    warning_a = "A · Неизвестное окончание линии 13 (1)"
    expect(item("#diff-note")).to_contain_text(warning_a)
    compare_line(0, warning_a)
    compare_line(14, warning_a, "B · Неизвестное окончание линии 14 (1)")
    first_line(0)
    compare_line(13, "B · Неизвестное окончание линии 13 (1)")
    compare_line(0)  # Replacing B must clear its warning and restore the clean verdict.

    # File warnings apply across sheets. Show them once for two sheets of A,
    # keep genuine differences visible and avoid a misleading equality sign.
    tab.click("#close")
    tab.set_input_files("#file", source(project(page(line(end=13)), page(line())), "pair.spl8"))
    tab.click("#compare")
    check_counts(0, 0)
    assert item("#diff-note").inner_text().count("Неизвестное окончание линии") == 1
    second(project(page(line()), page(line(), label("extra"))), "other.spl8")
    expect(item("#diff-pages button")).to_have_text(["1 ?", "2 ≠"])
    tab.click("#diff-pages button:nth-of-type(2)")
    check_counts(0, 1)
    expect(item("#diff-note")).to_contain_text(warning_a)
    expect(item("#diff-text")).to_contain_text("extra")
    tab.click("#diff-reset")
    check_counts(0, 0)
    assert item("#diff-note").inner_text().count("Неизвестное окончание линии") == 1
    assert not errors, errors
    tab.close()
    print("PASS  Comparison, duplicates, order, sheet count, sizes, encoding, warnings, PDF and original download")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        path = Path(tmp).resolve() / "SPlanViewer.html"
        path.write_bytes((Path(__file__).resolve().parents[1] / "build/pages" / path.name).read_bytes())
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
        try:
            verify(browser, path.as_uri())
        finally:
            browser.close()
