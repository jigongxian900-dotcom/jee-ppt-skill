import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE
from pptx.util import Inches

from makeover_inventory import compare_charts, inventory


class MakeoverInventoryTests(unittest.TestCase):
    def make_deck(self, path, value, left):
        deck = Presentation()
        slide = deck.slides.add_slide(deck.slide_layouts[6])
        slide.name = "phase"
        box = slide.shapes.add_textbox(Inches(1), Inches(1), Inches(5), Inches(1))
        box.text = "阶段复盘"
        slide.notes_slide.notes_text_frame.text = "讲究先读图，再读差额。"
        data = CategoryChartData()
        data.categories = ["准备", "交付"]
        data.add_series("实际", [12, value])
        slide.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(left),
                               Inches(3), Inches(4), Inches(2), data)
        deck.save(path)

    def test_inventory_keeps_notes_layouts_and_chart_data(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name, value, left in (("old", 24, 1), ("reflow", 24, 3), ("changed", 25, 3)):
                self.make_deck(root/f"{name}.pptx", value, left)
            old, reflow, changed = (inventory(root/f"{name}.pptx") for name in ("old", "reflow", "changed"))
            self.assertIn("讲究先读图，再读差额。", old["slides"][0]["notes"])
            self.assertTrue(old["masters_and_layouts"])
            self.assertEqual(compare_charts(old,reflow)["status"], "pass")
            self.assertEqual(compare_charts(old,changed)["status"], "review")

    def test_reads_empty_powerpoint_template_with_reusable_layouts(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            draft = root/"empty.pptx"
            template = root/"theme.potx"
            Presentation().save(draft)
            with ZipFile(draft) as original, ZipFile(template, "w") as converted:
                for name in original.namelist():
                    content = original.read(name)
                    if name == "[Content_Types].xml":
                        content = content.replace(b"presentation.main+xml", b"template.main+xml")
                    converted.writestr(name, content)
            report = inventory(template)
            self.assertEqual(report["slides"], [])
            self.assertTrue(report["masters_and_layouts"])

    def test_cli_identifies_a_missing_or_changed_native_table(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source, reflow, changed, missing = [root / f"{name}.pptx" for name in ("old", "reflow", "changed", "missing")]
            self.make_deck(missing, 24, 1)
            deck = Presentation(missing)
            slide = deck.slides[0]
            shape = slide.shapes.add_table(2, 2, Inches(1), Inches(1), Inches(6), Inches(1))
            shape.name = "monthly-targets"
            table = shape.table
            table.cell(0, 0).merge(table.cell(0, 1))
            table.cell(0, 0).text = "目标件数"
            table.cell(1, 0).text = "北部"
            table.cell(1, 1).text = "152"
            deck.save(source)
            shape.left = Inches(2)
            table.columns[0].width = Inches(1.5)
            deck.save(reflow)
            table.cell(1, 1).text = "153"
            deck.save(changed)

            output = root / "inventory.json"
            command = [sys.executable, str(Path(__file__).with_name("makeover_inventory.py")),
                       str(source), "--out", str(output), "--compare"]
            for path, code in ((reflow, 0), (changed, 2), (missing, 2)):
                with self.subTest(path=path.name):
                    result = subprocess.run([*command, str(path)], capture_output=True, text=True)
                    self.assertEqual(result.returncode, code, result.stderr)
                    report = json.loads(output.read_text(encoding="utf-8"))
                    cells = next(obj["table"] for obj in report["slides"][0]["objects"] if "table" in obj)
                    self.assertEqual(cells[0][0]["columns"], 2)
                    self.assertEqual(cells[1][1]["text"], "152")
                    self.assertEqual(report["chart_comparison"]["status"], "pass")
                    self.assertEqual(report["table_comparison"]["status"], "review" if code else "pass")
                    if code:
                        self.assertEqual(report["table_comparison"]["findings"][0]["shape"], "monthly-targets")


if __name__ == "__main__":
    unittest.main()
