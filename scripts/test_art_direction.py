import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image
from pptx import Presentation

from art_direction import audit_plan, read_plan, read_visual_reference
from native_pptx import build


class PictureEdgeTests(unittest.TestCase):
    def test_measured_reference_is_bound_to_the_image_and_size(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            image = root / "chosen.png"
            measurement = root / "measurement.json"
            Image.new("RGB", (160, 90), "#17365d").save(image)
            ref = {"image": image.name, "measurement": measurement.name}
            report = {"ok": True, "slides": [{"file": image.name, "source_size": [160, 90]}]}
            measurement.write_text(json.dumps(report), encoding="utf-8")
            result = read_visual_reference(root, ref)
            self.assertEqual(result["image"], image.name)
            self.assertEqual(len(result["image_sha256"]), 64)
            report["slides"][0]["source_size"] = [90, 160]
            measurement.write_text(json.dumps(report), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "does not match"):
                read_visual_reference(root, ref)

    def test_exported_picture_has_to_meet_its_declared_canvas_edges(self):
        plan = {
            "schema": "slide-master/art-direction/1",
            "chapters": [{"identity": "Photography", "pages": ["cover"]}],
            "pages": {"cover": {"job": "Show hero", "focus": "photo", "objects": [
                {"id": "photo", "role": "picture", "bleed_edges": ["right", "bottom"]},
            ]}},
        }
        office = {"pages": [{"page_id": "cover", "top_level_overflow": []}]}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pic = root / "photo.png"
            Image.new("RGB", (110, 100), "#17365d").save(pic)
            prs = Presentation()
            slide = prs.slides.add_slide(prs.slide_layouts[6])
            slide.name = "cover"
            frame = slide.shapes.add_picture(str(pic), 0, 0, prs.slide_width, prs.slide_height)
            frame.name = "photo"
            output = root / "cover.pptx"
            prs.save(output)
            plan_path = root / "plan.json"
            plan_path.write_text(json.dumps(plan), encoding="utf8")
            checked = read_plan(plan_path, ["cover"])
            self.assertEqual(audit_plan(checked, output, office)["status"], "pass")
            frame.width -= 18 * 9525
            prs.save(output)
            result = audit_plan(checked, output, office)
            self.assertEqual(result["status"], "fail")
            self.assertEqual([item["item"] for item in result["findings"]], ["photo:bleed:right"])
            self.assertIn("18.00 px", result["findings"][0]["detail"])


class ChapterAnchorTests(unittest.TestCase):
    def test_saved_chapter_titles_keep_declared_position_and_typography(self):
        ids = ["one", "two", "three"]
        plan = {
            "schema": "slide-master/art-direction/1",
            "chapters": [{"identity": "Shared chapter titles", "pages": ids, "shared_anchors": ["title"]}],
            "pages": {
                page: {"job": "Read the title", "focus": "title", "objects": [{"id": "title", "role": "text"}]}
                for page in ids
            },
        }
        office = {"pages": [{"page_id": page, "top_level_overflow": []} for page in ids]}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plan_path = root / "direction.json"
            plan_path.write_text(json.dumps(plan), encoding="utf8")
            valid = read_plan(plan_path, ids)
            pages = [{"id": page, "components": [{"id": "body", "type": "primitives", "ops": [{
                "id": "title", "kind": "text", "text": page, "x": 70, "y": 80, "w": 740, "h": 67,
                "size": 38, "color": "#232323", "font": "Microsoft YaHei",
            }]}]} for page in ids]
            deck = {"size": [1600, 900], "pages": pages}
            good = root / "good.pptx"
            build(deck, good)
            self.assertEqual(audit_plan(valid, good, office)["status"], "pass")

            pages[1]["components"][0]["ops"][0]["x"] += 8
            pages[2]["components"][0]["ops"][0]["size"] = 32
            changed = root / "changed.pptx"
            build(deck, changed)
            result = audit_plan(valid, changed, office)
            self.assertEqual([(item["page_id"], item["item"]) for item in result["findings"]],
                             [("two", "chapter_anchor:title"), ("three", "chapter_anchor:title")])

            plan["chapters"][0]["shared_anchors"].append("absent")
            plan_path.write_text(json.dumps(plan), encoding="utf8")
            with self.assertRaisesRegex(ValueError, "declared on each page"):
                read_plan(plan_path, ids)


if __name__ == "__main__":
    unittest.main()
