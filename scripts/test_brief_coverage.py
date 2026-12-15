"""Exercise the original task, manuscript and pre-build lock together."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from brief_coverage import matches
import test_reconstruction_evidence as rebuild


class CoverageTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.source = self.root / "source.txt"
        self.source.write_text("冷库预约，仅含白班。不能证明夜班有余量。再测两周。交两页。", encoding="utf-8")
        self.rules = dict(source_sha256=sha256(self.source.read_bytes()).hexdigest(),
            order=["a", "b"], items=[
                dict(kind="subject", quote="冷库预约，", pages=["a"], terms=["冷库预约"]),
                dict(kind="premise", quote="仅含白班。", pages=["a"], terms=[["仅含白班", "只统计白班"]]),
                dict(kind="boundary", quote="不能证明夜班有余量。", pages=["a"], terms=["不能证明夜班有余量"]),
                dict(kind="test", quote="再测两周。", pages=["b"], terms=["再测两周"]),
                dict(kind="production", quote="交两页。", reason="另核页数")])
        self.pages = [dict(id="a", on_slide=["冷库预约", "只统计白班", "不能证明夜班有余量"]),
                      dict(id="b", on_slide=["再测两周"])]

    def probe(self, expected):
        rules = self.root / "rules.json"
        copy = self.root / "copy.json"
        rules.write_text(json.dumps(self.rules), encoding="utf-8")
        copy.write_text(json.dumps({"pages": self.pages}), encoding="utf-8")
        cmd = [sys.executable, "-B", str(Path(__file__).with_name("image_first_gate.py")),
               "coverage", str(rules), "--source", str(self.source), "--briefs", str(copy)]
        result = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(result.returncode, expected, result.stderr + result.stdout)
        return json.loads(result.stdout)

    def test_complete_or_rephrased_copy(self):
        report = self.probe(0)
        self.assertEqual(report["status"], "coverage_bound")
        self.assertEqual(report["checked"][1]["lines"], [2])
        self.assertEqual(report["off_screen_items"], [5])
        self.assertTrue(matches("两周，12 台", "12 台"))
        for text in ("112 台", "12.5 台", "−12 台", "3.12 台"):
            self.assertFalse(matches(text, "12"), text)

    def test_hidden_qualifier_lost_negation_and_displaced_decision(self):
        self.pages[0].update(on_slide=["预约", "证明夜班有余量", "再测两周"],
                             notes="冷库预约，只统计白班。不能证明夜班有余量。")
        self.pages[1]["on_slide"] = ["另查晚班排班"]
        missing = self.probe(2)["missing"]
        self.assertEqual([r["kind"] for r in missing], ["subject", "premise", "boundary", "test"])
        self.assertEqual(missing[-1]["found_elsewhere"], [["a", 3]])

    def test_deleted_clause_or_stale_original_fails(self):
        self.rules["items"].pop(2)
        self.assertIn("omitted", self.probe(2)["error"])
        self.source.write_text("另一项任务", encoding="utf-8")
        self.assertIn("Source changed", self.probe(2)["error"])

    def test_order_and_offscreen_reason(self):
        self.pages.reverse()
        self.assertIn("order", self.probe(2)["error"])
        self.pages.reverse()
        self.rules["items"][-1].pop("reason")
        self.assertIn("off-screen", self.probe(2)["error"])

    def test_real_freeze_blocks_omissions_and_seals_inventory(self):
        t = rebuild.RebuildTests()
        self.addCleanup(t.doCleanups)
        t.setUp()
        source = t.root / "task.txt"
        source.write_text("Show distance.", encoding="utf-8")
        terms = ["12 km"]
        rules = dict(source_sha256=sha256(source.read_bytes()).hexdigest(), order=["s1"],
                     items=[dict(kind="fact", quote="Show distance.", pages=["s1"], terms=terms)])
        plan = dict(t.plan, coverage={"task": "task.txt", "requirements": "rules.json"})
        manifest = t.write("mapped.json", plan)
        t.write("rules.json", rules)
        self.assertIn("Uncovered", t.cli("freeze", manifest, 2)["error"])
        self.assertFalse((t.root / "mapped.lock.json").exists())
        terms[0] = "3 km"
        t.write("rules.json", rules)
        t.lock = t.cli("freeze", manifest, 0)["lock"]
        t.check["lock"] = "mapped.lock.json"
        t.make_deck()
        (t.root / "office-1.png").touch()
        self.assertEqual(t.cli("experiment", t.manifest(), 0)["source_coverage"]["checked"], 1)
        rules["items"][0]["kind"] = "premise"
        t.write("rules.json", rules)
        self.assertIn("changed since freeze", t.cli("experiment", t.manifest(), 2)["error"])


if __name__ == "__main__":
    unittest.main()
