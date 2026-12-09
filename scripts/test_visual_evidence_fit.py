import copy,unittest
from test_l5_evidence import sample
from visual_evidence_fit import compact_layout_direction,check_page_geometry,design_contract

def make():
    b=sample()
    b["visual_route"]="whole_slide_v1"; b["reading_mode"]="report"
    o=dict(subject="returns shelf",crop="upper right",benefit="place identity",provenance="generated_atmosphere",role="atmosphere",layout_fit="clear_of_evidence")
    p=dict(policy="linear_marks_v1",values={"a":7,"b":3},ticks=[0,5,10],tolerance=.4)
    b["design_due_diligence"]=dict(policy="visual_evidence_fit_v1",selected="good",tradeoff="keeps labels clear",
        visual_options=[{**o,"id":"good"},{**o,"id":"alt","subject":"hand in foreground","crop":"left edge"}],lead_panel="P1",support_panels=["P2","P3"],
        required_copy=["Review A and B only"],scale_groups={x:copy.deepcopy(p) for x in ("P1","P2","P3")})
    return b

class VisualEvidenceFitTests(unittest.TestCase):
    def test_selection_keeps_only_winner(self):
        s=compact_layout_direction(make())
        self.assertIn("returns shelf",s)
        self.assertNotIn("hand in foreground",s)
    def test_evidence_cannot_be_generated(self):
        b=make(); b["design_due_diligence"]["visual_options"][0]["role"]="documentary"
        with self.assertRaisesRegex(ValueError,"not documentary"):design_contract(b)
    def test_alternatives_must_differ(self):
        b=make();s=b["design_due_diligence"];s["visual_options"][1]=dict(s["visual_options"][0],id="alt")
        with self.assertRaisesRegex(ValueError,"beyond naming"):design_contract(b)
    def test_copy_freeze(self):
        b=make();b["on_slide"][-1]="Review everybody"
        with self.assertRaisesRegex(ValueError,"crucial scope"):design_contract(b)
    def test_missing_support_scale(self):
        b=make();del b["design_due_diligence"]["scale_groups"]["P2"]
        with self.assertRaisesRegex(ValueError,"every panel"):design_contract(b)
    def test_flat_copy_fails_a_bad_side_plot(self):
        b=make()
        p={k:{"ticks_px":[0,50,100],"marks_px":{"a":70,"b":30}} for k in ("P1","P2","P3")}
        self.assertEqual(check_page_geometry(b,p)["P1"]["a"],7)
        p["P2"]["marks_px"]["b"]=24
        with self.assertRaisesRegex(ValueError,"outside tolerance"):check_page_geometry(b,p)
    def test_cannot_drop_side_plot_evidence(self):
        with self.assertRaisesRegex(ValueError,"every quantitative plot"): check_page_geometry(make(),{})
