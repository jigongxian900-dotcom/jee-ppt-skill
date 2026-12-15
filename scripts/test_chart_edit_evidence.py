"""File-format controls. The colored blocks used by these tests are NOT generation receipts."""
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE as Chart
from pptx.oxml.ns import qn
from pptx.util import Pt

import reconstruction_evidence as proof
import test_reconstruction_evidence as base


def data(points):
    d = CategoryChartData()
    d.categories = ["West", "East"]
    d.add_series("Volume", points)
    return d


def add_column(prs, kind):
    frame = prs.slides[0].shapes.add_chart(kind, Pt(80), Pt(140), Pt(640), Pt(320), data([12, 24]))
    chart = frame.chart
    chart.has_legend = False
    chart.value_axis.minimum_scale = 0
    chart.value_axis.maximum_scale = 30
    chart.value_axis.visible = False
    chart.category_axis.visible = False
    chart.value_axis.has_major_gridlines = False
    chart.plots[0].gap_width = 80
    for i, color in enumerate(["186656", "C87228"]):
        fill = chart.series[0].points[i].format.fill
        fill.solid()
        fill.fore_color.rgb = RGBColor.from_string(color)
    return frame


class ChartEditTests(unittest.TestCase):
    def setUp(self):
        self.fixture = base.RebuildTests()
        self.addCleanup(self.fixture.doCleanups)
        self.fixture.setUp()
        self.f = f = self.fixture
        self.root = f.root
        self.original = self.root / "office-1.png"
        self.edited = self.root / "revised.png"
        f.row["chart_edits_required"] = True
        self.make()

    def make(self, kind=Chart.BAR_CLUSTERED):
        f = self.f
        f.make_deck()
        a = Presentation(f.deck)
        add_column(a, kind)
        a.save(f.deck)
        b = Presentation(f.deck)
        b.slides[0].shapes[1].text = "Test 7 km"
        b.slides[0].shapes[-1].chart.replace_data(data([18, 24]))
        b.save(f.edited)
        self.draw(kind)

    def draw(self, kind=Chart.BAR_CLUSTERED, values=(18, 24)):
        for i, path in enumerate((self.original, self.edited)):
            image = Image.new("RGB", (1200, 675), "white")
            d = ImageDraw.Draw(image)
            d.text((30, 52), ["Test 3 km", "Test 7 km"][i], fill="black")
            for j, v in enumerate(((12, 24), values)[i]):
                if kind == Chart.BAR_CLUSTERED:
                    top = 420 - 180 * j
                    box = (130, top, 130 + 24 * v - 1, top + 60)
                else:
                    start = 190 + j * 380
                    box = (start, 540 - 12 * v, start + 90, 539)
                d.rectangle(box, fill=["#186656", "#C87228"][j])
            image.save(path)

    def manifest(self):
        self.f.row.update(render=self.f.file(self.original), edited_render=self.f.file(self.edited))
        return self.f.manifest()

    def test_bar_and_column_from_cli(self):
        event = self.f.cli("experiment", self.manifest(), 0)["chart_edits"][0]
        self.assertEqual(event["changes"], [{"category": "West", "before": 12, "after": 18,
                                            "before_px": 288, "after_px": 432}])
        self.assertNotEqual(event["before"]["workbook_sha256"], event["after"]["workbook_sha256"])
        self.make(Chart.COLUMN_CLUSTERED)
        event = self.f.cli("experiment", self.manifest(), 0)["chart_edits"][0]
        self.assertEqual(event["kind"], "column")
        self.assertEqual(event["changes"][0]["after_px"], 216)

    def test_changed_text_alone_cannot_count_as_changed_bars(self):
        self.draw(values=(12, 24))
        self.assertIn("lengths", self.f.cli("experiment", self.manifest(), 2)["error"])
        self.draw(values=(24, 18))
        with self.assertRaisesRegex(ValueError, "lengths"):
            proof.experiment(self.manifest())

    def test_units_and_categories_on_separate_native_labels(self):
        from chart_edit_evidence import direct_labels
        rows = ["9—10 时 12 件", "10—11 时 24 件"]
        events = [dict(before=dict(categories=["9—10 时", "10—11 时"], values=[12, 24]),
                       after=dict(values=[18, 24]))]
        direct_labels(rows, rows, {3: "9—10时", 4: "18件", 5: "10—11时24件"}, events)
        self.assertTrue(events[0]["direct_labels_matched"])
        with self.assertRaisesRegex(ValueError, "stale"):
            direct_labels(rows, rows, {3: "9—10时12件10—11时24件"}, events)
        wrong = ["9—10 时 13 件", rows[1]]
        with self.assertRaisesRegex(ValueError, "frozen"):
            direct_labels(wrong, wrong, {3: "9—10时18件10—11时24件"}, events)

    def test_deleted_chart_or_render(self):
        self.manifest()
        self.f.row.pop("edited_render")
        self.f.cli("experiment", self.f.manifest(), 2)
        self.f.make_deck()
        self.draw()
        with self.assertRaisesRegex(ValueError, "no verified"):
            proof.experiment(self.manifest())

    def test_stale_or_duplicate_render(self):
        self.edited.write_bytes(self.original.read_bytes())
        with self.assertRaisesRegex(ValueError, "repeats"):
            proof.experiment(self.manifest())
        self.draw()
        os.utime(self.edited, (1000, 1000))
        with self.assertRaisesRegex(ValueError, "predates"):
            proof.experiment(self.manifest())

    def test_no_update_to_either_cache_or_workbook(self):
        for role in ("book", "cache", "category", "no_change"):
            with self.subTest(role=role):
                self.make()
                p = Presentation(self.f.edited)
                chart = p.slides[0].shapes[-1].chart
                if role == "book":
                    old = Presentation(self.f.deck).slides[0].shapes[-1].chart
                    chart.part.chart_workbook.xlsx_part._blob = old.part.chart_workbook.xlsx_part.blob
                elif role == "no_change":
                    chart.replace_data(data([12, 24]))
                else:
                    tag = "c:numCache" if role == "cache" else "c:strCache"
                    target = chart.series[0]._element.find(".//" + qn("c:val" if role == "cache" else "c:cat"))
                    target.find(".//" + qn(tag) + "//" + qn("c:v")).text = "12"
                p.save(self.f.edited)
                self.draw()
                with self.assertRaisesRegex(ValueError, "cache differs|no verified"):
                    proof.experiment(self.manifest())

    @unittest.skipUnless(os.environ.get("JEE_SOFFICE"), "Set JEE_SOFFICE for the real dual export test")
    def test_impress_export_and_reopen(self):
        import pypdfium2 as pdfium

        for kind in (Chart.BAR_CLUSTERED, Chart.COLUMN_CLUSTERED):
            with self.subTest(kind=kind):
                self.make(kind)
                self.f.check["renderer"] = "LibreOffice Impress + PDFium"
                dest_dir = self.root / kind.name
                dest_dir.mkdir()
                with TemporaryDirectory() as profile:
                    subprocess.run([os.environ["JEE_SOFFICE"],
                                    "-env:UserInstallation=" + Path(profile).resolve().as_uri(),
                                    "--headless", "--convert-to", "pdf", "--outdir", str(dest_dir),
                                    str(self.f.deck), str(self.f.edited)], check=True, timeout=100)
                for source, dest in [(self.f.deck, self.original), (self.f.edited, self.edited)]:
                    with pdfium.PdfDocument(dest_dir / source.with_suffix(".pdf").name) as pdf:
                        page = pdf[0]
                        bitmap = page.render(scale=1.8)
                        bitmap.to_pil().save(dest)
                        page.close()
                evidence = self.f.cli("experiment", self.manifest(), 0)["chart_edits"]
                self.assertEqual(evidence[0]["changes"][0]["after"], 18)
                print(json.dumps({"renderer": "LibreOffice Impress + PDFium", "fixture": True,
                                  "chart_edits": evidence}))


if __name__ == "__main__":
    unittest.main()
