"""Run /usr/bin/python3 -I verification/test_splan_freecad.py examples on Debian 13."""
import argparse
from collections import Counter
import math
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import splan_freecad as bridge
from check_freecad import check


def cli(source, target, success=True):
    p = subprocess.run([sys.executable, "-I", bridge.__file__, source, target], capture_output=True,
                       text=True, timeout=90)
    if (p.returncode == 0) != success or (not success and "Cannot import:" not in p.stderr):
        raise RuntimeError(p.stdout + p.stderr)
    return p.stdout + p.stderr


def negatives(home, source):
    bad, out = home/"bad.dxf", home/"bad.FCStd"
    data = source.read_bytes()
    for old, new in [(b"AC1024", b"AC1021"), (b"SPLAN8", b"OTHER"),
                     (b"SPlan8ToDXF", b"OTHER"), (b"\nLINE", b"\nINSERT"),
                     (b"\narrow", b"\nunknown"), (b"\njunction", b"\nother")]:
        bad.write_bytes(data.replace(old, new, 1))
        assert data != bad.read_bytes()
        cli(bad, out, False)
        assert not out.exists()
    tags = data.decode().splitlines()
    tags[tags.index("1001", tags.index("ENTITIES"))+1] = "OTHER"
    bad.write_text("\n".join(tags))
    cli(bad, out, False)
    tags[tags.index("1001", tags.index("ENTITIES"))+1] = "SPLAN8"
    # Duplicate the entire first model label. A name alone cannot identify text.
    start = tags.index("TEXT", tags.index("ENTITIES")) - 1
    end = tags.index("  0", start + 2)
    bad.write_text("\n".join(tags[:start] + tags[start:end] + tags[start:]))
    assert "ambiguous text anchor" in cli(bad, out, False)
    value = tags.index("  1", start, end)
    bad.write_text("\n".join(tags[:value] + ["  1", "other"] + tags[value:]))
    assert "expected one TEXT value" in cli(bad, out, False)
    tags[tags.index("$INSUNITS")+2] = "1"
    bad.write_text("\n".join(tags))
    cli(bad, out, False)
    assert not out.exists()
    out.write_bytes(b"keep")
    cli(source, out, False)
    assert out.read_bytes() == b"keep"
    cli(source, source, False)
    assert source.read_bytes() == data


def literal_text(app, home, source):
    # Replace only group 1 values, keeping the fixture's 0°, 90° and 180° anchors.
    # Each pair is the writer's DXF spelling and the original sPlan string.
    cases = {
        "УЧ.001.Э3": ("x^ 2", "x^2"),
        "Подп. и дата": ("100%%%%%%", "100%%"),
        "Изм.": ("%%%%%%D %%%%%%P", "%%D %%P"),
        "Пров.": ("U^  2", "U^ 2"),
        "Лист": ("^ ^ ", "^^"),
        "Разраб.": ("%" * 18, "%%%%%%"),
        "Т. контр.": ("987", "987"),
        "Утв.": ("10%", "10%"),
        "Вер.": ("Плата В", "Плата В"),
    }
    data = source.read_text(encoding="utf-8")
    for old, (encoded, _) in cases.items():
        tag = f"\n  1\n{old}\n"
        assert tag in data
        data = data.replace(tag, f"\n  1\n{encoded}\n")
    path, out = home/"literal.dxf", home/"literal.FCStd"
    path.write_text(data, encoding="utf-8")
    labels, _, _, _ = bridge.prepare(source, home/"original.dxf")
    expected = {(cases[s][1] if s in cases else s, x, y): angle
                for (s, x, y), angle in labels.items()}
    cli(path, out)
    assert path.read_text(encoding="utf-8") == data
    doc = app.openDocument(str(out))
    try:
        doc.recompute()
        actual = Counter(o.Text[0] for o in doc.Objects if "Text" in o.PropertiesList)
        assert actual == Counter(s for s, x, y in expected)
        assert bridge.correct_text(app, doc, expected) == 0
    finally:
        app.closeDocument(doc.Name)


def verify(app, home, source, radius, centers, count, dots, arrows):
    out = home/(source.stem+".FCStd")
    before = source.read_bytes()
    log = cli(source, out)
    print(log)
    assert out.is_file() and source.read_bytes() == before
    doc = app.openDocument(str(out))
    try:
        doc.recompute()
        check(doc, source, radius, centers, count)
        marker = doc.getObject("SPlanMarkers")
        assert marker.Shape.isValid()
        assert Counter(len(f.Edges) for f in marker.Shape.Faces) == Counter({1:dots, 3:arrows})
        if dots:
            found = {(round(f.CenterOfMass.x, 5), round(f.CenterOfMass.y, 5))
                     for f in marker.Shape.Faces if math.isclose(f.Area, math.pi * .75**2)}
            assert found == {(55,255), (55,216), (180,216), (180,177)}
        else:
            fills = doc.getObject("SPlanFills")
            assert fills.Shape.isValid()
            assert [round(f.Area, 4) for f in fills.Shape.Faces] == [160., 84.]
            rgb = [tuple(round(ch * 255) for ch in c[:3]) for c in fills.ViewObject.DiffuseColor]
            assert rgb == [(229, 241, 255), (213, 56, 56)], rgb
        texts = [o for o in doc.Objects if "Text" in o.PropertiesList]
        angles = Counter(round(o.Placement.Rotation.toEuler()[0]) % 360 for o in texts)
        assert angles == (Counter({0:60, 90:5, 180:1}) if dots else Counter({0:8}))
        if dots:
            assert all(math.isclose(f.Area, 1.4994) for f in marker.Shape.Faces if len(f.Edges) == 3)
        # Regression: a corrected document must not rotate the same labels again.
        labels, _, _, _ = bridge.prepare(source, home/"verify.dxf")
        assert bridge.correct_text(app, doc, labels) == 0
        sample = texts[0]
        location = sample.Placement
        location.Rotation = app.Rotation(app.Vector(0, 0, 1), 15.)
        sample.Placement = location
        try:
            bridge.correct_text(app, doc, labels)
        except ValueError as exc:
            assert "unexpected text orientation" in str(exc)
        else:
            raise AssertionError("a non-import rotation must never be guessed")
    finally:
        app.closeDocument(doc.Name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("examples", type=Path)
    directory = parser.parse_args().examples.resolve(strict=True)
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        negatives(root, directory/"indicator.dxf")
        fc = bridge.setup(temp)
        verify(fc, root, directory/"demo.dxf", 2, [(14,20,0), (14,54,0)], 8, 0, 2)
        verify(fc, root, directory/"indicator.dxf", 1.5, [(36,153,0), (36,255,0)], 66, 4, 6)
        literal_text(fc, root, directory/"indicator.dxf")
        print("PASS: examples and literal text reopened. Unsupported inputs and overwrites refused.")
