"""Return numeric text edits from a trusted, paired FreeCAD drawing (beta).

On Debian 13 with FreeCAD 1.0.0, use a new folder and a new output file:
  /usr/bin/python3 -I verification/freecad_text.py start examples/indicator.dxf job
  # Open job/edit.FCStd, change one number (same digit count), save and close.
  # Keep the decimal mark and unit exactly as written, e.g. 4,7 кОм -> 6,8 кОм.
  /usr/bin/python3 -I verification/freecad_text.py check job
  /usr/bin/python3 -I verification/freecad_text.py apply job result.dxf --expect R1 330 470

For multiple edits, repeat --expect for every changed component on both commands.
Keep source.dxf, reference.FCStd and checksums unchanged. Checksums detect
accidental mismatches only. This is a DXF copy, never a change to sPlan or a BOM.
"""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from io import BytesIO
import os
from pathlib import Path
import re
import sys
import tempfile
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parent))
import splan_freecad as bridge
from splan_freecad import require


def read(path, limit):
    require(path.is_file(), f"expected a regular file: {path}")
    with path.open("rb") as f:
        data = f.read(limit + 1)
    require(len(data) <= limit, f"file too large: {path}")
    return data


def checksums(source, reference):
    return (sha256(source).hexdigest() + "\n" + sha256(reference).hexdigest() + "\n").encode()


def snapshot(data):
    """Compare persisted state, without executing anything in the edited file."""
    with ZipFile(BytesIO(data)) as z:
        names = set(z.namelist())
        require(len(names) == len(z.infolist()) <= 1024
                and sum(i.file_size for i in z.infolist()) <= 64 << 20, "invalid or large FCStd")
        parts = {name: z.read(name) for name in names}
    parts.pop("thumbnails/Thumbnail.png", None)
    labels = {}
    xml = []
    for entry in ("Document.xml", "GuiDocument.xml"):
        raw = parts.pop(entry)
        require(b"<!DOCTYPE" not in raw and b"\0" not in raw, "unexpected XML")
        root = ET.fromstring(raw.decode("utf-8"))
        if entry == "Document.xml":
            for name in ("LastModifiedDate", "Label"):
                root.find(f"Properties/Property[@name='{name}']/String").set("value", "")
            # A save can update the last editor and touch the creator status.
            # Keep the original creator and all object properties in the comparison.
            author, last = (root.find(f"Properties/Property[@name='{n}']")
                            for n in ("CreatedBy", "LastModifiedBy"))
            for field in (author, last):
                if field.get("status") == "1":
                    del field.attrib["status"]
            last.find("String").set("value", "")
            # Merely reading Draft.Placement can mark the object touched.
            for header in root.findall("Objects/Object"):
                header.attrib.pop("Touched", None)
            for obj in root.findall("ObjectData/Object"):
                values = obj.findall("Properties/Property[@name='Text']/StringList/String")
                if not values:
                    continue
                require(len(values) == 1, "multiline text is unsupported")
                placement = obj.find("Properties/Property[@name='Placement']")
                if placement.get("status") == "2097153":
                    placement.set("status", "2097152")
                p = placement.find("PropertyPlacement")
                key = bridge.label_key(values[0].attrib["value"], p.attrib["Px"], p.attrib["Py"])
                name = obj.attrib["name"]
                require(name not in labels, "duplicate text object")
                labels[name] = key
                values[0].set("value", "")
        else:
            # Zoom and selection can change the camera and expand the layer tree.
            for item in root.findall("Camera") + root.findall("Expand"):
                root.remove(item)
            # FreeCAD may permute view providers and renumber their side files.
            views = root.find("ViewProviderData")
            views[:] = sorted(views, key=lambda obj: obj.attrib["name"])
            for view in views:
                view.tail = None
                view.attrib.pop("expanded", None)
                # Selection and Fit All can assign display ranks to existing nodes.
                view.attrib.pop("treeRank", None)
        for node in root.iter():
            if "file" in node.attrib:
                node.set("file", sha256(parts.pop(node.attrib["file"])).hexdigest())
        xml.append(ET.tostring(root))
    require(not parts, "unexpected FCStd attachment")
    return xml, labels


