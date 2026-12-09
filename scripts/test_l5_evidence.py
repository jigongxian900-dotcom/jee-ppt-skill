import copy
import unittest
from l5_evidence import compile_l5, review_measurement
from compile_slide_prompt import compile_prompt

def sample():
    def panel(pid,role,form):
        return dict(id=pid,role=role,form=form,question=pid+" question",loss=pid+" inference",source="fixture.csv",metric="volume",basis="matched period",unit="units")
    return dict(takeaway="Demand rose; route A drove growth",scene="Dispatch center",reading="Primary evidence then supporting context",style="Clean editorial",density_level="L5",
        on_slide=["Demand rose; route A drove growth","A/B forecast limit ≤90%","Exclude the 5-unit transfer","Review A and B only"],
        l5_evidence=dict(policy="l5_evidence_v1",encoding={"period":{"weekday":"circle","weekend":"diamond"}},
           panels=[panel("P1","baseline","bar"),panel("P2","attribution","bar"),panel("P3","scenario","matrix")],
           claims=[dict(clause="Demand rose",kind="growth",panels=["P1"]),dict(clause="route A drove growth",kind="driver",panels=["P2"])],
           decision=dict(threshold_copy="A/B forecast limit ≤90%",blocked_copy="Exclude the 5-unit transfer",review_copy="Review A and B only",review_scope=["A","B"],operator="<=",limit=90,blocked_value=91)))

class L5Tests(unittest.TestCase):
    def setUp(self): self.b=sample()
    def test_actual_compiler(self): self.assertIn("route A drove growth」只由本页 P2",compile_prompt(self.b))
    def test_required_for_l5(self):
        del self.b["l5_evidence"]
        with self.assertRaisesRegex(ValueError,"must declare"): compile_l5(self.b)
    def test_gives_room_for_non_l5(self):
        del self.b["density_level"]; del self.b["l5_evidence"]
        self.assertEqual(compile_l5(self.b),"")
    def test_current_share_not_driver(self):
        self.b["l5_evidence"]["panels"][1]["role"]="share"
        with self.assertRaisesRegex(ValueError,"wrong evidence"): compile_l5(self.b)
    def test_evidence_off_page(self):
        self.b["l5_evidence"]["claims"][1]["panels"]=["next page"]
        with self.assertRaisesRegex(ValueError,"on this page"): compile_l5(self.b)
    def test_not_enough_panels(self):
        self.b["l5_evidence"]["panels"].pop()
        with self.assertRaisesRegex(ValueError,"actual evidence"): compile_l5(self.b)
    def test_repeated_question(self):
        ps=self.b["l5_evidence"]["panels"]; ps[-1]["question"]=ps[0]["question"]
        with self.assertRaisesRegex(ValueError,"repeated"): compile_l5(self.b)
    def test_restyle_does_not_add_evidence(self):
        ps=self.b["l5_evidence"]["panels"]; ps[-1]["role"]=ps[0]["role"]; ps[-1]["form"]="dot"
        with self.assertRaisesRegex(ValueError,"restyling"): compile_l5(self.b)
    def test_drift(self):
        self.b["l5_evidence"]["panels"][0]["encoding"]={"period":{"weekend":"circle"}}
        with self.assertRaisesRegex(ValueError,"legend drifts"): compile_l5(self.b)
    def test_legend_collision(self):
        self.b["l5_evidence"]["encoding"]["period"]["weekend"]="circle"
        with self.assertRaisesRegex(ValueError,"distinguishable"): compile_l5(self.b)
    def test_excluded_case_must_be_excluded(self):
        self.b["l5_evidence"]["decision"]["blocked_value"]=90
        with self.assertRaisesRegex(ValueError,"actually passes"): compile_l5(self.b)
    def test_action_widened(self):
        self.b["l5_evidence"]["decision"]["review_copy"]="A、B及任一线路"
        self.b["on_slide"][-1]="A、B及任一线路"
        with self.assertRaisesRegex(ValueError,"scope widened"): compile_l5(self.b)
    def test_action_detail_dropped(self):
        del self.b["on_slide"][2]
        with self.assertRaisesRegex(ValueError,"missing verbatim"): compile_l5(self.b)
    def test_discrete_not_line(self):
        self.b["l5_evidence"]["panels"][2]["form"]="line"
        with self.assertRaisesRegex(ValueError,"continuous"): compile_l5(self.b)
    def test_absolute_geometry(self):
        self.assertEqual(review_measurement(dict(axis_a=[0,0],axis_b=[500,100],mark=500,expected=96,tolerance=2)),(False,100))
    def test_decision_boundary_veto(self):
        self.assertEqual(review_measurement(dict(axis_a=[0,0],axis_b=[500,100],mark=449,expected=91,tolerance=2,boundary=90)),(False,89.8))
    def test_y_screen_inverts(self):
        self.assertEqual(review_measurement(dict(axis_a=[500,0],axis_b=[0,100],mark=45,expected=91,tolerance=2,boundary=90)),(True,91))


class L5VisualBinding(unittest.TestCase):
    def test_actual_review_needs_bound_decision_pixels(self):
        import json
        from test_first_draft_review import ReviewTests
        from first_draft_review import review_errors
        t=ReviewTests()
        t.setUp()
        try:
            t.put("brief.json", json.dumps(sample()))
            req=json.loads((t.root/"request.json").read_text(encoding="utf-8"))
            req["brief_sha256"]=t.sha("brief.json")
            t.put("request.json",json.dumps(req))
            t.selected["request_record"]["sha256"]=t.sha("request.json")
            t.review["request_sha256"]=t.sha("request.json")
            self.assertIn("l5_decision_geometry_failed",t.codes())
            checks=t.review["checks"]
            for k in ("l5_evidence_coverage","l5_legend_and_geometry","l5_frozen_qualifiers"):
                checks[k]=dict(verdict="pass",scale="full",anchor="central plot",observation="opened full-size")
            probe=dict(axis_a=[0,0],axis_b=[500,100],mark=455,expected=91,tolerance=2,boundary=90,operator="<=")
            checks["l5_legend_and_geometry"]["decision_probe"]=probe
            self.assertEqual(t.codes(),[])
            probe["mark"]=449
            self.assertIn("l5_decision_geometry_failed",t.codes())
        finally:
            t.doCleanups()
