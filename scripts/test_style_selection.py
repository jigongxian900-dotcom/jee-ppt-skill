"""Exercise preview checking, explicit choice, and stale-artifact recovery."""
import hashlib
from io import BytesIO
import json
import struct
import subprocess
import sys
import unittest
import zlib
from PIL import Image, PngImagePlugin
from pathlib import Path
from tempfile import TemporaryDirectory

from workflow_gate import validate

CLI = Path(__file__).with_name("workflow_gate.py")


def png(width, channel):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, 1, 8, 0, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"\x00" + bytes([channel]) * width)) + chunk(b"IEND", b""))


class TestStyleSelection(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.source = self.record("source.json", b'{"authoritative_numbers":[12,15]}')
        self.candidates = [
            {"id": name, "layout": f"composition {name}", "reading_entry": f"evidence {name}",
             "source_sha256": self.source["sha256"], "render": self.record(f"{name}.png", png(2, index))}
            for index, name in enumerate("ABC")
        ]
        self.manifest = {"source": self.source, "candidates": self.candidates, "owner": "reader", "choice": None}

    def record(self, name, payload):
        (self.root / name).write_bytes(payload)
        return {"path": name, "sha256": hashlib.sha256(payload).hexdigest()}

    def run_gate(self, phase, expected=0):
        path = self.root / "selection.json"
        path.write_text(json.dumps(self.manifest), encoding="utf-8")
        result = subprocess.run([sys.executable, str(CLI), str(path), "--phase", phase], capture_output=True, text=True)
        self.assertEqual(result.returncode, expected, result.stderr or result.stdout)
        return {item["code"] for item in json.loads(result.stdout)["errors"]}

    def approve(self):
        self.manifest["choice"] = {"approved_by": "reader", "record_id": "actual-selection",
                                   "candidate_id": "C", "source_sha256": self.source["sha256"],
                                   "render_sha256": self.candidates[2]["render"]["sha256"]}

    def test_preview_waits_for_choice_and_resumes(self):
        self.run_gate("style-preview")
        self.assertIn("style_choice_pending", self.run_gate("style-choice", 2))
        self.approve()
        self.run_gate("style-choice")

    def test_source_and_selection_invalidated_by_changes(self):
        self.approve()
        self.record("source.json", b'{"authoritative_numbers":[12,16]}')
        self.assertIn("style_artifact_stale", self.run_gate("style-choice", 2))
        self.record("source.json", b'{"authoritative_numbers":[12,15]}')
        self.candidates[2]["render"] = self.record("C.png", png(2, 42))
        self.assertIn("style_choice_stale", self.run_gate("style-choice", 2))

    def test_same_file_and_size_mismatch_detected(self):
        self.candidates[1]["render"] = self.candidates[0]["render"]
        self.candidates[2]["render"] = self.record("C.png", png(3, 2))
        self.assertEqual(self.run_gate("style-preview", 2), {"style_render_size", "style_duplicate_render"})

    def test_same_picture_in_two_png_encodings(self):
        with Image.open(self.root / "A.png") as image:
            encoded = BytesIO()
            info = PngImagePlugin.PngInfo()
            info.add_text("title", "alternate export with the same visible page")
            image.convert("RGBA").save(encoded, format="PNG", pnginfo=info)
        duplicate = self.record("B.png", encoded.getvalue())
        self.assertNotEqual(duplicate["sha256"], self.candidates[0]["render"]["sha256"])
        self.candidates[1]["render"] = duplicate
        self.assertEqual(self.run_gate("style-preview", 2), {"style_duplicate_render"})

    def test_truncated_preview_cannot_be_selected(self):
        header = png(2, 12)[:24]
        self.candidates[0]["render"] = self.record("A.png", header)
        self.assertEqual(self.run_gate("style-preview", 2), {"style_invalid_png"})

    def test_rejects_paths_outside_project_and_candidate_count(self):
        self.source["path"] = str(self.root.parent / "parent.json")
        self.candidates.pop()
        self.assertEqual(self.run_gate("style-preview", 2), {"style_artifact_unreadable", "style_candidate_count"})

    def test_integrated_production_and_legacy_flow(self):
        source = {"schema": "slide-master/project-v1", "task_mode": "inherited_module", "owner": "reader",
                  "design": {"version": "v1", "visual_family_id": "ink"},
                  "parent": {"project_id": "base", "content_freeze_id": "f", "design_version": "v1"},
                  "pages": [{"slide_id": "P01", "content_sha256": "source", "design_version": "v1",
                             "visual_family_id": "ink"}]}
        self.assertEqual(validate(source, "production", self.root)["status"], "pass")
        source["design"]["style_selection"] = self.manifest
        self.assertIn("style_choice_pending", {item["code"] for item in validate(source, "production", self.root)["errors"]})
        self.approve()
        self.assertEqual(validate(source, "production", self.root)["status"], "pass")
        source["pages"][0]["content_sha256"] = "revised-working-source"
        self.assertEqual(validate(source, "production", self.root)["status"], "pass")

    def test_overview_reference_is_measured_on_the_chosen_16_by_9_board(self):
        self.manifest["overview_pages"] = ["opening", "evidence", "method", "process", "action", "close"]
        self.assertIn("style_overview_ratio", self.run_gate("style-preview", 2))
        for candidate, color in zip(self.candidates, ("#992335", "#256649", "#245584")):
            board = BytesIO()
            Image.new("RGB", (160, 90), color).save(board, format="PNG")
            candidate["render"] = self.record(f'{candidate["id"]}.png', board.getvalue())
        self.run_gate("style-preview")
        self.approve()
        self.assertIn("style_artifact_missing", self.run_gate("style-choice", 2))

        with Image.open(self.root / "C.png") as board:
            crop = BytesIO()
            board.crop((55, 45, 105, 73)).save(crop, format="PNG")
        anchor = self.record("reference.png", crop.getvalue())
        anchor["crop"] = [55, 45, 50, 28]
        self.manifest["choice"]["reference"] = anchor
        self.run_gate("style-choice")
        anchor["crop"][0] = 120
        self.assertIn("style_reference_crop", self.run_gate("style-choice", 2))

        with Image.open(self.root / "A.png") as other_candidate:
            crop = BytesIO()
            other_candidate.crop((55, 45, 105, 73)).save(crop, format="PNG")
        self.manifest["choice"]["reference"] = {
            **self.record("reference.png", crop.getvalue()), "crop": [55, 45, 50, 28],
        }
        self.assertIn("style_reference_crop", self.run_gate("style-choice", 2))
        self.manifest["overview_pages"].append("opening")
        self.assertIn("style_overview_pages", self.run_gate("style-preview", 2))


if __name__ == "__main__":
    unittest.main()
