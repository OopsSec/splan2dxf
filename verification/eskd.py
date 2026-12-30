"""Regression checks for selected ESKD dimensions of the public A4 exercise."""
from collections import Counter
from itertools import pairwise
import math
from pathlib import Path


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
# Regression thresholds in mm, allowing for Chromium's print rounding.
DXF_EPS = 1e-6
TEXT_EPS = 1e-5  # Height is recovered from single-precision SPL8 text corners.
PDF_EPS = .2
DOCUMENT_CODE = "УЧ.001.Э3"
INVENTORY_X = (8, 13)
INVENTORY_Y = (147, 182, 207, 232, 267, 292)
LETTER_X = (160, 165)
PARTS_X = (20, 40, 150, 160, 205)
PARTS_Y = (162, 177, 185, 193, 201, 209, 217, 225)
PARTS_HEADER = ("Поз. обозначение", "Наименование", "Кол.", "Примечание")
PARTS = (
    ("HL1", "Светодиод красный", ("HL1",)),
    ("HL2", "Светодиод жёлтый", ("HL2",)),
    ("HL3", "Светодиод зелёный", ("HL3",)),
    ("R1-R3", "Резистор 330 Ом", ("R1", "R2", "R3")),
    ("SA1-SA3", "Выключатель однополюсный", ("SA1", "SA2", "SA3")),
    ("XT1, XT2", "Зажим винтовой", ("XT1", "XT2")),
)


def _check_layout(segments, codes, eps):
    # Independent of the generator. All points are in mm from the top left.
    def edge(name, x1, y1, x2, y2, weight=70):
        target = (x1, y1, x2, y2)
        # A reader may return either end of a stroke first.
        for pair, dxf_weight in segments.items():
            for start, end in (pair, pair[::-1]):
                if all(abs(a - b) <= eps for a, b in zip(start + end, target)):
                    if dxf_weight is not None and dxf_weight != weight:
                        raise ValueError(f"Frame lineweights changed at {name} {target}")
                    return
        raise ValueError(f"Missing or shifted {name} edge from ({x1}, {y1}) to ({x2}, {y2}) mm")

    # GOST R 2.104-2023, form 1 and its placement on portrait A4.
    for y in (5, 292):
        edge("frame", 20, y, 205, y)
    for x in (20, 205):
        edge("frame", x, 5, x, 292)
    edge("title block", 20, 237, 205, 237)
    # Three full strokes bound field 2 below the shared top edge of Form 1.
    edge("field 2 left", 85, 237, 85, 292)
    edge("field 2 right", 195, 237, 195, 252)
    edge("field 2 bottom", 85, 252, 205, 252)
    edge("field 26", 20, 19, 90, 19)
    edge("field 26", 90, 19, 90, 5)
    for x in INVENTORY_X:
        edge("inventory column", x, 147, x, 292)
    for y in INVENTORY_Y:
        edge("inventory row", 8, y, 20, y)
    for x in LETTER_X:
        edge("letter column", x, 257, x, 272)
    # Test the fixture's baseline centres, not a font-dependent ink bounding box.
    # Moving the whole label one mm can leave both ends inside the correct cell.
    centres = {"field 26": (55, 9.6923), "title block": (140, 247.7308)}
    if sorted(cell for cell, x, y in codes) != sorted(centres):
        raise ValueError("Expected one upright and one inverted document code in their cells")
    for cell, x, y in codes:
        cx, cy = centres[cell]
        if abs(x - cx) > max(eps, .001) or abs(y - cy) > max(eps, .001):
            raise ValueError(f"Shifted document code in {cell}")

    # GOST 2.701-2008, 5.7. This example uses six rows and the minimum 12 mm gap.
    for x in PARTS_X[1:-1]:
        edge("parts column", x, 162, x, 225)
    for y in PARTS_Y:
        edge("parts row", 20, y, 205, y, 70 if y in (162, 177, 225) else 30)


def _cell(x, y, direction):
    if 20 < x < 90 and 5 < y < 19 and direction == -1:
        return "field 26"
    if 85 < x < 195 and 237 < y < 252 and direction == 1:
        return "title block"
    raise ValueError("Misplaced or rotated document code")


def _check_cells(cells, include_header=False):
    expected = {(i, j): text for i, (ref, name, refs) in enumerate(PARTS)
                for j, text in enumerate((ref, name, str(len(refs))))}
    if include_header:
        expected.update({(-1, j): text for j, text in enumerate(PARTS_HEADER)})
    if cells != expected:
        raise ValueError("Parts references, names or quantities differ from the expected cells")


