"""Check the offline A4 example, including its actual print output. Run after site/build.py."""
import argparse
from collections import Counter
import math
import os
from pathlib import Path
import xml.etree.ElementTree as ET

import ezdxf
from playwright.sync_api import sync_playwright
import pymupdf

from terminal_spacing import MM, check_spacing


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
VIEWER = EXAMPLES.parent / "build/pages/SPlanViewer.html"


def check_print(doc, labels):
    assert len(doc) == 1
    page = doc[0]
    assert abs(page.rect.width * MM - 210) < .25 and abs(page.rect.height * MM - 297) < .25
    assert not page.get_images()
    # A PDF reader may join labels from two adjacent table cells into one line.
    assert Counter(w[4] for w in page.get_text("words")) == Counter(w for s in labels for w in s.split())
    # The print guide uses these queries on both the saved and freshly generated PDF.
    assert len(page.search_for("HL1")) == 2
    assert len(page.search_for("Светодиод красный")) == 1
    paths = [p for p in page.get_drawings() if p["type"] == "s"]
    boxes = [p["rect"] for p in paths]
    assert all(page.rect.contains(r) for r in boxes if not r.is_empty)
    assert any(abs(r.width * MM - 185) < .2 and abs(r.height * MM - 287) < .2 for r in boxes)
    return check_spacing(paths)


def check_cad():
    doc = ezdxf.readfile(EXAMPLES / "indicator.dxf")
    audit = doc.audit()
    assert not audit.fixes and not audit.errors
    assert doc.units == 4 and doc.header["$LIMMAX"] == (210, 297)
    m = doc.modelspace()
    assert len(doc.groups) == 11 and len(m) == 162
    terminals = m.query("CIRCLE")
    assert len(terminals) == 2 and math.isclose(math.dist(*(e.dxf.center for e in terminals)), 102)
    assert len(m.query('LINE[layer=="SP_WIRE"]')) > 0
    # Hide SP_FRAME and only the circuit and its own labels should remain.
    assert len(m.query('TEXT[layer!="SP_FRAME"]')) == 16
    assert len(m.query('HATCH[layer=="SP_DOT"]')) == 4
    labels = [e.dxf.text for e in m.query("TEXT")]
    assert len(labels) == 66
    return labels


def crop(svg):
    # Reuse the rendered geometry without the form or parts list.
    root = ET.fromstring(svg)
    root.set("viewBox", "26 22 165 137")
    # Percentage-sized backgrounds start at 0,0. Match the crop origin
    # explicitly so the right and bottom edges stay white in dark themes.
    root[0].attrib.update(x="26", y="22", width="165", height="137")
    root.set("width", "660")
    root.set("height", "548")
    start = next(i for i, e in enumerate(root) if e.tag.endswith("}circle"))
    for element in list(root)[1:start]:
        root.remove(element)
    ET.register_namespace("", "http://www.w3.org/2000/svg")
    return ET.tostring(root, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true", help="Save the SVG, crop and PDF from Chromium")
    args = parser.parse_args()
    labels = check_cad()
    with sync_playwright() as runner:
        browser = runner.chromium.launch(executable_path=os.getenv("CHROMIUM"))
        tab = browser.new_page(offline=True)
        tab.goto(VIEWER.as_uri() + "#ru")
        tab.click("#indicator")
        tab.wait_for_selector("#drawing[open] #print-sheet:enabled")
        with tab.expect_download() as download:
            tab.click("#save-svg")
        svg = download.value.path().read_bytes()
        with pymupdf.open(stream=tab.pdf(prefer_css_page_size=True), filetype="pdf") as doc:
            fresh_spacing = check_print(doc, labels)
            if args.refresh:
                doc.set_metadata({"title": "Блок индикации. Схема электрическая принципиальная",
                                  "author": "splan2dxf"})
                doc[0].set_mediabox(pymupdf.Rect(0, 0, 210 / MM, 297 / MM))
                doc.save(EXAMPLES / "indicator.pdf", garbage=4, deflate=True)
                (EXAMPLES / "indicator.svg").write_bytes(svg)
                (EXAMPLES / "circuit.svg").write_bytes(crop(svg))
        browser.close()
    assert (EXAMPLES / "indicator.svg").read_bytes() == svg
    assert (EXAMPLES / "circuit.svg").read_bytes() == crop(svg)
    with pymupdf.open(EXAMPLES / "indicator.pdf") as saved:
        saved_spacing = check_print(saved, labels)
    print("PASS  A4, 66 labels, 11 groups, vector PDF, Latin and Cyrillic search, 185 x 287 mm frame")
    print(f"PASS  XT1 to XT2 in mm: DXF 102, saved PDF {saved_spacing:.3f}, fresh PDF {fresh_spacing:.3f}")


if __name__ == "__main__":
    main()
