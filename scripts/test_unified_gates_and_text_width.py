import hashlib
import tempfile
import unittest
from pathlib import Path

from unified_gates import aggregate
from text_width import display_width


class UnifiedGateTests(unittest.TestCase):
    def test_all_bound_evidence_passes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "deck.pptx").write_bytes(b"pptx")
            (root / "render.png").write_bytes(b"render")
            manifest = {
                "schema": "slide-master/gates-v1",
                "subject": {"path": "deck.pptx", "sha256": hashlib.sha256(b"pptx").hexdigest()},
                "required_checks": ["structure", "render"],
                "checks": {
                    "structure": {"status": "pass", "evidence_path": "render.png", "evidence_sha256": hashlib.sha256(b"render").hexdigest()},
                    "render": {"status": "pass", "evidence_path": "render.png", "evidence_sha256": hashlib.sha256(b"render").hexdigest()}
                }
            }
            self.assertEqual(aggregate(manifest, root)["overall"], "pass")

    def test_missing_review_is_incomplete(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "deck.pptx").write_bytes(b"pptx")
            manifest = {
                "schema": "slide-master/gates-v1",
                "subject": {"path": "deck.pptx", "sha256": hashlib.sha256(b"pptx").hexdigest()},
                "required_checks": ["blind_review"],
                "checks": {}
            }
            result = aggregate(manifest, root)
            self.assertEqual(result["overall"], "incomplete")
            self.assertEqual(result["checks"]["blind_review"]["status"], "not_run")

    def test_stale_evidence_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "deck.pptx").write_bytes(b"pptx")
            (root / "report.json").write_text("{}")
            manifest = {
                "schema": "slide-master/gates-v1",
                "subject": {"path": "deck.pptx", "sha256": hashlib.sha256(b"pptx").hexdigest()},
                "required_checks": ["content"],
                "checks": {"content": {"status": "pass", "evidence_path": "report.json", "evidence_sha256": "0" * 64}}
            }
            self.assertEqual(aggregate(manifest, root)["overall"], "fail")


class TextWidthTests(unittest.TestCase):
    def test_ascii_and_cjk_widths(self):
        self.assertEqual(display_width("ABC"), 3)
        self.assertEqual(display_width("中文"), 4)
        self.assertEqual(display_width("A中B"), 4)

    def test_combining_mark_does_not_add_width(self):
        self.assertEqual(display_width("e\u0301"), 1)

    def test_ambiguous_width_is_configurable(self):
        self.assertEqual(display_width("·", ambiguous_width=1), 1)
        self.assertEqual(display_width("·", ambiguous_width=2), 2)


if __name__ == "__main__":
    unittest.main()
