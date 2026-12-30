"""Controls for the public A4 example. The two-circle page is synthetic."""
import math
from pathlib import Path
import unittest

import pymupdf

from terminal_spacing import MM, check_spacing, measure


class SpacingTest(unittest.TestCase):
    def setUp(self):
        self.doc = pymupdf.open()
        self.addCleanup(self.doc.close)
        self.page = self.doc.new_page(width=595, height=842)

    def test_reported_centres(self):
        # Recreate only the coordinates reported in PR #4, in reverse order.
        for y in (408.38, 119.18):
            self.page.draw_circle((97.74, y), 1.5 / MM)
        top, bottom = measure(self.doc)
        self.assertLess(top.y, bottom.y)
        self.assertAlmostEqual(math.dist(top, bottom) * MM, 102.02333, places=4)
        self.page.set_rotation(90)
        with self.assertRaisesRegex(ValueError, "unrotated"):
            measure(self.doc)

    def test_different_diameters_and_extra_candidate(self):
        # A measurement of top edges would be off by 0.1 mm.
        self.page.draw_circle((100, 100), 1.45 / MM)
        self.page.draw_circle((100, 100 + 102 / MM), 1.55 / MM)
        self.assertAlmostEqual(math.dist(*measure(self.doc)) * MM, 102, places=4)
        self.page.draw_circle((100, 600), 1.5 / MM)
        with self.assertRaisesRegex(ValueError, "found 3"):
            measure(self.doc)

    def test_shifted_terminal(self):
        self.page.draw_circle((100, 100), 1.5 / MM)
        self.page.draw_circle((101, 100 + 102 / MM), 1.5 / MM)
        with self.assertRaisesRegex(ValueError, "aligned"):
            measure(self.doc)

    def test_saved_pdf(self):
        example = Path(__file__).resolve().parents[1] / "examples" / "indicator.pdf"
        with pymupdf.open(example) as doc:
            pitch = check_spacing(doc[0].get_drawings())
            self.assertAlmostEqual(pitch, math.dist(*measure(doc)) * MM)

    def test_empty_page_and_square(self):
        with self.assertRaisesRegex(ValueError, "found 0"):
            measure(self.doc)
        self.page.draw_circle((100, 100), 1.5 / MM)
        self.page.draw_rect((90, 200, 90 + 3 / MM, 200 + 3 / MM))
        with self.assertRaisesRegex(ValueError, "found 1"):
            measure(self.doc)


if __name__ == "__main__":
    unittest.main()
