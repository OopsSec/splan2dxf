"""Independent DXF inputs for the optional Fit recovery tool. No GDAL installation needed."""
from io import StringIO
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import ezdxf

from restore_fit import restore, sections

DEMO = Path(__file__).resolve().parents[1] / "examples" / "demo.dxf"
WORD = r"\U+041a\U+043b\U+044e\U+0447"


def resaved(word=WORD, value=r"330\~\U+03a9", *, duplicate=None, first=False,
            move=0, flags=0, file="", occupied=False, version="R2004"):
    """Independent, hand-measured positions. Include an unrelated user edit."""
    doc = ezdxf.new(version)
    doc.units = 4
    m = doc.modelspace()
    m.dxf.extmin = (6.98, 8.4, 0)
    m.dxf.extmax = (148, 68.4, 0)
    doc.layers.add("SP_WIRE")
    doc.layers.add("SP_TEXT").dxf.flags = flags
    doc.styles.new("Test", dxfattribs={"font":file}).set_extended_font_data("Arial")
    for a, b in [((32.5, 54), (16, 54)), ((55.5, 54), (74, 54)), ((4, 5), (6, 7))]:
        m.add_lwpolyline([a, b], dxfattribs={"layer":"SP_WIRE"})
    m.add_circle((73, 54), 1.25)
    labels = [(word, 51.52+move, 41.4), (value, 92.52, 41.4)]
    if duplicate:
        labels.append(("other", *duplicate))
    for text, x, y in labels if first else reversed(labels):
        if text is not None:
            m.add_mtext(text, dxfattribs=dict(layer="SP_TEXT", color=157, style="Test",
                                              char_height=4.16, attachment_point=7, insert=(x, y)))
    if occupied:
        m.add_text("NEW", dxfattribs=dict(insert=(36.48, 41.4), align_point=(51.6, 41.4),
                                         halign=5, style="Test", layer="SP_TEXT", height=4.16))
    stream = StringIO()
    doc.write(stream)
    return stream.getvalue().encode(doc.output_encoding)


