"""Independent mathematical fixtures for chart geometry. Rendered Office tests are optional."""
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

import numpy as np
from PIL import Image
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE as T
from pptx.oxml.ns import qn
from pptx.util import Pt

from chart_geometry_proof import verify


INK = ["237166", "D73717", "626CD2", "EFA900"]
PAIRS = [([10, 25, 40, 30], [10, 25, 28, 30]),
         ([6, 3, 2, 1], [5, 3, 2, 1])]


def source(row):
    data = CategoryChartData()
    data.categories = list("ABCD")
    data.add_series("Units", row)
    return data


def fixture():
    p = Presentation()
    p.slide_width, p.slide_height = Pt(800), Pt(500)
    for i, kind in enumerate([T.LINE_MARKERS, T.DOUGHNUT]):
        sl = p.slides.add_slide(p.slide_layouts[6])
        sh = sl.shapes.add_chart(kind, Pt(200), Pt(50), Pt(400), Pt(400), source(PAIRS[i][0]))
        c = sh.chart
        c.has_title = False
        c.has_legend = False
        series = c.series[0]
        if not i:
            c.category_axis.visible = c.value_axis.visible = False
            c.value_axis.minimum_scale = 0
            c.value_axis.maximum_scale = 50
            c.value_axis.has_major_gridlines = False
            series.smooth = False
            series.format.line.color.rgb = RGBColor.from_string(INK[0])
            series.format.line.width = Pt(4)
        else:
            for point, color in zip(series.points, INK):
                point.format.fill.solid()
                point.format.fill.fore_color.rgb = RGBColor.from_string(color)
            c.plots[0]._element.find(qn("c:firstSliceAng")).set("val", "35")
    return p


def calculate_pixels(i, row):
    # Pure numerical controls for failure cases, unrelated to renderer evidence.
    y, x = np.indices((500, 800))
    pixels = np.full((500, 800, 3), 255, dtype=np.uint8)
    if i == 0:
        line = np.interp(x, [250, 350, 450, 550], 430 - np.array(row)*7.2)
        mask = (x >= 250) & (x <= 550) & (np.abs(y-line) < 3)
        pixels[mask] = list(bytes.fromhex(INK[0]))
    else:
        radius = np.hypot(x-400, y-250)
        angle = (np.degrees(np.arctan2(x-400, 250-y))-35) % 360
        section = np.searchsorted(np.cumsum(row)*360 / sum(row), angle)
        for j, col in enumerate(INK):
            mask = (section == j) & (radius >= 95) & (radius <= 190)
            pixels[mask] = list(bytes.fromhex(col))
    return pixels


