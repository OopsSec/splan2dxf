"""Experimental import of an original splan2dxf drawing into a NEW FreeCAD file.

Debian 13 with FreeCAD 1.0.0. Use a separate process and a trusted local export:
    /usr/bin/python3 -I splan_freecad.py source.dxf target.FCStd
Only model geometry and basic labels. Compare with the source before reuse.
"""
import argparse
from collections import Counter
import math
import os
from pathlib import Path
import sys
import tempfile


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def label_key(value, x, y):
    return value, round(float(x), 6), round(float(y), 6)


LAYERS = {"SP_TEXT", "SP_VALUE", "SP_ID", "SP_PIN", "SP_MARK", "SP_DOT", "SP_FRAME",
          "SP_WIRE", "SP_SHAPE", "SP_PART", "SP_FILL", "SP_HIDDEN"}


def prepare(source, filtered):
    """Keep native primitives. Construct supported marker faces separately."""
    require(source.is_file(), "expected a regular DXF file")
    with source.open("rb") as stream:
        data = stream.read((8 << 20) + 1)
    require(len(data) <= 8 << 20 and b"\0" not in data, "text DXF up to 8 MiB only")
    lines = data.decode("utf-8").replace("\r\n", "\n").removesuffix("\n").split("\n")
    require(len(lines) <= 800000 and all(len(line) < 4096 and "\r" not in line for line in lines),
            "unsupported DXF line count or length")
    it = iter(lines)
    tags = [(int(k), v) for k, v in zip(it, it, strict=True)]
    require(tags[:2] == [(0, "SECTION"), (2, "HEADER")] and tags[-1:] == [(0, "EOF")],
            "invalid DXF envelope")
    head = tags[:tags.index((0, "ENDSEC"))]
    for name, tag in [("$ACADVER", (1, "AC1024")), ("$INSUNITS", (70, "4")),
                      ("$LASTSAVEDBY", (1, "SPlan8ToDXF"))]:
        require([head[i+1] for i, t in enumerate(head) if t == (9, name)] == [tag],
                "expected splan2dxf DXF 2010 in mm: " + name)
    require(tags.count((2, "ENTITIES")) == 1, "expected one ENTITIES section")
    start = tags.index((2, "ENTITIES")) + 1
    require(tags[start-2] == (0, "SECTION"), "missing ENTITIES section")
    require((2, "SPLAN8") in tags[:start], "missing SPLAN8 application ID")
    stop = tags.index((0, "ENDSEC"), start)
    records = [i for i in range(start, stop) if tags[i][0] == 0] + [stop]
    require(records[0] == start and 1 < len(records) <= 20003, "invalid entity count")
    labels, faces, fills, skipped = {}, [], [], Counter()
    # The intermediate contains no external references, blocks or paper space.
    native = [(0, "SECTION"), (2, "HEADER"), (9, "$ACADVER"), (1, "AC1024"),
              (9, "$INSUNITS"), (70, "4"), (0, "ENDSEC"), (0, "SECTION"), (2, "ENTITIES")]
    table_index = len(native) - 2
    layers = set()
    edges = 0
    for a, b in zip(records, records[1:]):
        raw = tags[a:b]
        v = dict(raw)
        kind, layer = v[0], v[8]
        if kind == "VIEWPORT" and v.get(67) == "1":
            continue
        require(v.get(330) == "17" and 67 not in v and layer in LAYERS
                and [t for k, t in raw if k == 1001] == ["SPLAN8"], "foreign entity or missing SPLAN8")
        pos = raw.index((1001, "SPLAN8"))
        meta = raw[pos:]
        expected_codes = [1001, 1071, 1070, 1000, 1070] + ([1000] if kind == "TEXT" else [])
        require([k for k, _ in meta] == expected_codes, "invalid SPLAN8 metadata")
        role = meta[3][1]
        geo = raw[:pos]
        require(all(abs(float(x)) <= 1e6 for k, x in geo if 10 <= k < 60)
                and all(float(x) == 0 for k, x in geo if 30 <= k <= 33), "invalid 2D coordinates")
        if layer == "SP_HIDDEN":
            skipped["hidden"] += 1
            continue
        if kind == "HATCH" and role == "fill":
            # Only a single, closed, straight-sided loop in the writer's order.
            body = geo[geo.index((100, "AcDbHatch"))+1:]
            prefix = [(10, "0"), (20, "0"), (30, "0"), (210, "0"), (220, "0"), (230, "1"),
                      (2, "SOLID"), (70, "1"), (71, "0"), (91, "1"), (92, "3"), (72, "0"), (73, "1")]
            if body[:len(prefix)] != prefix:
                raise ValueError("unsupported fill boundary")
            n = int(v[93])
            coords = body[len(prefix)+1:-4]
            require(body[len(prefix)] == (93, str(n)) and 3 <= n <= 256 and
                    [k for k, _ in coords] == [10, 20] * n and
                    body[-4:] == [(97, "0"), (75, "0"), (76, "1"), (98, "0")], "invalid fill")
            points = [(float(x[1]), float(y[1])) for x, y in zip(coords[::2], coords[1::2])]
            rgb = int(v.get(420, 0xff0000 if v.get(62) == "1" else 0))
            require(0 <= rgb <= 0xffffff, "invalid fill colour")
            fills.append((points, tuple(((rgb >> bit) & 255) / 255 for bit in (16, 8, 0))))
            continue
        if kind == "HATCH" and role == "junction" and layer == "SP_DOT":
            body = geo[geo.index((100, "AcDbHatch"))+1:]
            x, y, radius = v[10], v[20], v[40]
            arc = [(72, "2"), (10, x), (20, y), (40, radius)]
            expected = [(10, "0"), (20, "0"), (30, "0"), (210, "0"), (220, "0"), (230, "1"),
                        (2, "SOLID"), (70, "1"), (71, "0"), (91, "1"), (92, "1"), (93, "2")]
            for angle in (0, 180):
                expected += arc + [(50, str(angle)), (51, str(angle+180)), (73, "1")]
            require(body == expected + [(97, "0"), (75, "0"), (76, "1"), (98, "0")]
                    and float(radius) > 0, "unsupported junction")
            faces.append((float(x), float(y), float(radius)))
            continue
        if kind == "SOLID" and role in {"arrow", "reverse_arrow"} and layer == "SP_MARK":
            points = [(float(v[k]), float(v[k+10])) for k in range(10, 14)]
            require(points[2] == points[3] and len(set(points)) == 3, "expected triangular arrowhead")
            faces.append(points[:3])
            continue
        if kind == "TEXT" and role == "text":
            require(71 not in v and v[72] == "5", "mirrored or non-FIT text")
            require(sum(k == 1 for k, _ in geo) == 1, "expected one TEXT value")
            # FreeCAD 1.0 imports group 1 verbatim. Undo escapeLabel exactly once
            # in the temporary DXF, preserving any literal spaces and percent runs.
            text = v[1].replace("^ ", "^").replace("%%%%%%", "%%")
            geo = [(k, text if k == 1 else s) for k, s in geo]
            key = label_key(text, v[10], v[20])
            require(key not in labels, "ambiguous text anchor")
            angle = float(v.get(50, 0))
            dx, dy = float(v[11])-float(v[10]), float(v[21])-float(v[20])
            require(math.hypot(dx, dy) > 1e-7 and float(v[40]) > 0
                    and abs(math.remainder(math.degrees(math.atan2(dy, dx))-angle, 360)) < 1e-4,
                    "inconsistent FIT text direction")
            labels[key] = angle
        elif kind == "LINE" and role in {"path", "bar"}:
            require(all(k in v for k in (10, 20, 11, 21)), "invalid line")
            edges += 1
        elif kind == "CIRCLE" and role == "outline":
            require(10 in v and 20 in v and float(v[40]) > 0, "invalid circle")
            edges += 1
        elif kind == "LWPOLYLINE" and role in {"path", "outline", "arrow", "reverse_arrow"}:
            count = int(v[90])
            require(int(v[70]) in (0, 1, 128, 129) and 42 not in v
                    and 2 <= count == sum(k == 10 for k, _ in geo) == sum(k == 20 for k, _ in geo),
                    "invalid polyline")
            edges += count - 1 + (int(v[70]) & 1)
        else:
            raise ValueError(f"unsupported entity {kind} ({role})")
        layers.add(layer)
        native.extend(t for t in geo if t[0] not in {102, 330})
    require(edges, "no supported lines or circles")
    table = [(0, "SECTION"), (2, "TABLES"), (0, "TABLE"), (2, "LAYER"), (70, len(layers))]
    for layer in sorted(layers):
        table.extend([(0, "LAYER"), (2, layer), (70, 0), (62, 7), (6, "CONTINUOUS")])
    native[table_index:table_index] = table + [(0, "ENDTAB"), (0, "ENDSEC")]
    native.extend([(0, "ENDSEC"), (0, "EOF")])
    filtered.write_text("".join(f"{k:3d}\r\n{s}\r\n" for k, s in native), encoding="utf-8")
    for feature, count in skipped.items():
        print(f"WARNING: skipped {count} {feature}", file=sys.stderr)
    return labels, faces, fills, edges


