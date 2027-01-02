"""Preview Fit recovery on two trusted DXFs. A third, unused path writes a new DXF 2010."""
import argparse
from collections import Counter, defaultdict
from io import StringIO
import math
from pathlib import Path
import re

import ezdxf
from ezdxf.entities import Text
from ezdxf.enums import TextEntityAlignment
from ezdxf.lldxf.tagwriter import TagCollector, TagWriter

LIMIT = 8 << 20
EPS = 1e-5  # millimetres, for matching only
VERSION = "AC1024"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_bytes(path):
    require(path.is_file() and path.suffix.lower() == ".dxf", "expected a local DXF file")
    with path.open("rb") as stream:
        return stream.read(LIMIT + 1)


def sections(text):
    """Keep the unedited ENTITIES records verbatim, including line endings and order."""
    lines = text.splitlines(keepends=True)
    require(len(lines) % 2 == 0 and all(len(x) < 4096 for x in lines), "bad DXF lines")
    tags = [(int(k), v.rstrip("\r\n")) for k, v in zip(lines[::2], lines[1::2])]
    require(tags[:2] == [(0, "SECTION"), (2, "HEADER")] and tags[-1:] == [(0, "EOF")],
            "expected an ASCII DXF envelope")
    header = tags[:tags.index((0, "ENDSEC"))]

    def setting(name, code):
        value, = [header[i+1] for i, tag in enumerate(header) if tag == (9, name)]
        require(value[0] == code, "unexpected header field")
        return value[1].strip()

    require(setting("$INSUNITS", 70) == "4", "both inputs must declare millimetres")
    version = setting("$ACADVER", 1)
    require(version in (VERSION, "AC1018"), "expected DXF 2010 or 2004")
    if version == "AC1018" and not text.isascii():
        require(setting("$DWGCODEPAGE", 3) == "ANSI_1252" and text.replace("\xa0", "").isascii(),
                "unsupported legacy encoding")
    start, = [i+2 for i, tag in enumerate(tags) if tag == (0, "SECTION")
              and tags[i+1] == (2, "ENTITIES")]
    stop = tags.index((0, "ENDSEC"), start)
    bounds = [i for i in range(start, stop) if tags[i][0] == 0] + [stop]
    require(bounds[0] == start and 1 < len(bounds) <= 20003, "unexpected entity count")
    records = {}
    for a, b in zip(bounds, bounds[1:]):
        row = tags[a:b]
        handle, = [v for k, v in row if k == 5]
        require(re.fullmatch("[0-9A-F]{1,16}", handle) and handle not in records, "bad handle")
        records[handle] = (row, "".join(lines[2*a:2*b]))
    return "".join(lines[:2*start]), records, "".join(lines[2*stop:])


def load(raw, original=False):
    require(len(raw) <= LIMIT and b"\0" not in raw and raw.count(b"\n") <= 600000,
            "expected a text DXF up to 8 MiB")
    # On a second GDAL save the only high byte may be a literal CP1252 NBSP.
    # Never reinterpret ambiguous UTF-8 sequences or guess another code page.
    legacy_space = not raw.isascii() and raw.replace(b"\xa0", b"").isascii()
    text = raw.decode("cp1252" if legacy_space else "utf-8")
    require(not re.search(r"[\v\f\x1c-\x1e\x85\u2028\u2029]|\r(?!\n)", text), "bad line break")
    _, records, _ = sections(text)
    doc = ezdxf.read(StringIO(text, newline=None))
    require(raw.isascii() or (doc.dxfversion == "AC1018") == legacy_space, "ambiguous encoding")
    require(doc.units == 4 and len(doc.blocks) == 2, "expected flat drawings in mm")
    audit = doc.audit()
    require(not audit.errors and not audit.fixes, "DXF audit failed")
    model = list(doc.modelspace())
    if original:
        require(doc.dxfversion == VERSION and doc.header.get("$LASTSAVEDBY") == "SPlan8ToDXF"
                and "SPLAN8" in doc.appids, "first file must be the original splan2dxf DXF")
    else:
        require(not len(doc.groups) and list(records) == [e.dxf.handle for e in model]
                and all(e.dxftype() in {"MTEXT", "TEXT", "LWPOLYLINE", "LINE", "CIRCLE",
                                       "ARC", "SOLID", "HATCH"} for e in model),
                "expected a flat model-space copy without groups or inserts")
    return doc, records


def landmarks(doc):
    for e in doc.modelspace():
        if e.dxftype() == "LINE":
            a, b = e.dxf.start, e.dxf.end
        elif e.dxftype() == "LWPOLYLINE" and len(e) == 2 and not e.closed and not e.has_arc:
            a, b = e.get_points("xy")
        else:
            continue
        if math.hypot(a[0]-b[0], a[1]-b[1]) > EPS:
            yield e.dxf.layer, tuple(sorted((round(p[0], 5), round(p[1], 5)) for p in (a, b)))