class GeometryTest(unittest.TestCase):
    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.files = [self.root / name for name in ("before.pptx", "after.pptx")]
        fixture().save(self.files[0])
        self.edit = Presentation(self.files[0])
        for i, pair in enumerate(PAIRS):
            self.edit.slides[i].shapes[0].chart.replace_data(source(pair[1]))
            for j, row in enumerate(pair):
                Image.fromarray(calculate_pixels(i, row)).save(self.path(i, j))
        self.edit.save(self.files[1])

    def path(self, i, j):
        return self.root / f"check-{i}-{j}.png"

    def check(self, i, **kwargs):
        return verify(*self.files, i+1, self.path(i, 0), self.path(i, 1), **kwargs)

    def test_line_estimates_point_displacement(self):
        report = self.check(0)
        self.assertAlmostEqual(report["geometry"]["y_px"][1][2], 228.4, delta=1)
        self.assertEqual(report["after"]["values"], PAIRS[0][1])
        self.check(0, x_limits=(250, 550))
        json.dumps(report)

    def test_decoration_in_line_color(self):
        for j, row in enumerate(PAIRS[0]):
            pixels = calculate_pixels(0, row)
            pixels[95:102, 220:282] = list(bytes.fromhex(INK[0]))
            pixels[310:319, 402:422] = list(bytes.fromhex(INK[0]))
            Image.fromarray(pixels).save(self.path(0, j))
        self.check(0, x_limits=(250,550))

    def test_narrow_sector_needs_alternative_proof(self):
        from chart_geometry_proof import _angles
        for counts in ([99, 1], [89, 1]):
            with self.subTest(counts=counts), self.assertRaisesRegex(ValueError, "Sector too narrow"):
                _angles(None, (None, INK[:2], 0, .55), counts, None)

    def test_sector_change_and_color_are_independent_limits(self):
        from chart_geometry_proof import _style
        for j, row in enumerate(([25]*4, [26,24,25,25], [30,20,25,25])):
            n = min(j, 1)
            shape = self.edit.slides[1].shapes[0]
            shape.chart.replace_data(source(row))
            self.edit.save(self.files[n])
            Image.fromarray(calculate_pixels(1, row)).save(self.path(1, n))
            if j == 1:
                with self.assertRaisesRegex(ValueError, "inconclusive"):
                    self.check(1, ring=(400, 250, 190))
        self.check(1, ring=(400, 250, 190))
        for i, ink in enumerate(["778899", "7788AB"]):
            shape.chart.series[0].points[i].format.fill.fore_color.rgb = RGBColor.from_string(ink)
        with self.assertRaisesRegex(ValueError, "too similar"):
            _style(shape, 4)

    def test_rotated_ring_sector_widths(self):
        report = self.check(1, ring=(400, 250, 190))
        for v, row in zip(report["geometry"]["degrees"], PAIRS[1]):
            np.testing.assert_allclose(v, np.array(row)*360/sum(row), atol=1)
        self.assertEqual(report["geometry"]["start_clockwise_deg"], 35)

    def test_changed_caption_cannot_prove_geometry(self):
        for i, pair in enumerate(PAIRS):
            with self.subTest(i=i):
                pixels = calculate_pixels(i, pair[0])
                pixels[15:25, 50:75] = 0
                Image.fromarray(pixels).save(self.path(i, 1))
                with self.assertRaises(ValueError):
                    self.check(i)

    def test_wrong_segment_or_sector(self):
        for i, row in enumerate([[10,25,32,30], [5,2,3,1]]):
            with self.subTest(i=i):
                Image.fromarray(calculate_pixels(i, row)).save(self.path(i, 1))
                with self.assertRaises(ValueError):
                    self.check(i)

    def test_cache_diverges_from_workbook(self):
        for i in (0, 1):
            ch = self.edit.slides[i].shapes[0].chart
            cache = ch._chartSpace.find(".//"+qn("c:numCache"))
            cache.find(".//"+qn("c:v")).text = "99"
        self.edit.save(self.files[1])
        for i in (0, 1):
            with self.assertRaisesRegex(ValueError, "cache"):
                self.check(i)

    def test_changed_axis_or_angle(self):
        self.edit.slides[0].shapes[0].chart.value_axis.maximum_scale = 55
        self.edit.slides[1].shapes[0].chart.plots[0]._element.find(qn("c:firstSliceAng")).set("val","12")
        self.edit.save(self.files[1])
        for i in (0, 1):
            with self.assertRaisesRegex(ValueError, "scale"):
                self.check(i)

    def test_missing_workbook_change(self):
        self.edit.slides[0].shapes[0].chart.replace_data(source(PAIRS[0][0]))
        self.edit.save(self.files[1])
        with self.assertRaisesRegex(ValueError, "No workbook change"):
            self.check(0)

    @unittest.skipUnless(os.environ.get("JEE_SOFFICE"), "Set JEE_SOFFICE for actual office exports")
    def test_impress_and_pdfium(self):
        import pypdfium2 as pdfium
        subprocess.run([os.environ["JEE_SOFFICE"],
                        "-env:UserInstallation="+(self.root/"profile").as_uri(), "--headless",
                        "--norestore", "--convert-to", "pdf", "--outdir", str(self.root),
                        *map(str, self.files)], check=True, timeout=120, capture_output=True)
        for j, f in enumerate(self.files):
            with pdfium.PdfDocument(f.with_suffix(".pdf")) as pdf:
                for i in (0, 1):
                    page = pdf[i]
                    page.render(scale=2).to_pil().save(self.path(i, j))
                    page.close()
        for i in (0, 1):
            self.assertEqual(self.check(i)["matched_caches"], True)


if __name__ == "__main__":
    unittest.main()
