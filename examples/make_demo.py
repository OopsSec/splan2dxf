"""Build the synthetic switch and LED example, then draw its converted DXF."""
import argparse
import math
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
from xml.sax.saxutils import escape

import ezdxf

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "verification"))
import fixtures as spl

W, H = 160, 80  # mm


def color(rgb):
    return int.from_bytes(bytes.fromhex(rgb), "little")  # SPLAN80 COLORREF


INK, BLUE, RED = map(color, ("193554", "1164bc", "d53838"))


def mm(*pairs):
    return [(10*x, 10*y) for x, y in pairs]


def wire(*pairs, ink=BLUE, width=6, end=0):
    return spl.line(*mm(*pairs), width=width, color=ink, end=end, size=2 if end else 0)


def contact(x, y, r):
    # The vendor viewer expects a sampled ellipse, even for a circle.
    points = [(x+r*math.cos(a*math.tau/32), y-r*math.sin(a*math.tau/32)) for a in range(32)]
    return spl.oval(mm(*points), (10*x, 10*y), width=7, color=INK)


def caption(s, x, y, width, height=8, ink=INK, bold=False):
    left, right = x-width/2, x+width/2
    top, bottom = y-height/2, y+height/2
    box = mm((left, top), (right, top), (right, bottom), (left, bottom))
    return spl.label(s, box, face=int(bold), color=ink, link="")


def group(*items):
    return b"\x06" + spl.integer(len(items)-1) + b"".join(items)


def indicator(value="330", name="Тест", *, components=False):
    # The one-sheet demo exercises plain graphics groups. The three-sheet
    # example uses component records so a CSV has references and values.
    def symbol(ref, title, *items):
        if not components:
            return group(*items)
        geometry, tag, rating = items[:-2], items[-2], items[-1]
        return (b"\x07" + spl.integer(len(geometry) - 1) + b"".join(geometry)
                + tag[1:] + spl.text(ref) + rating[1:] + bytes((1, 0, 1, 1))
                + spl.text(title) + spl.text(ref.rstrip("0123456789"))
                + bytes(17) + spl.text("") * 4 + bytes(10))

    switch = symbol("S1", "Выключатель",
        contact(34, 26, 1.5), contact(54, 26, 1.5),
        wire((35.3, 25.3), (52, 15.6), ink=INK, width=8),
        caption("S1", 44, 10, 9, bold=True), caption("Ключ", 44, 37, 16))
    resistor = symbol("R1", "Резистор",
        spl.head(2, width=7, color=INK, clear=0, fill=color("e5f1ff"))
        + spl.points(*mm((74, 22), (94, 22), (94, 30), (74, 30), (74, 22)))
        + bytes(31),
        caption("R1", 84, 10, 9, bold=True), caption(value + " Ω", 84, 37, 18))
    led = symbol("VD1", "Светодиод",
        spl.head(5, width=6, color=RED, clear=0, fill=RED) + spl.integer(2)
        + spl.points(*mm((120, 37), (134, 37), (127, 49))) + bytes(27),
        wire((120, 49), (134, 49), ink=INK, width=8),
        wire((135, 40), (144, 31), ink=RED, width=5, end=2),
        wire((139, 45), (148, 36), ink=RED, width=5, end=2),
        caption("VD1", 127, 12, 13, bold=True),
        caption("Красный", 105, 46, 26, ink=RED))
    sheet = spl.page(
        wire((16, 26), (32.5, 26)), wire((55.5, 26), (74, 26)),
        wire((94, 26), (127, 26), (127, 37)),
        wire((127, 49), (127, 60), (16, 60)),
        contact(14, 26, 2), contact(14, 60, 2),
        caption("+5 В", 14, 16, 15, ink=BLUE, bold=True),
        caption("GND", 14, 70, 15, ink=BLUE, bold=True),
        switch, resistor, led, width=W, height=H)
    # A nonzero view zoom and page scale are needed in the vendor viewer.
    body = bytearray(sheet[len(spl.text("Тест")):])
    struct.pack_into("<f", body, 20, .45)
    struct.pack_into("<di", body, len(body) - 102 + 16, 1.0, 1)
    return spl.text(name) + body


def document(*sheets):
    data = bytearray(spl.project(*sheets))
    data[8:11] = bytes.fromhex("46 40 00")
    data[16] = 1
    return bytes(data)


def circuit():
    return document(indicator())


def variants():
    return document(*(indicator(value, "R1 · " + value + " Ω", components=True) for value in ("330", "470", "680")))


def svg_entity(e):
    """Only the entity classes and horizontal FIT text used by this drawing."""
    d, kind = e.dxf, e.dxftype()
    ink = "#%06x" % d.true_color

    def xy(p):
        return f"{p[0]:g},{H-p[1]:g}"

    if kind == "TEXT":
        x, y, _ = d.insert
        weight = 700 if d.style.endswith("_1") else 400
        return (f'<text x="{x:g}" y="{H-y:g}" fill="{ink}" font-weight="{weight}" '
                f'font-size="{d.height/0.7:g}" textLength="{d.align_point.x-x:g}" '
                f'lengthAdjust="spacingAndGlyphs">{escape(d.text)}</text>')
    if kind in ("HATCH", "SOLID"):
        vertices = e.paths[0].vertices if kind == "HATCH" else e.vertices()
        return f'<polygon points="{" ".join(map(xy, vertices))}" fill="{ink}"/>'
    stroke = f'stroke="{ink}" stroke-width="{d.lineweight/100:g}" fill="none"'
    if kind == "CIRCLE":
        return (f'<circle cx="{d.center.x:g}" cy="{H-d.center.y:g}" '
                f'r="{d.radius:g}" {stroke}/>')
    if kind == "LINE":
        return f'<path d="M{xy(d.start)} L{xy(d.end)}" {stroke}/>'
    if kind == "LWPOLYLINE":
        tag = "polygon" if e.closed else "polyline"
        return f'<{tag} points="{" ".join(map(xy, e))}" {stroke}/>'
    raise ValueError(f"Unexpected entity {kind}")


def preview(path):
    doc = ezdxf.readfile(path)
    audit = doc.audit()
    if audit.errors or audit.fixes or doc.units != 4 or doc.header["$LIMMAX"] != (W, H):
        raise ValueError("Unexpected DXF structure, units or page size")
    elements = "\n    ".join(svg_entity(e) for e in doc.modelspace())
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="600" viewBox="0 0 {W} {H}">
  <title>5 V LED indicator · Светодиодный индикатор 5 В</title>
  <defs>
    <pattern id="grid" width="4" height="4" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r=".11" fill="#c7d9ee"/>
    </pattern>
  </defs>
  <rect width="{W}" height="{H}" fill="#f8fbff"/>
  <rect width="{W}" height="{H}" fill="url(#grid)"/>
  <g stroke-linecap="round" stroke-linejoin="round" font-family="Arial, Liberation Sans, sans-serif">
    {elements}
  </g>
</svg>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("converter", type=Path)
    args = parser.parse_args()
    with TemporaryDirectory() as tmp:
        source = Path(tmp, "demo.spl8")
        source.write_bytes(circuit())
        (HERE / "variants.spl8").write_bytes(variants())
        subprocess.run([args.converter.resolve(), "--quiet", source], check=True)
        drawing = source.with_suffix(".dxf")
        svg = preview(drawing)
        for path in (source, drawing):
            (HERE / path.name).write_bytes(path.read_bytes())
        (HERE / "demo.svg").write_text(svg, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
