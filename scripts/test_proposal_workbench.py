from hashlib import sha256
from io import BytesIO
from pathlib import Path
import json
import tempfile
import unittest
from zipfile import ZipFile

from proposal_workbench import inspect, read, update
from workbench_media import RenderedDeck, offline_presenter, pptx_with_notes


class WorkbenchTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.source = {"title": "证据顺序", "size": [1600, 900],
                       "pages": [{"id": "first", "title": "先看差额", "on_slide": "预算和实际"}]}
        (self.root / "source.json").write_text(json.dumps(self.source), encoding="utf-8")
        self.image = self.root / "page-01.svg"
        self.image.write_text('<svg xmlns="http://www.w3.org/2000/svg"><text>01</text></svg>', encoding="utf-8")
        self.deck = RenderedDeck(self.root)
        path = self.root / "manuscript.json"
        path.write_text(json.dumps(self.deck.draft("Reviewer")), encoding="utf-8")
        self.doc, self.rev = read(path)
        self.previews, _ = self.deck.previews()

    def test_text_and_picture_confirmations_invalidate_independently(self):
        commands = [
            {"action": "confirm_page", "id": "first"},
            {"action": "confirm_visual", "id": "first", "render_sha256": self.previews["first"]["sha256"]},
            {"action": "save", "id": "first",
             "fields": {"title": "先看差额", "body": "预算和实际", "notes": "先看差额来自哪里", "guide": "观察柱长"}},
        ]
        for action in commands:
            update(self.doc, action, self.previews)
        view = inspect(self.doc, self.rev, self.previews)
        self.assertEqual(view["pages"]["first"]["status"], "stale")
        self.assertEqual(view["visual"]["first"]["status"], "confirmed")
        self.image.write_text('<svg xmlns="http://www.w3.org/2000/svg"><text>02 • UPDATED</text></svg>', encoding="utf-8")
        new_previews, _ = self.deck.previews()
        self.assertEqual(inspect(self.doc, self.rev, new_previews)["visual"]["first"]["status"], "stale")
        with self.assertRaisesRegex(ValueError, "画面已换版"):
            update(self.doc, commands[1], new_previews)
        commands[-1]["fields"]["body"] = "目标和预测"
        update(self.doc, commands[-1], new_previews)
        self.assertEqual(inspect(self.doc, self.rev, new_previews)["visual"]["first"]["status"], "outdated")
        with self.assertRaisesRegex(ValueError, "同步上屏文案"):
            offline_presenter(self.deck, self.doc)

    def test_visual_notes_and_playback_steps_follow_the_render(self):
        selection = {"id": "first", "render_sha256": self.previews["first"]["sha256"],
                     "region": {"x": 0.2, "y": 0.3, "w": 0.25, "h": 0.4}, "text": "Focus here"}
        update(self.doc, {**selection, "action": "note_visual"}, self.previews)
        update(self.doc, {**selection, "action": "add_cue"}, self.previews)
        with self.assertRaisesRegex(ValueError, "画面批注"):
            update(self.doc, {**selection, "action": "confirm_visual"}, self.previews)
        self.assertIn(b"Focus here", offline_presenter(self.deck, self.doc))
        self.image.write_text('<svg xmlns="http://www.w3.org/2000/svg"><text>Revised</text></svg>', encoding="utf-8")
        self.assertNotIn(b"Focus here", offline_presenter(self.deck, self.doc))

    def test_use_office_only_when_the_manifest_matches_the_current_render(self):
        raster = self.root / "office-1.png"
        raster.write_bytes(b"Office render fixture")
        office = {"generation_id": "build-1", "page_count": 1, "pptx_sha256":"f"*64,
                  "render_hashes": {"1": sha256(raster.read_bytes()).hexdigest()}}
        (self.root / "office-render.json").write_text(json.dumps(office), encoding="utf-8")
        production = self.root / "production.json"
        production.write_text(json.dumps({"generation_id": "build-1", "final_pptx_sha256":"f"*64}), encoding="utf-8")
        self.assertEqual(self.deck.previews()[0]["first"]["kind"], "PowerPoint")
        production.write_text(json.dumps({"generation_id": "build-2", "office": "not-requested"}), encoding="utf-8")
        self.assertEqual(self.deck.previews()[0]["first"]["kind"], "HTML")

    def test_authored_stage_preserves_motion_and_rejects_a_wrong_slide_order(self):
        stage = self.root / "motion.html"
        markup = ('<body><nav data-sm-console-actions></nav><section data-sm-slide-id="first"></section>'
                  '<script>window.slideMasterPresenter = {step:()=>revealChart()}</script></body>')
        stage.write_text(markup, encoding="utf-8")
        bundled = offline_presenter(self.deck, self.doc, stage)
        self.assertIn(b"revealChart", bundled)
        self.assertIn(b"sm-console-config", bundled)
        stage.write_text(markup.replace('"first"', '"other"'), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "页 ID"):
            offline_presenter(self.deck, self.doc, stage)

    def test_notes_export_edits_existing_notes_or_adds_a_missing_part(self):
        from pptx import Presentation

        self.doc["chapters"][0]["pages"][0].update(notes="Verbatim script", guide="Point to the bar")
        file = self.root / "office-final.pptx"
        for has_notes in (True, False):
            with self.subTest(existing_notes=has_notes):
                deck = Presentation()
                slide = deck.slides.add_slide(deck.slide_layouts[6])
                slide.name = "first"
                if has_notes:
                    slide.notes_slide.notes_text_frame.text = "Original notes"
                deck.save(file)
                digest = sha256(file.read_bytes()).hexdigest()
                manifest = {"generation_id": "build", "page_count": 1, "pptx_sha256": digest}
                (self.root / "office-render.json").write_text(json.dumps(manifest), encoding="utf-8")
                (self.root / "production.json").write_text(
                    json.dumps({"generation_id": "build", "final_pptx_sha256": digest}), encoding="utf-8")
                exported = pptx_with_notes(self.deck, self.doc)
                text = Presentation(BytesIO(exported)).slides[0].notes_slide.notes_text_frame.text
                self.assertIn("Verbatim script", text)
                self.assertIn("Point to the bar", text)
                self.assertEqual(sha256(file.read_bytes()).hexdigest(), digest)
                if has_notes:
                    with ZipFile(file) as original, ZipFile(BytesIO(exported)) as modified:
                        self.assertEqual(original.read("ppt/slides/slide1.xml"), modified.read("ppt/slides/slide1.xml"))
