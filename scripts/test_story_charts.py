"""Check native chart content in an actual saved and edited presentation."""
import unittest
from io import BytesIO
from zipfile import ZipFile

from openpyxl import load_workbook
from pptx import Presentation
from pptx.enum.chart import XL_CHART_TYPE, XL_MARKER_STYLE
from pptx.oxml.ns import qn
from pptx.util import Pt

from story_charts import composition, revise, trend


class StoryCharts(unittest.TestCase):
    def setUp(self):
        self.deck = Presentation()
        self.slide = self.deck.slides.add_slide(self.deck.slide_layouts[6])
        self.labels = ["甲", "乙", "丙"]
        self.box = (Pt(5), Pt(12), Pt(220), Pt(210))
        self.inks = ["123456", "00AB12", "FBCE24"]

    def line(self, **extra):
        args = dict(box=self.box, labels=self.labels, values=[-1, 6, 3.5],
                    name="偏差（秒）", bounds=(-2, 7), ink=self.inks[0], point=self.inks[2])
        return trend(self.slide, **{**args, **extra})

    def ring(self, **extra):
        args = dict(box=self.box, labels=self.labels, values=[5, 6, 9], name="件数",
                    inks=self.inks, paper="FFFAF1", hole=61, start=298, gap=2)
        return composition(self.slide, **{**args, **extra})

    def round_trip(self, obj, values):
        file = BytesIO()
        self.deck.save(file)
        with ZipFile(file) as z:
            self.assertFalse(any(path.startswith("ppt/media/") for path in z.namelist()))
            books = [path for path in z.namelist() if path.endswith(".xlsx")]
            self.assertEqual(len(books), 1)
            book = load_workbook(BytesIO(z.read(books[0])), data_only=True)
            try:
                self.assertEqual(list(book.active.values),
                                 [(None, obj.name), *zip(self.labels, values)])
            finally:
                book.close()
        self.deck = Presentation(file)
        self.slide = self.deck.slides[0]
        mark = self.slide.shapes[0]
        self.assertEqual(mark.name, obj.name)
        self.assertEqual((mark.left, mark.top, mark.width, mark.height), self.box)
        chart = mark.chart
        self.assertFalse(chart.has_legend or chart.has_title)
        self.assertEqual(list(chart.series[0].values), values)
        self.assertEqual([c.label for c in chart.plots[0].categories], self.labels)
        return mark

    def test_independent_periods_before_drawing(self):
        months = ["Jan", "Feb", "Mar"]
        for labels in (["Jan","Feb","Apr"], ["Feb","Jan","Mar"]):
            with self.assertRaisesRegex(ValueError, "ordered periods"):
                self.line(labels=labels, expected_periods=months)
        self.assertEqual(len(self.slide.shapes), 0)
        self.line(labels=months, expected_periods=months)

    def test_real_trend_and_value_edit_keep_geometry_and_ink(self):
        obj = self.line()
        for edit, values in enumerate(([-1, 6, 3.5], [7, -2, 4])):
            if edit:
                revise(obj, values)
            obj = self.round_trip(obj, values)
            ch = obj.chart
            self.assertEqual(ch.chart_type, XL_CHART_TYPE.LINE_MARKERS)
            self.assertEqual((ch.value_axis.minimum_scale, ch.value_axis.maximum_scale), (-2, 7))
            self.assertFalse(ch.category_axis.visible or ch.value_axis.visible)
            series = ch.series[0]
            self.assertFalse(series.smooth)
            self.assertEqual(series.marker.style, XL_MARKER_STYLE.CIRCLE)
            self.assertEqual(str(series.format.line.color.rgb), self.inks[0])
            self.assertEqual(str(series.marker.format.fill.fore_color.rgb), self.inks[2])

    def test_real_ring_and_value_edit_preserve_part_order_rotation_and_hole(self):
        obj = self.ring()
        for edit, values in enumerate(([5, 6, 9], [4, 5, 11])):
            if edit:
                revise(obj, values)
            obj = self.round_trip(obj, values)
            ch = obj.chart
            self.assertEqual(ch.chart_type, XL_CHART_TYPE.DOUGHNUT)
            plot = ch.plots[0]._element
            for name, value in (("firstSliceAng", "298"), ("holeSize", "61")):
                self.assertEqual([el.get("val") for el in plot.findall(qn("c:" + name))],
                                 [value])
            pts = ch.series[0].points
            self.assertEqual([str(p.format.fill.fore_color.rgb) for p in pts], self.inks)
            self.assertTrue(all(p.format.line.width == Pt(2) for p in pts))

    def test_reject_invalid_input_before_inserting_shape(self):
        for f, overrides in (
            (self.line, dict(values=[1, 2])),
            (self.line, dict(labels=["甲", "甲", "乙"])),
            (self.line, dict(bounds=(0, 7))),
            (self.line, dict(values=[True, 1, 2])),
            (self.line, dict(values=[float("inf"), 1, 2])),
            (self.line, dict(values=[1, float("nan"), 2])),
            (self.line, dict(ink="not-a-colour")),
            (self.ring, dict(box=(0, 0, 0, 1))),
            (self.ring, dict(values=[1, 0, 2])),
            (self.ring, dict(values=[1, -1, 2])),
            (self.ring, dict(inks=["FFFFFF", "ffffff", "010203"])),
            (self.ring, dict(start=360)),
            (self.ring, dict(hole=81)),
        ):
            with self.subTest(f=f.__name__, overrides=overrides), self.assertRaises(ValueError):
                f(**overrides)
        self.assertEqual(len(self.slide.shapes), 0)

    def test_invalid_replacement_leaves_original_values_in_place(self):
        for obj, invalid in [(self.line(), [3, 5, 9]), (self.ring(), [3, -5, 9])]:
            original = obj.chart.series[0].values
            with self.assertRaises(ValueError):
                revise(obj, invalid)
            self.assertEqual(obj.chart.series[0].values, original)


if __name__ == "__main__":
    unittest.main()
