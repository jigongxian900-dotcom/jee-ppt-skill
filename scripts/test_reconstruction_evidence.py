"""File-format fixtures only. These controls do not assess a real slide or user preference."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from PIL import Image
from pptx import Presentation

import reconstruction_evidence as proof
from image_first_gate import POLICY
from native_pptx import build as native
import test_workflow_gate
from visual_delivery import inspect
from whole_slide_gate import validate_production_source


class RebuildTests(unittest.TestCase):
    def write(self, name, data):
        path = self.root / name
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def file(self, name):
        return proof.record(self.root / name, self.root)

    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.source = self.write("copy.json", [{"id": "s1", "on_slide": ["Test", "3 km"]}])
        self.plan = dict(run_id="fixture", backend="fixture", source="copy.json", pages=[
            dict(slide_id="s1", request="raw.txt", raw="raw.png", plate_request="plate.txt", plate="plate.png")])
        self.inputs = self.write("inputs.json", self.plan)
        for key, text in (("raw", "Test 3 km"), ("plate", "Remove all letters")):
            (self.root / (key + ".txt")).write_text(text)
        for i, name in enumerate(["raw", "plate", "office-1"]):
            Image.new("RGB", (1200, 675), (i*40, i*10, i*20)).save(self.root / (name + ".png"))
        self.lock = proof.freeze(self.inputs)["lock"]
        self.deck = self.root / "office-final.pptx"
        self.edited = self.root / "edited.pptx"
        self.make_deck()
        (self.root / "office-1.png").touch()
        self.row = dict(slide_id="s1", render=self.file("office-1.png"),
                        changes=[dict(before="3", after="7")], background_has_no_old_ink=True,
                        plate_review="Fixture observation", aesthetic=dict(score=9.86, observation="Fixture"))
        self.check = dict(lock="inputs.lock.json", renderer="Fixture Office", editor="python-pptx",
                          author="writer", reviewer="reader", aesthetic_target=9.9, pages=[self.row])

    def make_deck(self, picture="plate.png", text="Test 3 km", identifier=None):
        prs = Presentation()
        prs.slide_width = 12192000
        prs.slide_height = 6858000
        prs.core_properties.identifier = identifier or self.lock["sha256"]
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        slide.shapes.add_picture(str(self.root / picture), 0, 0, prs.slide_width, prs.slide_height)
        text_frame = slide.shapes.add_textbox(300, 400, 3000000, 400000).text_frame
        text_frame.text = text
        prs.save(self.deck)
        text_frame.text = text.replace("3", "7")
        prs.save(self.edited)

    def manifest(self):
        self.check.update(pptx=self.file(self.deck), edited=self.file(self.edited))
        return self.write("check.json", self.check)

    def cli(self, command, file, expected):
        result = subprocess.run([sys.executable, "-B", str(Path(__file__).with_name("image_first_gate.py")),
                                 command, str(file)], capture_output=True, text=True)
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return json.loads(result.stdout)

    def test_no_rounding_no_owner_inference(self):
        report = self.cli("experiment", self.manifest(), 0)
        self.assertEqual(report["status"], "reconstruction_evidence_bound")
        self.assertFalse(report["aesthetic"]["target_met"])
        self.assertEqual(report["owner_approval"], "not_inferred")
        self.assertEqual(report["formal_delivery"], "not_inferred")

    def test_deck_score_never_assigned_to_individual_pages(self):
        self.check["aesthetic"] = dict(score=9.9, observation="Actual deck scope")
        self.row["aesthetic"].pop("score")
        result = proof.experiment(self.manifest())["aesthetic"]
        self.assertTrue(result["target_met"])
        self.assertIsNone(result["pages"][0]["score"])

    def test_cli_rejects_preview_or_missing_plate_without_writing(self):
        plan = self.write("preview.json", dict(self.plan, backend="HTML screenshot"))
        self.cli("freeze", plan, 2)
        (self.root / "plate.png").unlink()
        self.cli("freeze", self.write("preview.json", self.plan), 2)
        self.assertFalse(plan.with_suffix(".lock.json").exists())

    def test_lock_cannot_be_overwritten(self):
        self.cli("freeze", self.inputs, 2)
        self.assertEqual(self.lock, self.file("inputs.lock.json"))

    def test_replaced_raw_or_request_or_source_is_stale(self):
        for file in ("copy.json", "raw.txt", "raw.png", "plate.png", "plate.txt"):
            path = self.root / file
            saved = path.read_bytes()
            path.write_bytes(saved + b" ")
            with self.subTest(file=file), self.assertRaises(ValueError):
                proof.experiment(self.manifest())
            path.write_bytes(saved)

    def test_old_original_or_mismatched_source_before_freeze(self):
        os.utime(self.root / "raw.png", (1000, 1000))
        with self.assertRaisesRegex(ValueError, "newer"):
            proof.freeze(self.write("rerun.json", self.plan))
        self.write("copy.json", [{"id": "s1", "on_slide": ["Unknown"]}])
        with self.assertRaisesRegex(ValueError, "lacks source copy"):
            proof.snapshot(self.inputs)

    def test_early_native_build_and_different_lock_blocked(self):
        os.utime(self.deck, (1000, 1000))
        with self.assertRaisesRegex(ValueError, "after the lock"):
            proof.experiment(self.manifest())
        self.make_deck(identifier="unrelated build")
        with self.assertRaisesRegex(ValueError, "identifier"):
            proof.experiment(self.manifest())

    def test_render_from_a_previous_deck_blocked(self):
        os.utime(self.root / "office-1.png", (1000, 1000))
        with self.assertRaisesRegex(ValueError, "predates"):
            proof.experiment(self.manifest())

    def test_flat_image_and_token_overlay_blocked(self):
        self.make_deck(picture="raw.png")
        with self.assertRaisesRegex(ValueError, "pasted"):
            proof.experiment(self.manifest())
        self.make_deck(text="3 km")
        with self.assertRaisesRegex(ValueError, "missing editable"):
            proof.experiment(self.manifest())

    def test_no_op_edit_bad_plate_or_bad_rating_cannot_pass(self):
        for patch in ({"changes": []}, {"changes": [{"before": "3", "after": "5"}]},
                      {"plate_review": ""}, {"background_has_no_old_ink": False},
                      {"render": self.file("raw.png")}, {"aesthetic": {"score": True, "observation": "x"}},
                      {"aesthetic": {"score": 10, "observation": ""}}):
            self.check["pages"] = [dict(self.row, **patch)]
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                proof.experiment(self.manifest())

    def test_preview_directory_and_fake_reviewer_blocked(self):
        self.write("production.json", {"engineering_only": True})
        with self.assertRaisesRegex(ValueError, "Engineering-only"):
            proof.experiment(self.manifest())
        self.check["reviewer"] = " WRITER "
        with self.assertRaisesRegex(ValueError, "Independent"):
            proof.experiment(self.manifest())

    def test_malformed_deck_reports_blocked(self):
        self.deck.write_bytes(b"HTML preview")
        self.assertEqual(self.cli("experiment", self.manifest(), 2)["status"], "blocked")

    def project(self):
        doc = test_workflow_gate.WorkflowGateTests().base()
        doc.update(visual_route="whole_slide_v1", task_mode="standalone_module",
                   image_first_policy=POLICY, delivery_intent="editable_after_visual", reconstruction_lock=self.lock)
        doc["design"]["calibration"].update(profile="module", sample_count=1, sample_types=["representative"],
                                             samples_by_role={"representative": "s1"})
        image = self.file("raw.png")
        self.write("request.json", dict(prompt_sha256=self.file("raw.txt")["sha256"]))
        req = self.file("request.json")
        doc["editable_handoff"] = dict(approved=True, by="Owner", record_id="test-only",
            selected_visuals=[dict(slide_id="s1", image_sha256=image["sha256"])])
        page = doc["pages"][0]
        page.update(density=2, composition=dict.fromkeys(["focal_point", "alignment", "layers", "lettering"], "test"),
            selected_visual=dict(**image, kind="whole_slide", request_record=req,
            approved=dict(by="Owner", record_id="test-only", image_sha256=image["sha256"],
                          content_sha256=page["content_sha256"], design_version="d1"),
            generation=dict(medium="image_generation", canvas="whole_slide", backend="fixture",
                            request_sha256=req["sha256"], output_sha256=image["sha256"], raw_output=image)))
        data = dict(visual_route="whole_slide_v1", reconstruction_lock_sha256=self.lock["sha256"], pages=[{"id": "s1"}])
        src = self.write("source.json", data)
        doc["production_source_sha256"] = self.file(src)["sha256"]
        return doc, src

    def test_formal_source_does_not_downgrade_when_policy_deleted(self):
        doc, src = self.project()
        self.assertTrue(validate_production_source(src, self.write("project.json", doc)))
        doc.pop("image_first_policy")
        with self.assertRaisesRegex(ValueError, "image-first project"):
            validate_production_source(src, self.write("project.json", doc))

    def test_formal_native_writer_retains_lock(self):
        file = self.root / "native.pptx"
        native(dict(size=[1600, 900], reconstruction_lock_sha256=self.lock["sha256"],
                    pages=[dict(id="p", title="Test", components=[])]), file)
        self.assertEqual(Presentation(file).core_properties.identifier, self.lock["sha256"])

    def test_formal_delivery_checks_real_reconstruction(self):
        doc, src = self.project()
        project = self.write("project.json", doc)
        page_hash = self.file("office-1.png")["sha256"]
        common = dict(generation_id="g", source_sha256=self.file(src)["sha256"])
        status = "rendered_saved_reopened"
        self.write("production.json", dict(**common, office={"status": status},
                   final_pptx_sha256=self.file(self.deck)["sha256"], workflow_manifest_sha256=self.file(project)["sha256"]))
        common["pptx_sha256"] = self.file(self.deck)["sha256"]
        self.write("office-render.json", dict(**common, page_count=1, render_hashes={"1": page_hash}, status=status))
        evidence = dict(**common, reviewer="reader", pages=[dict(index=1, render_sha256=page_hash,
            unresolved_defects=[], **dict.fromkeys(["first_read", "supporting_evidence", "reference_fit",
            "visual_hierarchy", "legibility_and_collisions", "revision_decision"], "observed"))])
        def check():
            return inspect(self.root, self.write("evidence.json", evidence), current_source=src, current_workflow=project)
        self.assertEqual(check()["status"], "blocked")
        evidence["reconstruction_check"] = self.file(self.manifest())
        self.assertFalse(check()["reconstruction"]["aesthetic"]["target_met"])
        self.assertEqual(check()["status"], "blocked")
        self.row["aesthetic"]["score"] = 9.9
        evidence["reconstruction_check"] = self.file(self.manifest())
        self.assertEqual(check()["status"], "review_evidence_bound")
        self.edited.write_bytes(self.deck.read_bytes())
        self.assertEqual(check()["status"], "blocked")
