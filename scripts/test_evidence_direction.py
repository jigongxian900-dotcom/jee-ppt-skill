from copy import deepcopy
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest
from compile_slide_prompt import compile_prompt


def base():
    spec = {
        "visual_route": "whole_slide_v1", "editorial_mode": "evidence_led_v1",
        "takeaway": "Store-days grew faster than sales.", "style": "A crisp editorial report.",
        "scene": "Bars and one counterfactual.","reading": "Evidence then action.",
        "on_slide": ["Store-days rose 20%.", "Next: review orders by store tier."],
        "visual_composition": {"focal_point": "Graph", "alignment": "Aligned axes",
                               "layers": "Paper", "lettering": "Readable"},
        "reference_roles": ["Source"], "reference_files": ["original.png"],
        "editorial_direction": {"decision": "Prioritize the weak cohort.", "topic_specific": "Compare sales to store-days.",
          "composition_move": "Let the signed middle driver anchor the spread.", "relationship":"comparison",
          "focal_proof": "Store-days rose 20%.",
          "assertions":[{"line": "Store-days rose 20%.","status": "observed","basis": "A2/B2"},
                        {"line": "Next: review orders by store tier.","status": "plan","basis": "Proposed action","qualification":"line"}],
          "received_evidence": True,
          "attachments":[{"role":"original_evidence","reference":"original.png","function":"Proves the delivered dashboard.","placement":"Right rail."}]}
    }
    return spec


class EvidenceDirection(unittest.TestCase):
    def test_prompt_contains_contract(self):
        result=compile_prompt(base())
        self.assertIn("Store-days rose 20%.", result)
        self.assertIn("Right rail.",result)
    def test_illustration_is_not_original(self):
        b=base(); b["editorial_direction"]["attachments"][0]["role"]="illustration"
        with self.assertRaisesRegex(ValueError,"original attachment"): compile_prompt(b)
    def test_page_files_cannot_be_swapped(self):
        b=base(); b["reference_files"][0]="different.png"
        with self.assertRaisesRegex(ValueError,"ordered reference"): compile_prompt(b)
    def test_requires_declared_status(self):
        b=base(); del b["editorial_direction"]["assertions"][1]["qualification"]
        with self.assertRaisesRegex(ValueError,"visibly qualified"): compile_prompt(b)
    def test_rejects_claim_absent_from_final_copy(self):
        b=base(); b["on_slide"][0]="A new claim."
        with self.assertRaisesRegex(ValueError,"on-slide"): compile_prompt(b)
    def test_no_pretense_that_raw_keeps_original(self):
        b=base(); b["editorial_direction"]["export_image"]="raw_only"
        with self.assertRaisesRegex(ValueError,"raw model"): compile_prompt(b)
    def test_airgap_old_route(self):
        b=base(); del b["editorial_mode"]; del b["editorial_direction"]
        self.assertNotIn("Prioritize the weak cohort.",compile_prompt(b))
    def test_cli_records_original_identity_and_order(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d); spec=d/"spec.json"
            spec.write_text(json.dumps(base()),encoding="utf-8")
            (d/"original.png").write_bytes(b"original-source-identity-fixture")
            script=Path(__file__).parent/"compile_slide_prompt.py"
            subprocess.run([sys.executable,"-B",str(script),"--brief",str(spec),"--out",str(d/"prompt.txt"),"--request-record",str(d/"request.json")],check=True,capture_output=True)
            r=json.loads((d/"request.json").read_text(encoding="utf-8"))
            self.assertEqual(r["exact_source_assets"][0]["sha256"],r["attachments"][0]["sha256"])
            self.assertEqual(r["exact_source_assets"][0]["position"],1)
