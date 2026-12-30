"""Measure XT1 to XT2 on a 1:1 vector plot of the public indicator example."""
import argparse
import math
from pathlib import Path

import pymupdf


MM = 25.4 / 72


def terminal_centres(paths, scale=1, tolerance=.02):
    # AutoCAD and Chromium use different numbers of cubic segments per circle.
    centres = []
    for path in paths:
        rect = path["rect"]
        if any(abs(size * MM - 3 * scale) > tolerance for size in (rect.width, rect.height)):
            continue
        if sum(item[0] == "c" for item in path["items"]) >= 3:
            centres.append((rect.tl + rect.br) * .5)
    if len(centres) != 2:
        raise ValueError(f"Expected two terminal outlines, found {len(centres)}")
    return sorted(centres, key=lambda point: point.y)


def check_spacing(paths, scale=1):
    top, bottom = terminal_centres(paths, scale)
    pitch = math.dist(top, bottom) * MM
    assert abs(top.x - bottom.x) * MM < .1, (top, bottom)
    assert abs(pitch - 102 * scale) < .1, (pitch, 102 * scale)
    return pitch


def measure(doc):
    if not doc.is_pdf or doc.needs_pass or len(doc) != 1:
        raise ValueError("Expected a single PDF page without a password")
    page = doc[0]
    if page.rotation or abs(page.rect.width * MM - 210) > .5 or abs(page.rect.height * MM - 297) > .5:
        raise ValueError("Expected an unrotated A4 portrait plot")
    top, bottom = terminal_centres(page.get_drawings(), tolerance=.2)
    if abs(top.x - bottom.x) * MM > .2:
        raise ValueError("The two candidates are not vertically aligned")
    return top, bottom


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path, help="Local A4 portrait PDF plotted at 1:1")
    args = parser.parse_args()
    try:
        with pymupdf.open(args.pdf) as doc:
            top, bottom = measure(doc)
    except (OSError, ValueError, RuntimeError) as error:
        parser.error(str(error))
    points = math.dist(top, bottom)
    print(f"XT1 ({top.x:.3f}, {top.y:.3f}) pt   XT2 ({bottom.x:.3f}, {bottom.y:.3f}) pt")
    print(f"PDF {points:.3f} pt = {points * MM:.3f} mm   DXF reference 102 mm")


if __name__ == "__main__":
    main()
