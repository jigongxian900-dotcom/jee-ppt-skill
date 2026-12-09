import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from visual_intake import bootstrap, main
from visual_intake_gate import intake_errors
from workflow_gate import validate


class VisualIntakeTests(unittest.TestCase):
    def setUp(self):
        t = TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = Path(t.name)
        self.frozen = self.root / "frozen.json"
        self.frozen.write_text(json.dumps({
          "schema": "slide-master/project-v1", "owner": "owner", "task_mode": "standalone_module",
          "snapshot": {"chapters": []}, "pages": [{"slide_id": "1", "content_sha256": "h"}],
          "chapter_records": {"1": {}}, "content": {"sha256": "h"}
        }), encoding="utf-8")
        self.ref = self.root / "ref.png"
        self.ref.write_bytes(b"fixture reference")

    def open(self, mode="explore", ref=None):
        with patch("visual_intake.validate", return_value={"status": "pass"}):
            return bootstrap(self.frozen, root=self.root, author="author", style_mode=mode, reference=ref)

    def test_enable_real_review_without_faking_approval(self):
        doc = self.open()
        self.assertEqual(doc["first_draft_review_policy"], "actual_render_v1")
        self.assertNotIn("design", doc)
        self.assertNotIn("production", doc)
        self.assertNotIn("owner_approval", doc["pages"][0])
        self.assertEqual(intake_errors(doc, "content", self.root), [])
        result = validate(doc, "design", self.root)
        self.assertIn("visual_directions_not_reviewed", {r["code"] for r in result["errors"]})
        self.assertIn("approval_missing", {r["code"] for r in result["errors"]})

    def test_ref_replaced_cannot_continue(self):
        doc = self.open("fixed", self.ref)
        self.assertEqual(intake_errors(doc, "design", self.root), [])
        self.ref.write_bytes(b"different")
        self.assertEqual(intake_errors(doc, "design", self.root)[0]["code"], "visual_intake_reference_stale")

    def test_frozen_changed_or_policy_removed(self):
        doc = self.open()
        self.frozen.write_text("changed", encoding="utf-8")
        self.assertIn("visual_intake_source_stale", {e["code"] for e in intake_errors(doc, "content", self.root)})
        del doc["first_draft_review_policy"]
        self.assertEqual(intake_errors(doc, "design", self.root)[0]["code"], "visual_intake_policy")

    def test_requires_real_validated_freeze(self):
        with self.assertRaisesRegex(ValueError, "invalid"):
            bootstrap(self.frozen, root=self.root, author="author", style_mode="explore")

    def test_cli_disallows_overwriting_existing_project(self):
        out = self.root / "project.json"
        out.write_text("untouched")
        with patch("visual_intake.validate", return_value={"status": "pass"}):
            with self.assertRaises(SystemExit):
                main([str(self.frozen), "--author", "author", "--style-mode", "explore", "--out", str(out)])
        self.assertEqual(out.read_text(), "untouched")
