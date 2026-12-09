import base64
from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from brand_source_gate import inspect_manifest, directions

PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+a0ZkAAAAASUVORK5CYII=")

class BrandSourceTests(unittest.TestCase):
    def setUp(self):
        td=tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.base=Path(td.name)
        self.ref=self.base/"approved-source.png"
        self.ref.write_bytes(PNG)
        self.src={"path":self.ref.name,"sha256":sha256(PNG).hexdigest()}
        self.doc={"policy":"brand_source_v1","brand":"Fixture","market":"SG","purpose":"operating review",
                  "sources":[{"id":"ref","market":"SG","kind":"user_approved","origin":"retained test brief",
                              "inspected":True,"observation":"Pale printable surface and dark word-mark.","observed_on":"2026-12-08","artifact":self.src}],
                  "palette":{name:{"hex":color,"source":"ref","basis":"observed","locator":"marked swatch","usage":usage} for name,color,usage in
                      (("surface","#F8F7EF","paper field"),("ink","#18232B","reading text"),("brand_emphasis","#AA421B","decision focus"))},
                  "data_roles":{"comparison":{"hex":"#617782","noncolor":"outline and direct label"},"risk":{"hex":"#925A13","noncolor":"open triangle"}},
                  "identity":{"fixed":"wordmark proportion","flexible":"crop or lighting"}}
    def test_semantic_palette_follows_audited_input(self):
        record=inspect_manifest(self.doc,self.base,"SG")
        self.assertIn("#AA421B used for decision focus",directions(record))
        self.assertIn("open triangle",directions(record))
    def test_market_uninspected_changed_and_mistyped_artifacts(self):
        with self.assertRaisesRegex(ValueError,"frozen market"):
            inspect_manifest(self.doc,self.base,"MY")
        self.doc["sources"][0]["inspected"]=False
        with self.assertRaisesRegex(ValueError,"actual visual observation"):
            inspect_manifest(self.doc,self.base)
        self.doc["sources"][0]["inspected"]=True
        self.ref.write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError,"stale"):
            inspect_manifest(self.doc,self.base)
    def test_contrast_and_unsourced_color_fail(self):
        self.doc["palette"]["ink"]["hex"]="#F3F4F4"
        with self.assertRaisesRegex(ValueError,"contrast"):
            inspect_manifest(self.doc,self.base)
        self.doc["palette"]["ink"]["source"]="not-recorded"
        with self.assertRaisesRegex(ValueError,"same-market"):
            inspect_manifest(self.doc,self.base)
    def test_intake_fails_closed_when_audit_source_replaced(self):
        from visual_intake import bootstrap
        from visual_intake_gate import intake_errors
        frozen=self.base/"freeze.json"
        frozen.write_text(json.dumps({"snapshot":{"a":1},"pages":[{"slide_id":"x"}],"chapter_records":{"x":{}},
                    "task_mode":"full_deck","content":{"sha256":"h"},"brand_market":"SG","brand_audit_required":True}),encoding="utf-8")
        audit=self.base/"brand.json"
        audit.write_text(json.dumps(self.doc),encoding="utf-8")
        with patch("visual_intake.validate",return_value={"status":"pass"}):
            with self.assertRaisesRegex(ValueError,"requires inspected"):
                bootstrap(frozen,root=self.base,author="draft",style_mode="explore")
            doc=bootstrap(frozen,root=self.base,author="draft",style_mode="explore",brand_audit=audit)
        self.assertEqual(intake_errors(doc,"content",self.base),[])
        self.ref.write_bytes(b"later revision")
        self.assertIn("visual_intake_brand_stale",{e["code"] for e in intake_errors(doc,"content",self.base)})


    def test_actual_compiler_binds_hex_roles_and_refuses_changed_source(self):
        import subprocess
        import sys
        audit=self.base/"brand.json"
        audit.write_text(json.dumps(self.doc),encoding="utf-8")
        rec={"path":audit.name,"sha256":sha256(audit.read_bytes()).hexdigest()}
        brief=self.base/"brief.json"
        brief.write_text(json.dumps({"style":"minimal steel counter","takeaway":"One focal action",
              "scene":"visible counter and its role","reading":"headline and proof",
              "on_slide":["Case study"],"brand_audit":rec,"brand_market":"SG"}),encoding="utf-8")
        result=self.base/"prompt.txt"
        receipt=self.base/"request.json"
        script=Path(__file__).with_name("compile_slide_prompt.py")
        command=[sys.executable,str(script),"--brief",str(brief),"--brand-root",str(self.base),
                 "--out",str(result),"--request-record",str(receipt)]
        subprocess.run(command,capture_output=True,check=True)
        self.assertIn("#AA421B used for decision focus",result.read_text(encoding="utf-8"))
        self.assertEqual(json.loads(receipt.read_text(encoding="utf-8"))["brand_audit"],rec)
        self.ref.write_bytes(b"different artwork")
        failed=subprocess.run(command+[],capture_output=True)
        self.assertNotEqual(failed.returncode,0)
        self.assertIn(b"stale",failed.stderr)