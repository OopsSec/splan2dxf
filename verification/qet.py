"""Compare the A4 indicator DXF with QElectroTech's reading of its sPlan source."""
import argparse
from collections import Counter, defaultdict
import math
from pathlib import Path
import sys

import ezdxf
from ezdxf.math import Vec2


EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "indicator.spl8"
WIDTH, HEIGHT = 210, 297
# Float32 source coordinates introduce a few millionths of a mm on the circles.
TOLERANCE_MM = 1e-5


def check(ok, message):
    if not ok:
        raise AssertionError(message)


def source_key(entity):
    offset, kind, role, index = [tag.value for tag in entity.get_xdata("SPLAN8")[:4]]
    return offset, kind, role, index


def geometry(doc, objects):
    errors = defaultdict(list)
    seen, arrows = Counter(), Counter()
    for entity in doc.modelspace():
        offset, kind, role, index = source_key(entity)
        record = objects[offset]
        tag = f"0x{offset:X} {role} ({entity.dxftype()})"
        check(record["type"] == kind, f"{tag}: source type mismatch")
        pts = [Vec2(x / 10, HEIGHT - y / 10) for x, y in record["pts"]]
        check(all(0 <= p.x <= WIDTH and 0 <= p.y <= HEIGHT for p in pts),
              f"{tag}: source point outside A4")
        d = entity.dxf
        if role == "arrow":
            check(index == 1 and entity.dxftype() == "SOLID", f"{tag}: wrong arrow")
            arrows[offset] += 1
            errors["arrow tips"].append(pts[-1].distance(d.vtx0))
            continue
        seen[offset] += 1
        if role in ("path", "outline"):
            check(d.lineweight == 10 * record["width"], f"{tag}: lineweight mismatch")
        if role == "path":
            if len(pts) == 2:
                check(entity.dxftype() == "LINE", tag)
                actual = [d.start, d.end]
            else:
                check(entity.dxftype() == "LWPOLYLINE" and len(entity) == len(pts), tag)
                actual = entity.get_points("xy")
            errors["line vertices"].extend(p.distance(q) for p, q in zip(pts, actual))
        elif role == "outline":
            check(entity.dxftype() == "CIRCLE", tag)
            errors["circle radii"].extend(abs(p.distance(d.center) - d.radius) for p in pts)
        elif role == "text":
            check(entity.dxftype() == "TEXT" and d.text == record["text"], f"{tag}: changed text")
            check(abs(math.remainder(d.rotation + record["rotation"], 360)) < 1e-6,
                  f"{tag}: rotation mismatch")
            # The FIT baseline is 70% of the way down the source text cell.
            expected = (pts[0] + pts[1]) / 2 + (pts[3] - pts[0]) * .7
            actual = (Vec2(d.insert) + Vec2(d.align_point)) / 2
            errors["text baselines"].append(expected.distance(actual))
        elif role == "junction":
            check(entity.dxftype() == "HATCH" and len(entity.paths) == 1, tag)
            edges = entity.paths[0].edges
            check(len(edges) == 2, f"{tag}: expected two semicircles")
            for edge in edges:
                errors["junctions"].append(pts[0].distance(edge.center) + abs(edge.radius - .75))
        else:
            raise AssertionError(f"Unexpected role: {tag}")

    expected = Counter(i for i, r in objects.items() if r["kind"] != "group")
    check(seen == expected, f"Missing objects {expected - seen}, extra objects {seen - expected}")
    check(arrows == Counter(i for i, r in objects.items() if r.get("arrow_end") == 2),
          "Missing or duplicate arrowheads")
    for name, values in errors.items():
        check(all(v <= TOLERANCE_MM for v in values), f"{name} exceed {TOLERANCE_MM} mm")
        print(f"{name}: {len(values)}, maximum deviation {max(values):.8g} mm")
    return len(seen)


def check_groups(doc, objects, walk):
    # A line and its arrowhead are separate DXF members with one source offset.
    expected = []
    for group in objects.values():
        if group["kind"] == "group":
            members = [r["offset"] for r in walk(group) if r["kind"] != "group"]
            expected.append(sorted(members + [i for i in members if objects[i].get("arrow_end") == 2]))
    actual = [sorted(source_key(e)[0] for e in group) for _, group in doc.groups]
    check(sorted(actual) == sorted(expected), "DXF group membership differs from the source")


def check_nets(analysis):
    # Only QET infers nets, and only on the source side. Ignore nets without terminals.
    actual = sorted(sorted(t.part.tag for t in net.terminals)
                    for net in analysis.nets if net.terminals)
    expected = [["SA1", "SA2", "SA3", "XT1"], ["HL1", "HL2", "HL3", "XT2"]]
    for i in range(1, 4):
        expected.extend([[f"R{i}", f"SA{i}"], [f"HL{i}", f"R{i}"]])
    check(actual == sorted(expected), f"Unexpected QET source nets: {actual}")
    return len(actual)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("modules", type=Path, help="QElectroTech tools/splan_import directory")
    parser.add_argument("--source", type=Path, default=EXAMPLE,
                        help="A4 indicator .spl8 with its matching .dxf beside it")
    args = parser.parse_args()
    for module in ("splan8.py", "splan_analysis.py"):
        if not (args.modules / module).is_file():
            parser.error(f"Missing {args.modules / module}")
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(args.modules.resolve()))
    import splan8
    import splan_analysis

    sheet, = splan8.read(str(args.source)).sheets
    objects = {r["offset"]: r for top in sheet.objects for r in splan8.walk(top)}
    doc = ezdxf.readfile(args.source.with_suffix(".dxf"))
    audit = doc.audit()
    check(not audit.errors and not audit.fixes, f"DXF audit: {audit.errors}, {audit.fixes}")
    check(doc.units == 4 and tuple(doc.header["$LIMMAX"]) == (WIDTH, HEIGHT), "Expected A4 in mm")
    count = geometry(doc, objects)
    check_groups(doc, objects, splan8.walk)
    nets = check_nets(splan_analysis.analyse(sheet, 1))
    print(f"PASS: {count} source objects, {len(doc.groups)} groups, {nets} source nets with terminals")


if __name__ == "__main__":
    main()
