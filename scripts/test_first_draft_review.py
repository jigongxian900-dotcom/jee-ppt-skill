import json
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from first_draft_review import AXES, DECK_AXES, review_errors


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.put("brief.json", "{}")
        self.put("prompt.txt", "same brief with real typography")
        self.put("ref.txt", "reference bytes")
        receipt = {"brief_file": "brief.json", "brief_sha256": self.sha("brief.json"),
                   "prompt_file": "prompt.txt", "prompt_sha256": self.sha("prompt.txt"),
                   "attachments": [{"position": 1, "file": "ref.txt", "sha256": self.sha("ref.txt")}]}
        self.put("request.json", json.dumps(receipt))
        self.project = {"author": "designer", "owner": "owner", "task_mode": "standalone_module",
                        "first_draft_review_policy": "actual_render_v1", "pages": [{
                            "slide_id": "a", "content_sha256": "content", "design_version": "3",
                            "selected_visual": {"sha256": "img",
                                "request_record": {"path": "request.json", "sha256": self.sha("request.json")},
                                "first_draft_review": {"reviewer": "reviewer", "image_sha256": "img",
                                  "request_sha256": self.sha("request.json"), "content_sha256": "content",
                                  "design_version": "3", "unresolved_defects": [],
                                  "checks": {k: {"verdict": "pass", "scale": v, "anchor": "top left",
                                                 "observation": "title and data visible"} for k,v in AXES.items()}}}}]}
        self.selected = self.project["pages"][0]["selected_visual"]
        self.review = self.selected["first_draft_review"]

    def put(self, name, content):
        (self.root / name).write_text(content, encoding="utf-8")

    def sha(self, name):
        return sha256((self.root / name).read_bytes()).hexdigest()

    def codes(self, phase="production"):
        return [x["code"] for x in review_errors(self.project, phase, self.root, {"a"})]

    def test_pass_and_legacy_opt_in(self):
        self.assertEqual(self.codes(), [])
        self.project.pop("first_draft_review_policy")
        self.selected.pop("first_draft_review")
        self.assertEqual(self.codes(), [])

    def test_reject_copy_of_old_signoff(self):
        self.selected["sha256"] = "new render"
        self.assertIn("visual_review_stale", self.codes())

    def test_reject_same_person_even_case_changes(self):
        self.review["reviewer"] = " Designer "
        self.assertIn("visual_reviewer_not_independent", self.codes())

    def test_actual_prompt_brief_reference_bytes_are_checked(self):
        for name in ("brief.json", "prompt.txt", "ref.txt"):
            with self.subTest(name=name):
                initial = (self.root / name).read_text(encoding="utf-8")
                self.put(name, "changed")
                self.assertIn("visual_request_stale", self.codes())
                self.put(name, initial)

    def test_one_failed_axis_cannot_be_averaged_out(self):
        self.review["checks"]["first_read"]["verdict"] = "repair"
        self.review["score"] = 9.9
        self.assertIn("visual_axis_not_passed", self.codes())
        self.review["checks"]["first_read"]["verdict"] = "pass"
        self.review["unresolved_defects"] = ["bad on-screen unit"]
        self.assertIn("visual_defects_unresolved", self.codes())

    def test_full_deck_requires_sequence_review_at_each_phase(self):
        self.project["task_mode"] = "full_deck"
        self.assertIn("visual_series_review_stale", self.codes())
        self.project["design"] = {"calibration": {"first_draft_series_review": {
            "reviewer": "different", "ordered_renders": [{"slide_id": "a", "image_sha256": "img"}],
            "unresolved_defects": [], "checks": {k: {"verdict": "pass", "anchor": "compared pages a/b",
            "observation": "hierarchy coherent"} for k in DECK_AXES}}}}
        self.assertEqual(self.codes(), [])
        self.assertIn("visual_series_review_stale", self.codes("export"))

    def test_misleading_pictorial_quantity_blocks_even_when_chart_labels_pass(self):
        self.review["checks"]["pictorial_quantity"]["verdict"] = "fail"
        self.review["checks"]["pictorial_quantity"]["observation"] = "decorative tally implies a larger decline"
        self.assertIn("visual_axis_not_passed", self.codes())
    def test_bad_lattice_image_cannot_promote(self):
        spec={"policy":"linear_marks_v1","values":{"north":8,"south":7},
              "ticks":[0,5,10],"axis_visibility":"hidden","tolerance":0.2,
              "scale_anchors":{"start":0,"mid":5,"end":10},
              "equal_lattice":{"segments":10,"anchor_ids":["start","mid","end"]}}
        self.put("brief.json",json.dumps({"chart_precision":spec}))
        receipt=json.loads((self.root/"request.json").read_text(encoding="utf-8"))
        receipt["brief_sha256"]=self.sha("brief.json")
        self.put("request.json",json.dumps(receipt))
        self.selected["request_record"]["sha256"]=self.review["request_sha256"]=self.sha("request.json")
        self.review["chart_precision_review"]={"anchors_px":{"start":100,"mid":350,"end":600},
               "anchor_evidence":{"start":"left edge","mid":"center notch","end":"right edge"},
               "origins_px":{"north":100,"south":100},"marks_px":{"north":487,"south":450}}
        self.review["score"]=99.9
        self.assertIn("render_linear_geometry_failed",self.codes())
        self.review["chart_precision_review"]["marks_px"]["north"]=500
        self.assertEqual(self.codes(),[])

    def test_final_image_numeric_claim_gate_rejects_prop_number(self):
        integration={"policy":"page_integration_v1","reader_job":"identify the exception","focus":"reject count",
                     "read_path":["reject count","context"],"role":"evidence_only","carrier":"chart",
                     "join":"chart and exact labels","after_removal":"no observed comparison",
                     "numeric_claim_audit":{"approved":[{"surface":"chart","role":"actual","text":"5 cases",
                      "context":"Observed rejects","frozen_copy":"Observed rejects 5 cases"}]}}
        self.put("brief.json",json.dumps({"page_integration":integration,"on_slide":["Observed rejects 5 cases"]}))
        receipt=json.loads((self.root/"request.json").read_text(encoding="utf-8"))
        receipt["brief_sha256"]=self.sha("brief.json")
        self.put("request.json",json.dumps(receipt))
        self.selected["request_record"]["sha256"]=self.review["request_sha256"]=self.sha("request.json")
        for axis,scale in {"focus_without_labels":"half","functional_scene_join":"full","visible_path":"half",
                           "actual_visible_numeric_claims":"full"}.items():
            self.review["checks"][axis]={"verdict":"pass","scale":scale,"anchor":"whole render","observation":"reviewed"}
        self.review["numeric_surface_scan"]={"copy":"title and footer","chart":"chart and annotation","prop":"physical scene"}
        self.review["observed_numeric_claims"]=[{"surface":"chart","role":"actual","text":"5 cases","context":"Observed rejects","location":"main chart"}]
        self.assertEqual(self.codes(),[])
        self.review["observed_numeric_claims"].append({"surface":"prop","role":"threshold","text":"≤ 7 kPa",
                 "context":"Operating limit","location":"prop marking on far edge"})
        self.review["score"]=99.9
        self.assertIn("visible_numeric_claim_mismatch",self.codes())

    def test_final_waterfall_gate_cannot_promote_a_threefold_step(self):
        spec={"policy":"waterfall_steps_v1","source_ref":"frozen checked source","unit":"units",
              "initial":{"id":"start","label":"Start","value":40},
              "steps":[{"id":"plus","label":"Movement A","delta":1},{"id":"minus","label":"Movement B","delta":-2}],
              "final":{"id":"end","label":"End","value":39},"scale_anchors":{"lo":0,"mid":25,"hi":50},
              "planned_plot_px":500,"min_step_px":6,"position_tolerance":2.5,"mode":"proportional"}
        self.put("brief.json",json.dumps({"waterfall_geometry":spec}))
        receipt=json.loads((self.root/"request.json").read_text(encoding="utf-8"))
        receipt["brief_sha256"]=self.sha("brief.json")
        self.put("request.json",json.dumps(receipt))
        self.selected["request_record"]["sha256"]=self.review["request_sha256"]=self.sha("request.json")
        p={"encoding":"proportional","anchors_px":{"lo":510,"mid":260,"hi":10},
           "anchor_evidence":{"lo":"baseline","mid":"central tick","hi":"upper tick"},
           "rows":[{"id":i,"along_px":x,"start_px":a,"end_px":z}
                   for i,x,a,z in (("start",0,510,110),("plus",40,110,100),("minus",80,100,120),("end",120,510,120))]}
        self.review["waterfall_geometry_review"]=p
        self.assertEqual(self.codes(),[])
        self.review["score"]=99.9
        p["rows"][1]["end_px"]=80
        self.assertIn("waterfall_geometry_failed",self.codes())
