"""Behavioral evidence tests, using labelled synthetic byte artifacts only."""
import copy
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from delivery_check import check_delivery, snapshot, sha, validate, main


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        for name in ("source.json", "deck.pptx", "page01.png", "checker.py"):
            (self.root / name).write_text("SYNTHETIC TEST ARTIFACT: " + name, encoding="utf-8")
        self.plan = {
            "schema": "slide-master/delivery-v1",
            "files": {
                "source": {"path": "source.json", "role": "source"},
                "deck": {"path": "deck.pptx", "role": "deliverable"},
                "render": {"path": "page01.png", "role": "render"},
                "checker": {"path": "checker.py", "role": "checker"}},
            "required_checks": ["data", "rendering", "visual"],
            "checks": {
                "data": {"kind": "report", "report": "data.json",
                         "bind": {"source": "hashes.source", "deck": "hashes.deck", "checker": "hashes.checker"}},
                "rendering": {"kind": "report", "report": "rendering.json",
                              "bind": {"deck": "hashes.deck", "render": "hashes.render"}},
                "visual": {"kind": "review", "report": "visual.json", "bind": {"render": "hashes.render"}}}}
        self.write("plan.json", self.plan)
        snapshot(self.root / "plan.json", self.root / "manifest.json")
        hashes = {k: sha(self.root / x["path"]) for k, x in self.plan["files"].items()}
        for name in ("data", "rendering", "visual"):
            self.write(name + ".json", {"schema": "slide-master/review-v1", "status": "pass",
                "hashes": hashes, "method": "synthetic test only", "summary": "not a real visual review",
                "reviewer": "unittest fixture"})

    def tearDown(self):
        self.temp.cleanup()

    def write(self, name, value):
        (self.root / name).write_text(json.dumps(value), encoding="utf-8")

    def result(self):
        return check_delivery(self.root / "manifest.json")

    def test_current_bound_reports_pass(self):
        self.assertTrue(self.result()["ready"])

    def test_changed_deliverable_fails(self):
        (self.root / "deck.pptx").write_text("Changed")
        self.assertEqual(self.result()["status"], "fail")

    def test_changed_source_fails(self):
        (self.root / "source.json").write_text("Changed")
        self.assertEqual(self.result()["status"], "fail")

    def test_changed_checker_fails(self):
        (self.root / "checker.py").write_text("Changed")
        self.assertEqual(self.result()["status"], "fail")

    def test_missing_report_is_not_run(self):
        (self.root / "visual.json").unlink()
        self.assertEqual(self.result()["status"], "not_run")

    def test_not_run_cannot_turn_green(self):
        r = json.loads((self.root / "data.json").read_text())
        r["status"] = "not_run"
        self.write("data.json", r)
        self.assertFalse(self.result()["ready"])

    def test_stale_receipt_cannot_be_rebound_by_new_snapshot(self):
        (self.root / "source.json").write_text("New source")
        snapshot(self.root / "plan.json", self.root / "new-manifest.json")
        self.assertEqual(check_delivery(self.root / "new-manifest.json")["status"], "fail")

    def test_string_true_is_not_a_boolean_pass(self):
        self.write("data.json", {"passed": "true"})
        self.assertEqual(self.result()["status"], "fail")

    def test_conflicting_status_fields_fail(self):
        r = json.loads((self.root / "data.json").read_text())
        r["passed"] = False
        self.write("data.json", r)
        self.assertEqual(self.result()["status"], "fail")

    def test_malformed_manifest_with_output_returns_json_failure(self):
        self.write("invalid.json", [])
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = main(["check", str(self.root / "invalid.json"), "--out", str(self.root / "result.json")])
        self.assertEqual(code, 2)
        self.assertEqual(json.loads(out.getvalue())["status"], "fail")
        self.assertFalse(json.loads((self.root / "result.json").read_text())["ready"])

    def assert_cli_replaces_success_with_failure(self):
        self.write("cached-result.json", {"status": "pass", "ready": True})
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = main(["check", str(self.root / "manifest.json"), "--out", str(self.root / "cached-result.json")])
        self.assertEqual(code, 2)
        self.assertEqual(json.loads(output.getvalue())["status"], "fail")
        self.assertFalse(json.loads((self.root / "cached-result.json").read_text())["ready"])

    def test_nonobject_review_replaces_previous_success(self):
        self.write("visual.json", [])
        self.assert_cli_replaces_success_with_failure()

    def test_numeric_hash_is_rejected_and_replaces_previous_success(self):
        p = json.loads((self.root / "manifest.json").read_text())
        p["files"]["deck"]["sha256"] = int("1" * 64)
        self.write("manifest.json", p)
        self.assert_cli_replaces_success_with_failure()

    def test_undefined_required_check_is_not_run(self):
        p = json.loads((self.root / "manifest.json").read_text())
        p["required_checks"].append("office_edit")
        self.write("manifest.json", p)
        self.assertEqual(self.result()["status"], "not_run")

    def test_unchecked_deliverable_fails(self):
        p = json.loads((self.root / "manifest.json").read_text())
        (self.root / "extra.pdf").write_text("not reviewed")
        p["files"]["extra"] = {"path": "extra.pdf", "role": "deliverable", "sha256": sha(self.root / "extra.pdf")}
        self.write("manifest.json", p)
        self.assertEqual(self.result()["status"], "fail")

    def test_review_without_image_binding_is_rejected(self):
        p = copy.deepcopy(self.plan)
        p["checks"]["visual"]["bind"] = {"deck": "hashes.deck"}
        with self.assertRaises(ValueError):
            validate(p, False)

    def test_blank_review_is_not_evidence(self):
        r = json.loads((self.root / "visual.json").read_text())
        r["summary"] = " "
        self.write("visual.json", r)
        self.assertEqual(self.result()["status"], "fail")

    def test_unaffected_page_review_can_be_reused(self):
        old_review = (self.root / "visual.json").read_bytes()
        (self.root / "source.json").write_text("Updated deck source")
        (self.root / "deck.pptx").write_text("Updated deck with same page01 render")
        snapshot(self.root / "plan.json", self.root / "next.json")
        hashes = {k: sha(self.root / x["path"]) for k, x in self.plan["files"].items()}
        for name in ("data", "rendering"):
            self.write(name + ".json", {"status": "pass", "hashes": hashes})
        self.assertEqual(check_delivery(self.root / "next.json")["status"], "pass")
        self.assertEqual((self.root / "visual.json").read_bytes(), old_review)

    def test_freeze_is_never_approval(self):
        r = snapshot(self.root / "plan.json", self.root / "fresh.json")
        self.assertEqual(r["status"], "not_run")
        self.assertFalse(r["ready"])

    def test_snapshot_is_not_overwritten(self):
        with self.assertRaises(ValueError):
            snapshot(self.root / "plan.json", self.root / "manifest.json")


if __name__ == "__main__":
    unittest.main()