class Recovery(unittest.TestCase):
    def test_two_versions_and_line_endings(self):
        for version in ("R2004", "R2010"):
            for newline in (b"\n", b"\r\n"):
                with self.subTest(version=version, newline=newline):
                    src = DEMO.read_bytes()
                    copy = resaved(version=version).replace(b"\n", newline)
                    data, count = restore(src, copy)
                    self.assertEqual((count["restored"], count["nbsp"]), (2, 1))
                    self.assertEqual(data.count(newline), data.count(b"\n"))
                    doc = ezdxf.read(StringIO(data.decode(), newline=None))
                    self.assertEqual(doc.dxfversion, "AC1024")
                    self.assertEqual(tuple(doc.header["$EXTMAX"]), (148, 68.4, 0))
                    value, key = doc.modelspace().query("TEXT")
                    self.assertEqual(value.dxf.text, "330\u00a0Ω")
                    self.assertEqual(key.dxf.text, "Ключ")
                    self.assertEqual((key.dxf.halign, key.dxf.valign, key.dxf.height), (5, 0, 4.16))
                    self.assertAlmostEqual(key.dxf.insert.x, 36.48)
                    self.assertAlmostEqual(key.dxf.align_point.x, 51.52)
                    self.assertEqual((key.dxf.color, key.dxf.style), (157, "Test"))
                    self.assertIsNone(restore(src, data)[0])
                    old, new = [sections(raw.decode())[1] for raw in (copy, data)]
                    self.assertEqual(list(old), list(new))
                    for handle, (tags, record) in old.items():
                        if tags[0][1] != "MTEXT":
                            self.assertEqual(new[handle][1], record)

    def test_keep_changes(self):
        for other in ("Kлюч", "Ключ ", "Ключ\\P", "{\\fArial;Ключ}", None):
            copy = resaved(word=other, version="R2010")
            data, count = restore(DEMO.read_bytes(), copy)
            self.assertEqual(count["restored"], 1)
            self.assertEqual(count["remaining_mtext"], int(other is not None))
            self.assertEqual(count["source_labels"], 8)
            self.assertEqual(count["copy_labels"], 1 + int(other is not None))
            old, new = [sections(raw.decode())[1] for raw in (copy, data)]
            for handle, (tags, record) in old.items():
                if dict(tags).get(1) == other:
                    self.assertEqual(new[handle][1], record)
        data, c = restore(DEMO.read_bytes(), resaved(word="X", value="470"))
        self.assertIsNone(data)
        self.assertEqual(c["edited"], 2)

    def test_blockers(self):
        for first in (False, True):
            for other in ((51.52, 41.4), (51.520006, 41.400008), (51.52001, 41.4), (36.48, 41.4)):
                _, c = restore(DEMO.read_bytes(), resaved(duplicate=other, first=first))
                self.assertEqual(c["restored"], 1)
                self.assertGreater(c["ambiguous"], 0)
        for options in (dict(flags=1), dict(flags=4), dict(file="romans.shx")):
            self.assertIsNone(restore(DEMO.read_bytes(), resaved(**options))[0])
        self.assertEqual(restore(DEMO.read_bytes(), resaved(move=.01))[1]["restored"], 1)

    def test_new_text_occupies_start_of_baseline(self):
        data, c = restore(DEMO.read_bytes(), resaved(occupied=True))
        self.assertEqual((c["restored"], c["ambiguous"]), (1, 1))
        self.assertIn(b"NEW", data)
        self.assertIn(WORD.encode(), data)

    def test_second_save(self):
        copy = resaved().replace(b"\\~", b"\xa0")
        data, c = restore(DEMO.read_bytes(), copy)
        self.assertEqual(c["nbsp"], 1)
        self.assertIn("330\u00a0Ω".encode(), data)
        for bad in (b"\xc2\xa0", b"\xff", b"\xc0"):
            with self.assertRaises(ValueError):
                restore(DEMO.read_bytes(), copy.replace(b"\xa0", bad))

    def test_invalid(self):
        src, copy = DEMO.read_bytes(), resaved()
        for bad in (copy.replace(b"$INSUNITS\n 70\n4", b"$INSUNITS\n 70\n1"),
                    copy.replace(b"SP_WIRE", b"OTHER"), copy[:-5]):
            self.assertNotEqual(bad, copy)
            with self.assertRaises(ValueError):
                restore(src, bad)
        for old, new in [(b" 71\n7\n", b" 71\n7.9\n"), (b" 40\n4.16\n", b" 40\n4.17\n"),
                         (b" 71\n7\n", b" 71\n7\n 41\n3\n"), (b" 71\n7\n", b" 71\n7\n 50\n90\n")]:
            bad = copy.replace(old, new)
            self.assertNotEqual(bad, copy)
            self.assertIsNone(restore(src, bad)[0])
        with self.assertRaises(ValueError):
            restore(copy, src)

    def test_cli_never_overwrites(self):
        with tempfile.TemporaryDirectory() as where:
            a, b, c = [Path(where) / name for name in ("source.dxf", "copy.dxf", "fixed.dxf")]
            a.write_bytes(DEMO.read_bytes())
            raw = resaved()
            b.write_bytes(raw)
            cmd = [sys.executable, Path(__file__).with_name("restore_fit.py"), a, b]
            self.assertIn(b"Fewer labels", subprocess.check_output(cmd))
            self.assertFalse(c.exists())
            subprocess.check_output([*cmd, c])
            expected = [a.read_bytes(), raw, c.read_bytes()]
            for name in (a, b, c):
                self.assertNotEqual(subprocess.run([*cmd, name], capture_output=True).returncode, 0)
            self.assertEqual([p.read_bytes() for p in (a, b, c)], expected)


if __name__ == "__main__":
    unittest.main()