def anchor(e):
    d = e.dxf
    return d.align_point if e.dxftype() == "TEXT" and (d.halign or d.valign) else d.insert


def index(labels, point=anchor):
    cells = defaultdict(list)

    # A decimal endpoint 51.52 may have originated as 51.519999999999996.
    # The guard band keeps the boundary inclusive for duplicate detection.
    radius = EPS + 1e-10

    def cell(p):
        return math.floor(p.x / radius), math.floor(p.y / radius)

    for e in labels:
        p = point(e)
        require(p is not None and abs(p.x) < 1e7 and abs(p.y) < 1e7, "invalid text anchor")
        cells[cell(p)].append(e)

    def nearby(p):
        x, y = cell(p)
        for i in range(x-1, x+2):
            for j in range(y-1, y+2):
                for other in cells.get((i, j), ()):
                    q = point(other)
                    if math.hypot(p.x-q.x, p.y-q.y) <= radius:
                        yield other
    return nearby


def face(e):
    style = e.doc.styles.get(e.dxf.style)
    d = style.dxf
    if d.flags or d.height or d.width != 1 or d.oblique or d.generation_flags or d.bigfont:
        return None
    family, italic, bold = style.get_extended_font_data()
    return (family, italic, bold) if family else None


def eligible(e, tags):
    # Reject extra fields before a CAD reader can drop them or silently choose
    # the last duplicate. All excluded rows still participate in the index.
    codes = Counter(k for k, v in tags)
    layer = e.doc.layers.get(e.dxf.layer)
    if layer.is_locked() or layer.is_off() or layer.is_frozen():
        return False
    if any(not re.fullmatch(r"[+-]?\d+", v.strip()) for k, v in tags if k in {62, 71, 72, 420}):
        return False
    if any((k == 420 and not 0 <= int(v) <= 0xffffff) or
           (k == 62 and not 0 <= int(v) <= 256) for k, v in tags):
        return False
    if e.dxftype() == "TEXT":
        d = e.dxf
        return (e.has_xdata("SPLAN8") and d.halign == 5 and not d.valign and not d.rotation
                and d.insert.x < d.align_point.x and d.insert.y == d.align_point.y
                and not d.insert.z and not d.align_point.z and 0 < d.height < 1e5
                and all(codes[k] == 1 for k in (1, 7, 8, 10, 20, 30, 40, 72, 11, 21, 31))
                and set(codes) <= {0, 1, 5, 7, 8, 10, 20, 30, 40, 62, 72, 11, 21, 31,
                                   100, 102, 330, 420, 1000, 1001, 1070, 1071})
    return (e.dxf.attachment_point == 7 and not e.dxf.rotation and not e.dxf.insert.z
            and all(codes[k] == 1 for k in (1, 7, 8, 10, 20, 40, 71))
            and all(n == 1 or k == 100 for k, n in codes.items())
            and [v for k, v in tags if k == 100] == ["AcDbEntity", "AcDbMText"]
            and set(codes) <= {0, 1, 5, 7, 8, 10, 20, 30, 40, 50, 62, 71, 100, 330, 420})


def replacement(src, dst, raw):
    a, b = src.dxf, dst.dxf
    if a.layer != b.layer or not (abs(a.height - b.char_height) <= EPS):
        return "layer_or_height", None
    src_file = src.doc.styles.get(a.style).dxf.font
    dst_file = dst.doc.styles.get(b.style).dxf.get("font")
    if not face(src) or face(src) != face(dst) or (dst_file and dst_file != src_file):
        return "style", None
    # Convert only the two unambiguous encodings emitted by the DXF writer.
    value = re.sub(r"\\U\+([0-9a-fA-F]{4})|\\~",
                   lambda m: chr(int(m[1], 16)) if m[1] else "\u00a0", raw)
    if (not value or re.search(r"[\\{}^\x00-\x1f\x7f-\x9f\ud800-\udfff\ufffd]|%%|%<|>%", value)
            or len(value.encode("utf-8")) > 250):
        return "format", None
    if value.replace("\u00a0", " ") != a.text.replace("\u00a0", " "):
        return "edited", None
    attrs = {k: v for k, v in dst.dxfattribs().items() if k in ("layer", "style", "color", "true_color")}
    attrs.update(text=value, height=a.height)
    new = Text.new(handle=b.handle, owner=b.owner, dxfattribs=attrs)
    new.set_placement(a.insert, a.align_point, align=TextEntityAlignment.FIT)
    return "restored", new


def tags(e):
    collector = TagCollector(dxfversion=VERSION, optional=False)
    e.export_dxf(collector)
    return collector.tags