def setup(home):
    require(sys.platform == "linux" and Path("/etc/debian_version").read_text().startswith("13."),
            "tested on Debian 13 only")
    os.environ.update(HOME=home, FREECAD_USER_HOME=home, QT_QPA_PLATFORM="offscreen",
                      XDG_CONFIG_HOME=home+"/config", XDG_CACHE_HOME=home+"/cache",
                      XDG_DATA_HOME=home+"/data")
    sys.path.insert(0, "/usr/lib/freecad-python3/lib")
    import FreeCAD as App
    require(".".join(App.Version()[:3]) == "1.0.0", "expected FreeCAD 1.0.0")
    import FreeCADGui as Gui
    root = Path(App.getResourceDir())
    sys.path.extend(str(root / p) for p in ("Ext", "Mod/Draft", "Mod/BIM", "Mod/Part"))
    Gui.showMainWindow()
    import Draft  # noqa: F401
    App.ParamGet("User parameter:BaseApp/Preferences/Document").SetBool("SaveThumbnail", False)
    params = App.ParamGet("User parameter:BaseApp/Preferences/Mod/Draft")
    params.SetBool("dxftext", True)
    params.SetBool("dxfUseLegacyImporter", False)
    params.SetFloat("DefaultAnnoScaleMultiplier", 1.)
    return App