def stable_reference(app, first, ref):
    """Require a reproducible unedited save before handing out a working copy."""
    previous = snapshot(read(first, 16 << 20))
    # An oblique edge can change its serialized BREP direction on the second
    # reload. Bound the work and fail closed rather than rounding user edits.
    for _ in range(5):
        doc = app.openDocument(str(first))
        try:
            doc.recompute()
            if first == ref:
                doc.save()
            else:
                doc.saveAs(str(ref))
        finally:
            app.closeDocument(doc.Name)
        data = read(ref, 16 << 20)
        current = snapshot(data)
        if current == previous:
            return data, current[1]
        first, previous = ref, current
    raise ValueError("FreeCAD model did not stabilize after five unedited saves")


def start(source, folder):
    require(source.suffix.lower() == ".dxf", "expected a splan2dxf source.dxf")
    require(not os.path.lexists(folder), "job folder already exists")
    data = read(source, 8 << 20)
    with tempfile.TemporaryDirectory(dir=folder.absolute().parent) as temp:
        home = Path(temp)
        original, model = home/"source.dxf", home/"model.dxf"
        first, ref = home/"first.FCStd", home/"reference.FCStd"
        original.write_bytes(data)
        items = bridge.prepare(original, model)
        app = bridge.setup(temp)
        bridge.build(app, model, first, *items)
        reference, labels = stable_reference(app, first, ref)
        require(labels and sorted(labels.values()) == sorted(items[0]), "reference text mismatch")
        (home/"edit.FCStd").write_bytes(reference)
        (home/"checksums").write_bytes(checksums(data, reference))
        folder.mkdir()
        for item in (original, ref, home/"edit.FCStd", home/"checksums"):
            os.link(item, folder/item.name)
    print(f"Edit {folder/'edit.FCStd'} only. Save the FCStd, not a FreeCAD DXF export.")


def text_record(record):
    """A TEXT has one model-space owner. A group may also reference it."""
    codes = [k for k, _ in record]
    require(all(codes.count(k) == 1 for k in (1, 5, 8, 10, 20, 11, 21, 40, 72, 1001)),
            "missing or duplicate TEXT field")
    links = [(k, v) for k, v in record if k in (102, 330)]
    require(links[-1:] == [(330, b"17")], "missing model-space owner")
    reactors = links[:-1]
    if reactors:
        require(len(reactors) >= 3 and reactors[0] == (102, b"{ACAD_REACTORS")
                and reactors[-1] == (102, b"}")
                and all(k == 330 and re.fullmatch(b"[A-Fa-f0-9]+", v)
                        for k, v in reactors[1:-1]), "ambiguous TEXT owner")
    # A long sPlan label can span multiple TEXTs with the same source identity.
    meta = codes.index(1001)
    return dict(record), tuple(record[meta:meta+5])


def group_membership(tags):
    """Index forward GROUP links independently of the TEXT reactors."""
    # This exporter writes canonical hex handles. Reject aliases such as
    # 0175 and reused handles, including collisions with non-text geometry.
    handles = [v for k, v in tags if k == 5]
    require(len(set(handles)) == len(handles)
            and all(re.fullmatch(b"[1-9A-F][0-9A-F]{0,15}", h) for h in handles),
            "duplicate or invalid DXF handle")
    first = tags.index((2, b"ENTITIES")) + 1
    stop = tags.index((0, b"ENDSEC"), first)
    entities = {v for k, v in tags[first:stop] if k == 5}
    start, = [i+1 for i, item in enumerate(tags)
              if item == (2, b"OBJECTS") and tags[i-1] == (0, b"SECTION")]
    end = tags.index((0, b"ENDSEC"), start)
    bounds = [i for i in range(start, end) if tags[i][0] == 0] + [end]
    groups = {}
    for i, j in zip(bounds, bounds[1:]):
        if tags[i] != (0, b"GROUP"):
            continue
        handle, = [v for k, v in tags[i:j] if k == 5]
        members = [v for k, v in tags[i:j] if k == 340]
        require(len(set(members)) == len(members) and entities.issuperset(members),
                "ambiguous GROUP or unknown member")
        groups[handle] = set(members)
    owners = defaultdict(list)
    for group, members in groups.items():
        for handle in members:
            owners[handle].append(group)
    return owners