def restore(original, copy):
    """Return reviewed DXF bytes and counters. No input files are written."""
    source, src_rows = load(original, original=True)
    saved, rows = load(copy)
    require(len(set(landmarks(source)) & set(landmarks(saved))) >= 2,
            "not enough common line segments on matching layers")
    first = list(source.modelspace().query("TEXT MTEXT"))
    second = list(saved.modelspace().query("TEXT MTEXT"))
    require(all(e.dxftype() == "TEXT" for e in first), "unexpected source text")
    left, right = index(first), index(second)
    starts = index(first, lambda e: e.dxf.insert)
    occupied = index(second, lambda e: e.dxf.insert)
    changes, counts = {}, Counter()
    for dst in second:
        if dst.dxftype() != "MTEXT":
            continue
        candidates = left(anchor(dst))
        src = next(candidates, None)
        if src is None:
            counts["no_match"] += 1
            continue
        peers = right(anchor(src))
        if (next(candidates, None) or next(peers, None) is not dst or next(peers, None)
                or next(right(src.dxf.insert), None) or next(occupied(src.dxf.insert), None)
                or any(e is not src for e in starts(src.dxf.insert))):
            counts["ambiguous"] += 1
            continue
        row = rows[dst.dxf.handle][0]
        if not eligible(src, src_rows[src.dxf.handle][0]) or not eligible(dst, row):
            counts["layout"] += 1
            continue
        reason, new = replacement(src, dst, dict(row)[1])
        counts[reason] += 1
        if new is not None:
            changes[dst.dxf.handle] = new
            counts["nbsp"] += int("\u00a0" in new.dxf.text)
    counts.update(source_labels=len(first), copy_labels=len(second),
                  remaining_mtext=sum(e.dxftype() == "MTEXT" for e in second) - len(changes))
    if not changes:
        return None, counts

    # Let ezdxf upgrade the document tables for UTF-8. A legacy TEXT with
    # literal Unicode escapes was displayed as backslash codes by FreeCAD.
    bounds = {key: saved.header[key] for key in ("$EXTMIN", "$EXTMAX", "$LIMMIN", "$LIMMAX")}
    fonts = {s.dxf.name: (s.dxf.get("font") or "", s.get_extended_font_data()) for s in saved.styles}
    if saved.dxfversion != VERSION:
        # The GDAL template layout can have unrelated extents. ezdxf writes
        # the layout's values to HEADER and defaults an absent font to "txt".
        for key, value in bounds.items():
            saved.modelspace().dxf.set(key[1:].lower(), value)
        for style in saved.styles:
            if not style.dxf.hasattr("font"):
                style.dxf.font = ""
        saved.dxfversion = VERSION
        stream = StringIO()
        saved.write(stream)
        prefix, _, suffix = sections(stream.getvalue())
    else:
        prefix, _, suffix = sections(copy.decode("utf-8"))
    output = StringIO()
    output.write(prefix)
    writer = TagWriter(output, dxfversion=VERSION)
    for handle, (_, text) in rows.items():
        if handle in changes:
            changes[handle].export_dxf(writer)
        else:
            output.write(text)
    output.write(suffix)
    # Use the input line ending for new records as well as untouched ones.
    text = output.getvalue()
    if copy.count(b"\n") == copy.count(b"\r\n"):
        text = text.replace("\r\n", "\n").replace("\n", "\r\n")
    data = text.encode("utf-8")
    reopened, result = load(data)
    require(all(reopened.header[k] == v for k, v in bounds.items()), "drawing limits changed")
    require(fonts == {s.dxf.name: (s.dxf.get("font") or "", s.get_extended_font_data())
                      for s in reopened.styles}, "style table changed")
    require(list(rows) == list(result), "entity order or handles changed")
    for old, actual in zip(saved.modelspace(), reopened.modelspace(), strict=True):
        handle = old.dxf.handle
        expected = changes.get(handle, old)
        require(tags(expected) == tags(actual), "failed to verify reloaded drawing")
        if handle in changes:
            require(face(old) == face(actual), "font request changed")
        else:
            require(rows[handle][1] == result[handle][1], "unrelated record changed")
    return data, counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("resaved", type=Path)
    parser.add_argument("output", type=Path, nargs="?")
    args = parser.parse_args()
    try:
        data, counts = restore(read_bytes(args.original), read_bytes(args.resaved))
        print(f"Labels: {counts['source_labels']} original, {counts['copy_labels']} in copy.")
        print(f"Ready for review: {counts['restored']}. MTEXT unchanged: {counts['remaining_mtext']}.")
        if counts["copy_labels"] < counts["source_labels"]:
            print("Fewer labels in copy. Missing labels are not reconstructed.")
        for key in ("edited", "ambiguous", "no_match", "style", "layer_or_height", "layout", "format", "nbsp"):
            if counts[key]:
                print(f"{key}: {counts[key]}")
        if args.output is not None:
            require(data is not None, "no eligible labels")
            require(args.output.suffix.lower() == ".dxf", "choose an unused .dxf output name")
            with args.output.open("xb") as target:
                target.write(data)
            print("New DXF 2010. Check font, field edges and remaining MTEXT in CAD.")
    except (ValueError, OSError, ezdxf.DXFError, KeyError, IndexError, OverflowError) as error:
        parser.exit(1, f"Stopped: {error}\n")


if __name__ == "__main__":
    main()
