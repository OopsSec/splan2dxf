"""Run /usr/bin/python3 -I verification/test_freecad_text.py examples on Debian 13."""
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import freecad_text as beta


def start(path, job):
    run = subprocess.run([sys.executable, "-I", beta.__file__, "start", path, job],
                         capture_output=True, text=True, timeout=90)
    if run.returncode:
        raise RuntimeError(run.stderr + run.stdout)


def expect_refusal(job, reason, *expected):
    out = job/"bad.dxf"
    try:
        beta.apply(job, out, *expected)
    except ValueError as exc:
        assert reason in str(exc), str(exc)
        assert not out.exists()
        return
    raise AssertionError(reason)


def check_batch(app, home, job, resistors, data, marker, first):
    ref = (job/"reference.FCStd").read_bytes()
    names = [name for _, name in reversed(resistors)]
    r1, r2, r3 = ("R1", "330", "470"), ("R2", "330", "560"), ("R3", "330", "820")

    def save(folder, edits, move=False):
        path = folder/"edit.FCStd"
        if folder == job:
            path.write_bytes(ref)
        doc = app.openDocument(str(path))
        try:
            for i, value in edits:
                doc.getObject(names[i]).Text = [value]
            if move:
                doc.getObject(names[2]).Placement.Base.x = 75.0
            doc.recompute()
            doc.save()
        finally:
            app.closeDocument(doc.Name)

    def values(*numbers):
        chunks = data.split(marker)
        return chunks[0] + b"".join(marker.replace(b"330", number) + chunk
                                   for number, chunk in zip(numbers, chunks[1:], strict=True))

    # Edit R2 first. CLI order, FreeCAD object order and edit order need not agree.
    edits = [(1, "560"), (0, "470")]
    save(job, edits)
    expect_refusal(job, "more than one")
    expect_refusal(job, "change count", r1)
    expect_refusal(job, "change count", r1, r2, r3)
    expect_refusal(job, "duplicate reference", r1, r1)
    expect_refusal(job, "missing first", None, r2)
    expect_refusal(job, "unique GROUP", r1, r3)
    expect_refusal(job, "unexpected new", ("R2", "330", "470"), ("R1", "330", "560"))
    expect_refusal(job, "unexpected old", r1, ("R2", "220", "560"))
    # A broken link on either component must also stop the first edit.
    for old, new, reason in [
        (b"  5\r\n176\r\n", b"  5\r\n175\r\n", "duplicate"),
        (b"340\r\n189\r\n", b"340\r\n189\r\n340\r\n0175\r\n", "unknown member"),
        (b"1071\r\n13482\r\n", b"1071\r\n12186\r\n", "split TEXT"),
        (b"330\r\n186\r\n", b"330\r\n172\r\n", "inconsistent GROUP"),
    ]:
        assert old in data
        source = data.replace(old, new)
        (job/"source.dxf").write_bytes(source)
        (job/"checksums").write_bytes(beta.checksums(source, ref))
        expect_refusal(job, reason, r1, r2)
    (job/"source.dxf").write_bytes(data)
    (job/"checksums").write_bytes(beta.checksums(data, ref))
    beta.apply(job, None, r2, r1)
    pair = home/"pair.dxf"
    subprocess.run([sys.executable, "-I", beta.__file__, "apply", job, pair,
                    "--expect", *r1, "--expect", *r2], check=True, timeout=30)
    assert pair.read_bytes() == values(b"470", b"560", b"330")

    # Independent route through two single-edit jobs. Reopen the joint result too.
    sequential, reopened = home/"sequential", home/"reopened"
    start(first, sequential)
    save(sequential, [(1, "560")])
    beta.apply(sequential, home/"two.dxf", r2)
    assert (home/"two.dxf").read_bytes() == pair.read_bytes()
    start(pair, reopened)
    doc = app.openDocument(str(reopened/"edit.FCStd"))
    try:
        assert [doc.getObject(n).Text[0] for n in names] == ["470", "560", "330"]
        doc.save()
    finally:
        app.closeDocument(doc.Name)
    beta.apply(reopened, home/"copy.dxf")
    assert (home/"copy.dxf").read_bytes() == pair.read_bytes()

    save(job, edits + [(2, "820")])
    expect_refusal(job, "change count", r1, r2)
    beta.apply(job, home/"three.dxf", r3, r1, r2)
    assert (home/"three.dxf").read_bytes() == values(b"470", b"560", b"820")
    save(job, [(0, "470"), (1, "470")])
    beta.apply(job, home/"equal.dxf", ("R2", "330", "470"), r1)
    assert (home/"equal.dxf").read_bytes() == values(b"470", b"470", b"330")
    save(job, edits, move=True)
    expect_refusal(job, "unsupported", r1, r2)
    save(job, [(0, "470"), (1, "560 Ω")])
    expect_refusal(job, "original space and unit", r1, ("R2", "330", "560 Ω"))
    print("Verified joint edits, reversed order, identical values and all-or-nothing refusal")