def _check_parts(doc):
    # GOST 2.701-2008, 5.7.6. Check this fixture's six rows independently of
    # entity order, including the two different ways it groups references.
    cells = {}
    for label in doc.modelspace().query('TEXT[layer=="SP_FRAME"]'):
        d = label.dxf
        y = 297 - d.insert.y
        if not (177 < y < 225 and d.insert.x >= 20):
            continue
        row = int((y - 177) // 8)
        if d.halign != 5 or not d.hasattr("align_point") or d.align_point.y != d.insert.y:
            raise ValueError(f"Expected horizontal FIT text on row {row + 1}")
        for col, (left, right) in enumerate(pairwise(PARTS_X)):
            if left < d.insert.x < d.align_point.x < right:
                break
        else:
            raise ValueError(f"Parts label outside its column on row {row + 1}")
        if (row, col) in cells:
            raise ValueError(f"Two labels in the same parts cell on row {row + 1}")
        cells[row, col] = d.text
    _check_cells(cells)

    references = Counter(ref for _, _, refs in PARTS for ref in refs)
    grouped = []
    for _, group in doc.groups:
        group_refs = [e.dxf.text for e in group if e.dxftype() == "TEXT" and e.dxf.text in references]
        if len(group_refs) != 1:
            raise ValueError("Expected one listed reference per symbol group")
        grouped.extend(group_refs)
    if Counter(grouped) != references:
        raise ValueError("Symbol groups do not match the parts list")


def check_dxf(doc):
    if doc.units != 4 or doc.header["$LIMMIN"] != (0, 0) or doc.header["$LIMMAX"] != (210, 297):
        raise ValueError("Expected a 210 × 297 mm drawing at the origin")

    def point(p):
        return float(p[0]), 297 - float(p[1])

    segments, codes = {}, []
    for entity in doc.modelspace().query('*[layer=="SP_FRAME"]'):
        d = entity.dxf
        if entity.dxftype() == "LINE":
            segments[point(d.start), point(d.end)] = d.lineweight
        elif entity.dxftype() == "LWPOLYLINE" and not entity.has_arc:
            for pair in pairwise(map(point, entity.get_points("xy"))):
                segments[pair] = d.lineweight
        elif entity.dxftype() == "TEXT" and d.text == DOCUMENT_CODE:
            # FIT text also gets its direction from the two alignment points.
            if d.halign != 5 or not d.hasattr("align_point"):
                raise ValueError("Expected a FIT document code")
            start, end = point(d.insert), point(d.align_point)
            direction = {0: 1, 180: -1}.get(d.rotation % 360)
            if start[1] != end[1] or direction is None or (end[0] - start[0]) * direction <= 0:
                raise ValueError("Unexpected document code direction")
            cell = _cell(*start, direction)
            _cell(*end, direction)
            expected = 5 if cell == "field 26" else 7
            if not math.isclose(d.height, expected, abs_tol=TEXT_EPS):
                raise ValueError(f"Expected {expected} mm for the document code in {cell}")
            codes.append((cell, (start[0] + end[0]) / 2, start[1]))
    _check_layout(segments, codes, DXF_EPS)
    _check_parts(doc)
    # DXF 370 records lineweight in hundredths of a millimetre.
    model = doc.modelspace()
    frame_weights = Counter()
    for e in model.query('LINE LWPOLYLINE CIRCLE'):
        d = e.dxf
        if d.layer == "SP_FRAME":
            frame_weights[d.lineweight] += 1
            if e.dxftype() == "LWPOLYLINE" and d.lineweight != 70:
                raise ValueError("Expected 0.7 mm outlines for the frame and field 26")
        elif d.lineweight != 40:
            raise ValueError(f"Unexpected lineweight on {d.layer}")
    # A permitted size can still be wrong for this particular drawing.
    if frame_weights != {30: 13, 70: 36}:
        raise ValueError(f"Frame lineweights changed: {frame_weights}")
    sizes = {2.5: 28, 3.5: 35, 5: 2, 7: 1}
    heights = Counter()
    for e in model.query("TEXT"):
        h = e.dxf.height
        nominal = min(sizes, key=lambda size: abs(h - size))
        if not math.isclose(h, nominal, abs_tol=TEXT_EPS):
            raise ValueError(f"Unexpected text height of {h} mm")
        heights[nominal] += 1
    if heights != sizes:
        raise ValueError(f"Distribution of text heights changed: {heights}")


def _printed_parts(words):
    from terminal_spacing import MM

    # PDF extraction can group words across different cells into one line.
    # Assign by position, then reconstruct the two-line heading in reading order.
    cells = {}
    for x0, y0, x1, y1, word, *_ in words:
        x0, y0, x1, y1 = (v * MM for v in (x0, y0, x1, y1))
        if not (20 < (x0 + x1) / 2 < 205 and 162 < (y0 + y1) / 2 < 225):
            continue
        col = next((i for i, (a, b) in enumerate(pairwise(PARTS_X))
                    if a - PDF_EPS <= x0 < x1 <= b + PDF_EPS), None)
        row = next((i for i, (a, b) in enumerate(pairwise(PARTS_Y), -1)
                    if a - PDF_EPS <= y0 < y1 <= b + PDF_EPS), None)
        if col is None or row is None:
            raise ValueError(f"Printed parts word crosses a grid line: {word}")
        cells.setdefault((row, col), []).append((round(y0), x0, word))
    _check_cells({k: " ".join(w for _, _, w in sorted(v)) for k, v in cells.items()},
                 include_header=True)


def _printed_strokes(page):
    import pymupdf
    from terminal_spacing import MM

    # Measure short cross-sections after rendering. A PDF content transform
    # can change the physical width of a stroke without changing its operand.
    dpi = 1270  # 50 pixels/mm
    horizontal = [(120, 5, .7), (95, 42, .4), (120, 185, .3)]
    horizontal.extend((16, y, .7) for y in INVENTORY_Y)
    vertical = [(x, 150, .7) for x in INVENTORY_X] + [(x, 264, .7) for x in LETTER_X]
    for x, y, width in horizontal + vertical:
        area = pymupdf.Rect(x - 1, y - 1, x + 1, y + 1) * (1 / MM)
        pix = page.get_pixmap(clip=area, dpi=dpi, colorspace=pymupdf.csGRAY, alpha=False)
        if (x, y, width) in vertical:
            start = pix.height // 2 * pix.stride
            section = pix.samples[start:start + pix.width]
        else:
            section = pix.samples[pix.width // 2::pix.stride]
        actual = sum(level < 128 for level in section) * 25.4 / dpi
        if abs(actual - width) > 2 * 25.4 / dpi + 1e-9:  # allow two pixels of rounding
            raise ValueError(f"Printed stroke at ({x}, {y}) measures {actual:.2f} mm, expected {width} mm")


def check_pdf(doc):
    from terminal_spacing import MM

    if len(doc) != 1 or doc[0].rotation:
        raise ValueError("Expected one unrotated page")
    page = doc[0]
    if abs(page.rect.width * MM - 210) > PDF_EPS or abs(page.rect.height * MM - 297) > PDF_EPS:
        raise ValueError("Expected a 210 × 297 mm page")

    def point(p):
        return p[0] * MM, p[1] * MM

    segments, codes = [], []
    for path in page.get_drawings():
        if path["type"] != "s":
            continue
        for kind, *args in path["items"]:
            if kind == "l":
                segments.append((point(args[0]), point(args[1])))
            elif kind in ("re", "qu"):
                shape = args[0]
                if kind == "re":
                    shape = shape.quad
                corners = shape.ul, shape.ur, shape.lr, shape.ll
                segments.extend(pairwise(map(point, (*corners, corners[0]))))
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            if "".join(s["text"] for s in line["spans"]).strip() == DOCUMENT_CODE:
                direction = line["dir"][0]
                x0, y0, x1, y1 = line["bbox"]
                cell = _cell(x0 * MM, y0 * MM, direction)
                _cell(x1 * MM, y1 * MM, direction)
                codes.append((cell, (x0 + x1) * MM / 2, line["spans"][0]["origin"][1] * MM))
    # In a PDF the stroke operands are in the current user space. Check the
    # effective lineweights on the render instead of interpreting them as DXF.
    _check_layout(dict.fromkeys(segments), codes, PDF_EPS)
    _printed_parts(page.get_text("words"))
    _printed_strokes(page)


if __name__ == "__main__":
    import ezdxf
    import pymupdf

    check_dxf(ezdxf.readfile(EXAMPLES / "indicator.dxf"))
    with pymupdf.open(EXAMPLES / "indicator.pdf") as pdf:
        check_pdf(pdf)
    print("PASS  A4 DXF and PDF frame, title block outline, document codes and parts grid")