def require_exact(actual, wanted, reason):
    """Make invisible spaces and similar-looking unit symbols distinguishable."""
    if actual == wanted:
        return
    for a, b in zip(actual, wanted):
        if a != b:
            raise ValueError(f"{reason} (found U+{ord(a):04X}, expected U+{ord(b):04X})")
    raise ValueError(f"{reason} (different length)")


def verify_groups(tags, records, identities, targets, expectations):
    """Match by group, even when several components have identical values."""
    owners = group_membership(tags)
    refs, links, counts = defaultdict(list), {}, Counter()
    for obj, identity, reactors in records:
        handle = obj[5]
        links[handle] = reactors
        if obj[8] in (b"SP_TEXT", b"SP_ID"):
            refs[obj[1]].append((handle, identity))
        for group in owners[handle]:
            counts[group, obj[1]] += 1

    pending = {}
    for ref, old, new in expectations:
        require(ref and ref == ref.strip(), "invalid reference")
        matches = refs[ref.encode()]
        require(len(matches) == 1, "missing or ambiguous reference")
        handle, identity = matches[0]
        require(identities[identity] == 1, "ambiguous source reference or split TEXT")
        require(len(owners[handle]) == 1, "reference has no unique GROUP")
        group, = owners[handle]
        require(group not in pending, "duplicate reference or GROUP")
        pending[group] = (handle, ref, old, new)

    verified = []
    for obj, value in targets:
        handle = obj[5]
        require(len(owners[handle]) == 1 and owners[handle][0] in pending,
                "edited value and expected reference are not in one unique GROUP")
        group, = owners[handle]
        other, ref, old, new = pending.pop(group)
        require(other != handle, "reference cannot be the edited value")
        require(counts[group, obj[1]] == 1, "multiple matching values in GROUP")
        require(links[handle] == links[other] == [group], "inconsistent GROUP links")
        require_exact(obj[1].decode(), old, f"{ref}: unexpected old value")
        require_exact(value.decode(), new, f"{ref}: unexpected new value")
        verified.append(ref)
    require(not pending, "expected change missing")
    return verified


def number_layout(text):
    """Keep the literal spelling. A float would lose punctuation and trailing zeros."""
    match = re.fullmatch(r"([0-9]+)(?:([.,])([0-9]+))?([ \u00a0\u202f].{1,8})?", text)
    require(match, "expected same-length numbers, e.g. 330 or 4,7 кОм")
    whole, mark, fraction, suffix = match.groups("")
    require(len(whole) + len(fraction) <= 16, "expected at most 16 digits in total")
    if suffix:
        # Keep mm² and mm³, but do not treat a fraction such as ¼ as a unit.
        letters = suffix[1:-1] if suffix[-1] in "²³" else suffix[1:]
        require(letters.isalpha(), "expected a unit after the space")
    return (len(whole), mark, len(fraction)), suffix


