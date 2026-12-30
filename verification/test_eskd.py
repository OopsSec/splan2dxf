"""Negative controls for the printed A4 exercise, all edits in memory."""
import unittest

import ezdxf
import pymupdf

from eskd import DOCUMENT_CODE, EXAMPLES, _printed_parts, check_dxf, check_pdf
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
            ("inventory column", (8, 150), (1, 0)),
            ("inventory column", (13, 150), (1, 0)),
            ("inventory row", (8, 90), (0, 1)),
            ("letter column", (160, 40), (1, 0)),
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
        code.dxf.text = "УЧ.001 Э3"
        with self.assertRaisesRegex(ValueError, "document code"):
            check_dxf(doc)

    def test_shift_inside_field_26(self):
        doc = ezdxf.readfile(EXAMPLES / "indicator.dxf")
        code = doc.modelspace().query('TEXT[rotation==180]').first.dxf
        for delta in ((1, 0, 0), (0, 1, 0)):
            with self.subTest(delta=delta):
                code.insert += delta
                code.align_point += delta
                with self.assertRaisesRegex(ValueError, "Shifted document code in field 26"):
                    check_dxf(doc)
                code.insert -= delta
                code.align_point -= delta

    def test_swapped_document_code_heights(self):
        doc = ezdxf.readfile(EXAMPLES / "indicator.dxf")
        a, b = doc.modelspace().query(f'TEXT[text=="{DOCUMENT_CODE}"]')
        a.dxf.height, b.dxf.height = b.dxf.height, a.dxf.height
        with self.assertRaisesRegex(ValueError, "document code"):
            check_dxf(doc)

    def test_pdf_stroke_change_with_unchanged_grid(self):
        with pymupdf.open(EXAMPLES / "indicator.pdf") as doc:
            doc[0].draw_line((110 / MM, 185 / MM), (145 / MM, 185 / MM), width=.7 / MM)
            with self.assertRaisesRegex(ValueError, "Printed stroke"):
                check_pdf(doc)

    def test_swapped_lineweights_with_unchanged_counts(self):
        doc = ezdxf.readfile(EXAMPLES / "indicator.dxf")
        lines = doc.modelspace().query('LINE[layer=="SP_FRAME"]')
        thin = next(e.dxf for e in lines if tuple(e.dxf.start)[:2] == (20, 55))
        for origin in ((8, 150), (8, 90), (165, 40)):
            with self.subTest(origin=origin):
                thick = next(e.dxf for e in lines if tuple(e.dxf.start)[:2] == origin)
                thin.lineweight, thick.lineweight = thick.lineweight, thin.lineweight
                with self.assertRaisesRegex(ValueError, "lineweights changed at (inventory|letter)"):
                    check_dxf(doc)
                thin.lineweight, thick.lineweight = thick.lineweight, thin.lineweight

    def test_pdf_inventory_and_letter_weights(self):
        # Keep the original vector paths intact but visibly narrow each stroke.
        for x, y, dx, dy in ((8, 150, 0, 2), (16, 207, 2, 0), (160, 264, 0, 2)):
            with self.subTest(x=x, y=y), pymupdf.open(EXAMPLES / "indicator.pdf") as doc:
                page = doc[0]
                a, b = ((x - dx) / MM, (y - dy) / MM), ((x + dx) / MM, (y + dy) / MM)
                page.draw_line(a, b, color=(1, 1, 1), width=1.2 / MM)
                page.draw_line(a, b, width=.3 / MM)
                with self.assertRaisesRegex(ValueError, "Printed stroke"):
                    check_pdf(doc)

    def test_pdf_parts_match_by_cell_not_extraction_order(self):
        with pymupdf.open(EXAMPLES / "indicator.pdf") as doc:
            words = [list(w) for w in doc[0].get_text("words")]
        _printed_parts(reversed(words))
        # Swapping two references preserves every word and every grid line.
        labels = [w for w in words if w[4] in ("HL1", "HL2") and 20 < w[0] * MM < 40]
        a, b = labels
        a[4], b[4] = b[4], a[4]
        with self.assertRaisesRegex(ValueError, "Parts references"):
            _printed_parts(words)

    def test_pdf_word_crosses_column(self):
        with pymupdf.open(EXAMPLES / "indicator.pdf") as doc:
            doc[0].insert_text((158 / MM, 182 / MM), "123", fontsize=10)
            with self.assertRaisesRegex(ValueError, "crosses a grid line"):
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