def check_number_layout():
    for value in ("0", "0,00", "001.50", "1" * 16,
                  "1.234567890123456 мм²", "1,2\u00a0μF", "1.2\u202fµF"):
        beta.number_layout(value)
    for value in ("1" * 17, "0." + "0" * 16, "1,2.3", "1 ¼", "2 ²", "0,5 Ⅺ",
                  "1e2", "4k7", "1.", ".5", "１.２", "1 234,5", "0,1\tF"):
        try:
            beta.number_layout(value)
        except ValueError as exc:
            if len(value) >= 17:
                assert "16 digits" in str(exc)
        else:
            raise AssertionError(value)


def check_decimals(app, folder, home):
    # Keep the original example intact. Construct a second, mixed-locale sheet.
    source = (folder/"demo.dxf").read_bytes()
    old, new = "4,7 кОм", "6,8 кОм"
    second, replacement = "0.10\u202fµF", "0.22\u202fµF"
    data = source.replace("330 Ω".encode(), old.encode()).replace("Красный".encode(), second.encode())
    src, job = home/"decimals.dxf", home/"decimals"
    src.write_bytes(data)
    start(src, job)
    edit = job/"edit.FCStd"
    reference = (job/"reference.FCStd").read_bytes()

    def save(value, other):
        edit.write_bytes(reference)
        doc = app.openDocument(str(edit))
        try:
            labels = {o.Text[0]: o for o in doc.Objects if "Text" in o.PropertiesList}
            labels[old].Text, labels[second].Text = [value], [other]
            doc.recompute()
            doc.save()
        finally:
            app.closeDocument(doc.Name)

    first = ("R1", old, new)
    save(old, second)
    beta.apply(job, home/"decimal-control.dxf")
    assert (home/"decimal-control.dxf").read_bytes() == data
    save(new, second)
    beta.apply(job, home/"decimal-single.dxf", first)
    one = data.replace(old.encode(), new.encode())
    assert (home/"decimal-single.dxf").read_bytes() == one
    save(new, replacement)
    pair = ("VD1", second, replacement)
    expect_refusal(job, "U+202F, expected U+0020", first, ("VD1", "0.10 µF", replacement))
    out = home/"decimal-pair.dxf"
    beta.apply(job, None, first, pair)
    beta.apply(job, out, pair, first)
    assert out.read_bytes() == one.replace(second.encode(), replacement.encode())
    start(out, home/"decimal-reopened")
    beta.apply(home/"decimal-reopened", home/"decimal-copy.dxf")
    assert (home/"decimal-copy.dxf").read_bytes() == out.read_bytes()

    for changed, reason in [
        ("0,22\u202fµF", "decimal mark"), ("02.2\u202fµF", "decimal mark"),
        ("0.22\u202fμF", "U+03BC, expected U+00B5"),
        ("0.22\u00a0µF", "U+00A0, expected U+202F"), ("-0.2\u202fµF", "same-length"),
    ]:
        save(new, changed)
        expect_refusal(job, reason, first, ("VD1", second, changed))
    assert src.read_bytes() == data
    print("Verified decimal marks, exact unit symbols, whitespace and joint refusal")


