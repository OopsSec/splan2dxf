"""Negative controls for the printed A4 exercise, all edits in memory."""
import unittest

import ezdxf
import pymupdf

from eskd import EXAMPLES, check_dxf, check_pdf
from terminal_spacing import MM


class PaperLayoutTest(unittest.TestCase):
    def test_published_examples(self):
        check_dxf(ezdxf.readfile(EXAMPLES / "indicator.dxf"))
        with pymupdf.open(EXAMPLES / "indicator.pdf") as pdf:
            check_pdf(pdf)

    def test_moved_edge_or_shortened_row(self):
        doc = ezdxf.readfile(EXAMPLES / "indicator.dxf")
        lines = doc.modelspace().query('LINE[layer=="SP_FRAME"]')
        for name, origin, delta in (
            ("title block", (20, 60), (0, 1)),
            ("field 2 left", (85, 60), (1, 0)),
            ("field 2 right", (195, 60), (1, 0)),
            ("field 2 bottom", (85, 45), (0, 1)),
            ("parts column", (150, 135), (1, 0)),
            ("parts row", (20, 72), (0, -1)),
            ("parts row", (20, 120), (-1, 0)),
        ):
            with self.subTest(name=name, origin=origin):
                line = next(e for e in lines if tuple(e.dxf.start)[:2] == origin)
                old = line.dxf.end
                line.dxf.end = old + (*delta, 0)
                with self.assertRaisesRegex(ValueError, name):
                    check_dxf(doc)
                line.dxf.end = old

    def test_document_code(self):
        doc = ezdxf.readfile(EXAMPLES / "indicator.dxf")
        code = doc.modelspace().query('TEXT[rotation==180]').first
        code.dxf.rotation = 0
        with self.assertRaisesRegex(ValueError, "direction"):
            check_dxf(doc)
        code.dxf.rotation = 180
        code.dxf.text = "УЧ.002 Э3"
        with self.assertRaisesRegex(ValueError, "document code"):
            check_dxf(doc)

    def test_swapped_document_code_heights(self):
        doc = ezdxf.readfile(EXAMPLES / "indicator.dxf")
        a, b = doc.modelspace().query('TEXT[text=="УЧ.001 Э3"]')
        a.dxf.height, b.dxf.height = b.dxf.height, a.dxf.height
        with self.assertRaisesRegex(ValueError, "document code"):
            check_dxf(doc)

    def test_pdf_stroke_change_with_unchanged_grid(self):
        with pymupdf.open(EXAMPLES / "indicator.pdf") as doc:
            doc[0].draw_line((110 / MM, 185 / MM), (145 / MM, 185 / MM), width=.7 / MM)
            with self.assertRaisesRegex(ValueError, "Printed stroke"):
                check_pdf(doc)

    def test_parts_and_graphics(self):
        doc = ezdxf.readfile(EXAMPLES / "indicator.dxf")
        model = doc.modelspace()
        for query, attribute, value, message in (
            ('TEXT[text=="3"]', "text", "2", "quantities"),
            ('TEXT[text=="R2"]', "text", "R1", "Symbol groups"),
            ('TEXT[text=="R1-R3"]', "text", "R1-R2", "references"),
            ('LINE[layer=="SP_WIRE"]', "lineweight", 70, "lineweight"),
            ('TEXT[text=="HL1"]', "height", 3.2, "text height"),
            ('LINE[layer=="SP_FRAME" & lineweight==30]', "lineweight", 70, "lineweights"),
            ('TEXT[height>6]', "height", 5, "document code"),
            ('TEXT[text=="HL1"]', "height", 5, "text heights"),
        ):
            with self.subTest(query=query):
                d = model.query(query).first.dxf
                old = getattr(d, attribute)
                setattr(d, attribute, value)
                with self.assertRaisesRegex(ValueError, message):
                    check_dxf(doc)
                setattr(d, attribute, old)

    def test_shifted_pdf_retains_frame_size(self):
        with pymupdf.open(EXAMPLES / "indicator.pdf") as source, pymupdf.open() as shifted:
            page = shifted.new_page(width=210 / MM, height=297 / MM)
            page.show_pdf_page(page.rect + (1 / MM, 0, 1 / MM, 0), source, 0)
            with self.assertRaisesRegex(ValueError, "frame"):
                check_pdf(shifted)


if __name__ == "__main__":
    unittest.main()