def correct_text(app, doc, labels):
    pending = labels.copy()
    changed = 0
    for obj in doc.Objects:
        if "Text" not in obj.PropertiesList:
            continue
        p = obj.Placement
        key = label_key(obj.Text[0], p.Base.x, p.Base.y)
        require(len(obj.Text) == 1 and key in pending, "ambiguous or changed text")
        angle = pending.pop(key)
        expected = app.Rotation(app.Vector(0, 0, 1), angle)
        if not p.Rotation.isSame(expected, 1e-7):
            # Only repair degrees misread as radians, never guess another rotation.
            bug = app.Rotation(app.Vector(0, 0, 1), math.degrees(angle))
            require(p.Rotation.isSame(bug, 1e-7), "unexpected text orientation")
            p.Rotation = expected
            obj.Placement = p
            changed += 1
    require(not pending, "lost text during import")
    return changed


def build(app, path, dest, labels, faces, fills, edges):
    import ImportGui
    import Part

    doc = app.newDocument("Splan")
    try:
        ImportGui.readDXF(str(path))
        doc.recompute()
        count = sum(len(o.Shape.Edges) for o in doc.Objects if "Shape" in o.PropertiesList)
        require(count == edges, f"expected {edges} model edges, got {count}")
        fixed = correct_text(app, doc, labels)
        shapes = []
        for marker in faces:
            if isinstance(marker, tuple):
                x, y, radius = marker
                wire = Part.Wire([Part.makeCircle(radius, app.Vector(x, y, 0))])
            else:
                wire = Part.makePolygon([app.Vector(x, y, 0) for x, y in marker + marker[:1]])
            face = Part.Face(wire)
            require(face.isValid() and face.Area > 0, "invalid marker")
            shapes.append(face)
        if shapes:
            obj = doc.addObject("Part::Feature", "SPlanMarkers")
            obj.Shape = Part.makeCompound(shapes)
            obj.ViewObject.DisplayMode = "Shaded"
            obj.ViewObject.ShapeColor = (0.05, 0.05, 0.05)
        if fills:
            polygons = []
            for points, colour in fills:
                wire = Part.makePolygon([app.Vector(x, y, 0) for x, y in points + points[:1]])
                face = Part.Face(wire)
                require(face.isValid() and face.Area > 0, "invalid fill geometry")
                polygons.append(face)
            obj = doc.addObject("Part::Feature", "SPlanFills")
            obj.Shape = Part.makeCompound(polygons)
            obj.ViewObject.DisplayMode = "Shaded"
            obj.ViewObject.DiffuseColor = [colour for _, colour in fills]
        doc.recompute()
        require(correct_text(app, doc, labels) == 0, "text rotation did not persist")
        doc.saveAs(str(dest))
        print(f"{len(labels)} labels, {fixed} rotations corrected, {len(shapes)} marker faces, {len(fills)} polygons")
    finally:
        app.closeDocument(doc.Name)


def convert(source, target):
    require(source.suffix.lower() == ".dxf" and target.suffix.lower() == ".fcstd",
            "expected source.dxf target.FCStd")
    require(not os.path.lexists(target), "target already exists")
    with tempfile.TemporaryDirectory(dir=target.absolute().parent) as home:
        path, result = Path(home)/"model.dxf", Path(home)/"converted.FCStd"
        items = prepare(source, path)
        app = setup(home)
        build(app, path, result, *items)
        # Publish only a completed file. A concurrently created destination wins.
        os.link(result, target)
    print("Experimental. Check text spacing, strokes, colours, fills and connections against the "
          "original. Groups, paper layout and electrical connectivity are not transferred.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    try:
        convert(args.source, args.target)
    except (ValueError, KeyError, IndexError, RuntimeError, ImportError, OSError) as exc:
        parser.exit(1, f"Cannot import: {exc}\n")
