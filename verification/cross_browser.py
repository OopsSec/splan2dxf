"""Exercise the generated viewer and its actual downloads in Firefox or WebKit."""
import argparse
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from freecad_text import patch, patch_many
from xlsx import check_archive, serve


def check_width(tab, selector):
    # The drawing itself may scroll when zoomed. The controls must still fit.
    element = tab.locator(selector)
    expect(element).to_be_visible()
    content, available = element.evaluate("el => [el.scrollWidth, el.clientWidth]")
    assert 0 < content <= available + 1, (selector, content, available)


def check_viewer(tab, base):
    tab.goto(base + "ru/otkryt-spl8/#a4")
    expect(tab.locator("#drawing[open] #drawing-file")).to_have_text("indicator.spl8")
    expect(tab.locator("#dimensions")).to_contain_text("210 × 297")
    tab.fill("#find-label", "светодиод красный")
    expect(tab.locator("#match")).to_have_text("1 / 1")
    tab.locator("#drawing-image").evaluate("img => img.decode()")
    check_width(tab, "#drawing")
    tab.click("#close")
    check_width(tab, "html")

    # Exercise the link used in the three-sheet guide, including a fresh page load.
    tab.goto(base + "spl8-viewer/#sheets")
    expect(tab.locator("#drawing[open] #drawing-file")).to_have_text("variants.spl8")
    tab.fill("#find-label", "680")
    expect(tab.locator("#sheet")).to_have_value("2")
    tab.fill("#find-label", "R1")
    expect(tab.locator("#match")).to_have_text("1 / 3")
    check_width(tab, "#drawing")
    tab.click("#pick-sheets")
    check_width(tab, "#sheet-selector")
    tab.click("#pick-none")
    expect(tab.locator("#pick-apply")).to_be_disabled()
    for index in (2, 0):
        tab.locator("#pick-list label").nth(index).click()
    tab.click("#pick-apply")
    expect(tab.locator("#print-range")).to_have_value("3,1")
    # Shared with the Chromium suite. Verify ZIP integrity, order, ratings and geometry.
    check_archive(tab)
    check_width(tab, "#drawing")
    tab.click("#close")
    check_width(tab, "html")


def check_return(tab, base):
    # Exercise the same byte patch as apply, without requiring FreeCAD in CI.
    source = Path("examples/indicator.dxf").read_bytes()
    old = ("330", 106.000001, 245.384617)
    new = ("470", *old[1:])
    try:
        patch(source, old, new, ("R2", "330", "470"))
    except ValueError as exc:
        assert "unique GROUP" in str(exc)
    else:
        raise AssertionError("accepted R1 as R2")
    result = patch(source, old, new, ("R1", "330", "470"))
    assert sum(a != b for a, b in zip(source, result, strict=True)) == 2
    tab.goto(base + "DXFCheck.html#ru")
    tab.click("#try-indicator")
    expect(tab.locator("#dxf-status")).to_have_text("indicator.dxf")
    tab.set_input_files("#second-dxf", {"name": "return.dxf", "mimeType": "image/vnd.dxf",
                                       "buffer": result})
    report = tab.locator("#dxf-content")
    expect(report).to_have_attribute("data-changes", "1")
    expect(report.locator(".dxf-edit bdi")).to_have_text(["«330»", "«470»"])
    expect(tab.locator("#dxf-results .changed")).to_have_count(0)
    check_width(tab, "html")
    print("PASS  one R1 value correction, no inventory differences, wrong group refused")

    middle = ("330", 106.000001, 206.384617)
    changes = [(middle, ("560", *middle[1:])), (old, new)]
    first, second = ("R1", "330", "470"), ("R2", "330", "560")
    for wrong in ([], [first], [first, first], [("R1", "330", "560"), ("R2", "330", "470")]):
        try:
            patch_many(source, changes, wrong)
        except ValueError:
            continue
        raise AssertionError(wrong)
    pair, refs = patch_many(source, changes, [first, second])
    assert refs == ["R2", "R1"]
    assert pair == patch(result, *changes[0], second)
    assert sum(a != b for a, b in zip(source, pair, strict=True)) == 4
    tab.set_input_files("#second-dxf", {"name": "pair.dxf", "mimeType": "image/vnd.dxf",
                                       "buffer": pair})
    expect(report).to_have_attribute("data-changes", "2")
    rows = report.locator(".dxf-edit")
    expect(rows).to_have_count(2)
    assert sorted(row.locator("bdi").all_text_contents() for row in rows.all()) == [
        ["«330»", "«470»"], ["«330»", "«560»"]]
    expect(tab.locator("#dxf-results .changed")).to_have_count(0)
    check_width(tab, "html")
    print("PASS  two edits, no inventory differences, swapped and incomplete requests refused")


def check_decimal_return(tab):
    # Modify only the example's TEXT value, keeping its original Fit anchors.
    demo = Path("examples/demo.dxf").read_bytes()
    source = demo.replace("330 Ω".encode(), "4,7 кОм".encode())
    old = ("4,7 кОм", 75.48, 41.4)
    new = ("6,8 кОм", *old[1:])
    result = patch(source, old, new, ("R1", old[0], new[0]))
    assert result == demo.replace("330 Ω".encode(), new[0].encode())
    for text in ("6.8 кОм", "68,0 кОм", "6,8 kОм", "6,8\u00a0кОм", "6,8", "-6,8 кОм"):
        try:
            patch(source, old, (text, *old[1:]), ("R1", old[0], text))
        except ValueError:
            continue
        raise AssertionError(text)
    tab.set_input_files("#dxf-input", {"name": "decimal.dxf", "mimeType": "image/vnd.dxf",
                                      "buffer": source})
    expect(tab.locator("#dxf-status")).to_have_text("decimal.dxf")
    tab.set_input_files("#second-dxf", {"name": "edited.dxf", "mimeType": "image/vnd.dxf",
                                       "buffer": result})
    report = tab.locator("#dxf-content")
    expect(report).to_have_attribute("data-changes", "1")
    expect(report.locator(".dxf-edit bdi")).to_have_text(["«4,7 кОм»", "«6,8 кОм»"])
    expect(tab.locator("#dxf-results .changed")).to_have_count(0)
    check_width(tab, "html")
    print("PASS  one decimal change, Cyrillic unit and decimal comma preserved")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine", choices=("firefox", "webkit"))
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1] / "build/pages"
    expect.set_options(timeout=25000)
    with serve(root.resolve(strict=True)) as base, sync_playwright() as pw:
        browser = getattr(pw, args.engine).launch()
        try:
            tab = browser.new_page(viewport={"width": 320, "height": 820}, accept_downloads=True)
            errors = []
            tab.on("pageerror", lambda error: errors.append(str(error)))
            check_viewer(tab, base)
            check_return(tab, base)
            check_decimal_return(tab)
            assert not errors, errors
            print(f"PASS  {args.engine} {browser.version}, 320 px, A4, Cyrillic search and DXF sheets 3,1")
        finally:
            browser.close()


if __name__ == "__main__":
    main()