def check_example(folder, home):
    src = folder/"indicator.dxf"
    data = src.read_bytes()
    job, edit = home/"job", home/"job/edit.FCStd"
    start(src, job)
    ref = (job/"reference.FCStd").read_bytes()
    control, changed = home/"control.dxf", home/"changed.dxf"
    app = beta.bridge.setup(str(home))
    doc = app.openDocument(str(edit))
    doc.recompute()
    doc.save()
    app.closeDocument(doc.Name)
    beta.apply(job, control)
    assert control.read_bytes() == data
    expected = ("R1", "330", "470")
    expect_refusal(job, "found none", expected)
    doc = app.openDocument(str(edit))
    doc.recompute()
    resistors = sorted((o.Placement.Base.y, o.Name) for o in doc.Objects
                       if "Text" in o.PropertiesList and o.Text == ["330"])
    assert len(resistors) == 3 and 245 < resistors[-1][0] < 246
    top = resistors[-1][1]
    doc.getObject(top).Text = ["470"]
    doc.recompute()
    doc.save()
    app.closeDocument(doc.Name)
    doc = app.openDocument(str(edit))
    doc.recompute()
    assert doc.getObject(top).Text == ["470"]
    app.closeDocument(doc.Name)
    # Check without writing, then repeat the guard when writing.
    beta.apply(job, None, expected)
    expect_refusal(job, "unique GROUP", ("R2", "330", "470"))
    expect_refusal(job, "unexpected new", ("R1", "330", "560"))
    expect_refusal(job, "unexpected old", ("R1", "220", "470"))
    expect_refusal(job, "ambiguous reference", ("RX", "330", "470"))
    beta.apply(job, changed, expected)
    # Independent byte oracle for this public fixture, including all non-model data.
    marker = b"\r\n  1\r\n330\r\n"
    assert data.count(marker) == 3
    assert changed.read_bytes() == data.replace(marker, marker.replace(b"330", b"470"), 1)
    try:
        beta.apply(job, control)
    except ValueError as exc:
        assert "NEW" in str(exc)
    else:
        raise AssertionError("overwritten control")
    assert control.read_bytes() == data

    # Reopen the corrected DXF as a new job. A selection or a zoom must not
    # invalidate the reference. Enable the author's profile on this save.
    again = home/"again"
    start(changed, again)
    import FreeCADGui as gui
    doc = app.openDocument(str(again/"edit.FCStd"))
    prefs = app.ParamGet("User parameter:BaseApp/Preferences/Document")
    try:
        prefs.SetBool("prefSetAuthorOnSave", True)
        prefs.SetString("prefAuthor", "Example profile")
        obj, = (o for o in doc.Objects if "Text" in o.PropertiesList and o.Text == ["470"])
        obj.Text = ["560"]
        doc.recompute()
        gui.Selection.addSelection(obj)
        gui.activeDocument().activeView().fitAll()
        gui.updateGui()
        doc.save()
    finally:
        prefs.SetBool("prefSetAuthorOnSave", False)
        app.closeDocument(doc.Name)
    second = home/"next.dxf"
    beta.apply(again, second, ("R1", "470", "560"))
    assert second.read_bytes() == data.replace(marker, marker.replace(b"330", b"560"), 1)

    # The middle label has the same number. Reject a wrong target, allow R2.
    edit.write_bytes(ref)
    doc = app.openDocument(str(edit))
    try:
        doc.getObject(resistors[1][1]).Text = ["470"]
        doc.recompute()
        doc.save()
    finally:
        app.closeDocument(doc.Name)
    expect_refusal(job, "unique GROUP", expected)
    middle = home/"middle.dxf"
    beta.apply(job, middle, ("R2", "330", "470"))
    a, b, c, d = data.split(marker)
    assert middle.read_bytes() == a + marker + b + marker.replace(b"330", b"470") + c + marker + d

    check_batch(app, home, job, resistors, data, marker, changed)

    def reject(edit_op, reason):
        edit.write_bytes(ref)
        doc = app.openDocument(str(edit))
        try:
            obj = doc.getObject(top)
            obj.Text = ["470"]
            edit_op(doc, obj)
            doc.recompute()
            doc.save()
        finally:
            app.closeDocument(doc.Name)
        expect_refusal(job, reason)

    reject(lambda d, t: setattr(t, "Text", ["4k7"]), "same-length")
    reject(lambda d, t: setattr(t, "Text", ["1200"]), "same-length")
    reject(lambda d, t: setattr(t, "Text", ["470", "Ω"]), "multiline")
    reject(lambda d, t: setattr(d.getObject(resistors[0][1]), "Text", ["220"]), "more than one")
    reject(lambda d, t: setattr(t.ViewObject, "FontSize", 8.0), "unsupported")
    reject(lambda d, t: setattr(t, "Visibility", False), "unsupported")
    reject(lambda d, t: setattr(d, "CreatedBy", "Changed creator"), "unsupported")
    reject(lambda d, t: setattr(t.Placement.Base, "x", 75.0), "unsupported")
    reject(lambda d, t: d.removeObject(resistors[0][1]), "unsupported")
    reject(lambda d, t: setattr(d.SPlanMarkers, "Shape", d.SP_WIRE.Shape), "unsupported")

    _, labels = beta.snapshot(ref)
    for old, new, reason in [
        (b"206.38461730957033", b"245.3846173095703", "ambiguous TEXT position"),
        (b"1071\r\n13612", b"1071\r\n12316", "split TEXT"),
        (b" 20\r\n245.3846173095703", b" 20\r\n1\r\n 20\r\n245.3846173095703", "duplicate"),
        (b"330\r\n17\r\n", b"330\r\nAF\r\n330\r\n17\r\n", "owner"),
    ]:
        assert old in data
        try:
            beta.patch(data.replace(old, new), labels[top], ("470", *labels[top][1:]))
        except ValueError as exc:
            assert reason in str(exc), str(exc)
        else:
            raise AssertionError(reason)
    for old, new, reason in [
        (b"  1\r\nR2\r\n", b"  1\r\nR1\r\n", "ambiguous reference"),
        (b"340\r\n174\r\n", b"340\r\n179\r\n", "unique GROUP"),
        (b"340\r\n175\r\n", b"340\r\n175\r\n340\r\n175\r\n", "ambiguous GROUP"),
        (b"330\r\n172\r\n", b"330\r\n173\r\n", "inconsistent GROUP"),
        (b"340\r\n175\r\n", b"340\r\n175\r\n340\r\n189\r\n", "multiple matching"),
    ]:
        assert old in data
        try:
            beta.patch(data.replace(old, new), labels[top], ("470", *labels[top][1:]), expected)
        except ValueError as exc:
            assert reason in str(exc), str(exc)
        else:
            raise AssertionError(reason)
    start(src, home/"other")
    edit.write_bytes((home/"other/edit.FCStd").read_bytes())
    expect_refusal(job, "foreign")
    (job/"source.dxf").write_bytes(changed.read_bytes())
    expect_refusal(job, "source DXF")
    (job/"source.dxf").write_bytes(data)
    (job/"reference.FCStd").write_bytes(edit.read_bytes())
    expect_refusal(job, "reference FCStd")
    assert src.read_bytes() == data
    print("Verified unchanged control, R1 edit, untouched neighbours and unsupported edits")

    # Independent drawing with a unit suffix, LF line endings and coloured fills.
    demo = home/"demo.dxf"
    source = (folder/"demo.dxf").read_bytes().replace(b"\r\n", b"\n")
    demo.write_bytes(source)
    job = home/"second"
    start(demo, job)
    doc = app.openDocument(str(job/"edit.FCStd"))
    text, = (o for o in doc.Objects if "Text" in o.PropertiesList and o.Text == ["330 Ω"])
    text.Text = ["820 Ω"]
    doc.recompute()
    doc.save()
    app.closeDocument(doc.Name)
    expect_refusal(job, "unexpected old", ("R1", "330", "820"))
    beta.apply(job, home/"second.dxf", ("R1", "330 Ω", "820 Ω"))
    assert (home/"second.dxf").read_bytes() == source.replace("330 Ω".encode(), "820 Ω".encode())
    print("Verified second drawing with unchanged suffix")

    # Independent two-group example with Cyrillic and different unit suffixes.
    dual = home/"units.dxf"
    raw = source.replace("Красный".encode(), "20 мА".encode()).replace(b"VD1", "ЛД1".encode())
    dual.write_bytes(raw)
    job = home/"units"
    start(dual, job)
    doc = app.openDocument(str(job/"edit.FCStd"))
    try:
        values = {o.Text[0]: o for o in doc.Objects if "Text" in o.PropertiesList}
        values["330 Ω"].Text = ["470 Ω"]
        values["20 мА"].Text = ["15 мА"]
        doc.recompute()
        doc.save()
    finally:
        app.closeDocument(doc.Name)
    first = ("R1", "330 Ω", "470 Ω")
    expect_refusal(job, "U+0410, expected U+0041", first, ("ЛД1", "20 мА", "15 мA"))  # Latin A
    beta.apply(job, home/"units-out.dxf", ("ЛД1", "20 мА", "15 мА"), first)
    exact = raw.replace("330 Ω".encode(), "470 Ω".encode()).replace("20 мА".encode(), "15 мА".encode())
    assert (home/"units-out.dxf").read_bytes() == exact

    check_decimals(app, folder, home)

    # A short oblique segment requires another native save to stabilize.
    line = b" 10\n16\n 20\n54\n 30\n0\n 11\n32.5\n 21\n54\n"
    slope = (b" 10\n15.69609626013619952\n 20\n52.94016142915290146\n 30\n0\n"
             b" 11\n15.61803405345169971\n 21\n52.82442944840649801\n")
    assert source.count(line) == 1
    data = source.replace(line, slope)
    oblique, job = home/"oblique.dxf", home/"oblique"
    oblique.write_bytes(data)
    start(oblique, job)
    for value in ("330 Ω", "470 Ω"):
        doc = app.openDocument(str(job/"edit.FCStd"))
        try:
            label, = (o for o in doc.Objects if "Text" in o.PropertiesList and o.Text == ["330 Ω"])
            label.Text = [value]
            doc.recompute()
            doc.save()
        finally:
            app.closeDocument(doc.Name)
        out = home/(value[:3]+".dxf")
        beta.apply(job, out)
        assert out.read_bytes() == data.replace("330 Ω".encode(), value.encode())
    print("Verified oblique edge across an unchanged save and a correction")


if __name__ == "__main__":
    check_number_layout()
    with tempfile.TemporaryDirectory() as tmp:
        check_example(Path(sys.argv[1]).resolve(), Path(tmp))