def patch_many(data, changes, expectations):
    """Resolve the complete edit list against one immutable source, then patch its rows."""
    require(changes, "expected a change, found none")
    require(len(changes) == 1 or expectations, "more than one label changed, repeat --expect for each")
    if expectations:
        require(len(expectations) == len(changes), "change count differs from --expect list")
    for old, new in changes:
        previous, suffix = number_layout(old[0])
        updated, edited_suffix = number_layout(new[0])
        require(previous == updated,
                "expected same-length numbers with the same decimal mark in the same position")
        require_exact(edited_suffix, suffix, "keep the original space and unit")
        require(old[1:] == new[1:] and old[0] != new[0], "expected a text-only change")
    lines = data.split(b"\n")
    rows = iter(s.removesuffix(b"\r") for s in (lines[:-1] if not lines[-1] else lines))
    tags = [(int(code), value) for code, value in zip(rows, rows, strict=True)]
    start = tags.index((2, b"ENTITIES")) + 1
    stop = tags.index((0, b"ENDSEC"), start)
    positions = [i for i in range(start, stop) if tags[i][0] == 0] + [stop]
    anchors, identities, records = defaultdict(list), Counter(), []
    for i, j in zip(positions, positions[1:]):
        if tags[i] != (0, b"TEXT"):
            continue
        obj, identity = text_record(tags[i:j])
        identities[identity] += 1
        if expectations:
            records.append((obj, identity, [v for k, v in tags[i:j] if k == 330][:-1]))
        anchor = bridge.label_key("", obj[10], obj[20])[1:]
        anchors[anchor].append((i, j, obj, identity))

    replacements, targets = [], []
    for old, new in changes:
        matches = anchors.pop(old[1:], [])
        require(len(matches) == 1, "missing or ambiguous TEXT position")
        i, j, obj, identity = matches[0]
        require(identities[identity] == 1, "ambiguous source label or split TEXT")
        require(obj[8] in (b"SP_TEXT", b"SP_VALUE") and obj[1] == old[0].encode(),
                "unsupported source TEXT")
        row = tags.index((1, obj[1]), i, j) * 2 + 1
        value = new[0].encode()
        targets.append((obj, value))
        replacements.append((row, value + lines[row][len(obj[1]):]))

    refs = verify_groups(tags, records, identities, targets, expectations) if expectations else [None]
    for row, value in replacements:
        lines[row] = value
    return b"\n".join(lines), refs


def patch(data, old, new, expected=None):
    """Return just the bytes for a single correction."""
    return patch_many(data, [(old, new)], [] if expected is None else [expected])[0]


def apply(folder, target, expected=None, *others):
    if target is not None:
        require(target.suffix.lower() == ".dxf" and not os.path.lexists(target), "need a NEW .dxf file")
    data = read(folder/"source.dxf", 8 << 20)
    reference = read(folder/"reference.FCStd", 16 << 20)
    require(read(folder/"checksums", 256) == checksums(data, reference),
            "source DXF or reference FCStd changed")
    before, labels = snapshot(reference)
    after, edited = snapshot(read(folder/"edit.FCStd", 16 << 20))
    require(before == after and labels.keys() == edited.keys(),
            "foreign document or unsupported geometry, placement, style or object changes")
    changes = [(old, edited[name]) for name, old in labels.items() if old != edited[name]]
    require(expected is not None or not others, "missing first expectation")
    expectations = [] if expected is None else [expected, *others]
    if changes or expectations:
        data, refs = patch_many(data, changes, expectations)
    parent = target.absolute().parent if target is not None else None
    with tempfile.TemporaryDirectory(dir=parent) as temp:
        result = Path(temp)/"result.dxf"
        result.write_bytes(data)
        actual, *_ = bridge.prepare(result, Path(temp)/"check.dxf")
        require(sorted(actual) == sorted(edited.values()), "output label check failed")
        if target is not None:
            os.link(result, target)
    if target is None:
        print("Preview only. No output DXF written.")
    if changes:
        for (old, new), ref in zip(changes, refs, strict=True):
            label = f"{ref} " if ref else ""
            print(f"{label}TEXT at ({old[1]}, {old[2]}) mm: {old[0]} -> {new[0]}")
        print("Check FIT spacing and update the parts list and sPlan source separately.")
    else:
        print("No text changes." if target is None else "No text changes. Wrote a byte-for-byte DXF copy.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("action", choices=("start", "check", "apply"))
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path, nargs="?")
    parser.add_argument("--expect", action="append", nargs=3, metavar=("REFERENCE", "OLD", "NEW"),
                        help="verify one group and exact values per edit, repeat for all changes")
    args = parser.parse_args()
    try:
        if (args.action == "check") != (args.destination is None):
            parser.error("start and apply require a destination, check takes only a job folder")
        if args.action == "start":
            if args.expect is not None:
                parser.error("--expect is for check or apply")
            start(args.source, args.destination)
        else:
            apply(args.source, args.destination, *(args.expect or []))
    except (ValueError, KeyError, IndexError, AttributeError, RuntimeError,
            ImportError, OSError, BadZipFile, ET.ParseError, zlib.error) as exc:
        parser.exit(1, f"Cannot {args.action}: {exc}\n")
