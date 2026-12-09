from copy import deepcopy
import unittest

from waterfall_geometry import waterfall_contract, waterfall_direction, check_waterfall
from compile_slide_prompt import compile_prompt

class WaterfallTests(unittest.TestCase):
    def setUp(self):
        self.spec={"policy":"waterfall_steps_v1","source_ref":"synthetic frozen inputs","unit":"点",
                   "initial":{"id":"start","label":"期初","value":40},
                   "steps":[{"id":"a","label":"甲","delta":1},{"id":"b","label":"乙","delta":-2},{"id":"c","label":"丙","delta":0}],
                   "final":{"id":"end","label":"期末","value":39},
                   "scale_anchors":{"lo":0,"mid":25,"hi":50},"planned_plot_px":500,"min_step_px":6,
                   "position_tolerance":2.5,"mode":"proportional"}
        self.b={"waterfall_geometry":self.spec,"style":"档案版","takeaway":"减少一点","scene":"纸面记录",
                "reading":"顺序核算","on_slide":["期初 40点","甲 +1点","乙 -2点","丙 0点","期末 39点"]}
        self.p={"encoding":"proportional","anchors_px":{"lo":510,"mid":260,"hi":10},
                "anchor_evidence":{"lo":"tick at the baseline","mid":"independent midpoint tick","hi":"top calibration tick"},
                "rows":[dict(id=i,along_px=20*j,start_px=s,end_px=e)
                        for j,(i,s,e) in enumerate([("start",510,110),("a",110,100),("b",100,120),("c",120,120),("end",510,120)])]}
    def test_exact_and_prompt(self):
        self.assertEqual(check_waterfall(self.b,self.p)["b"],(41,39))
        out=compile_prompt(self.b)
        self.assertIn("甲 +1点（累计从40到41）",out)
        self.assertIn("不为可见而加高",out)
    def test_exact_decimal_closure(self):
        self.spec["initial"]["value"]=.1
        self.spec["steps"]=[{"id":"plus","label":"流入","delta":.2}]
        self.spec["final"]["value"]=.3
        self.spec["planned_plot_px"]=250
        self.spec["scale_anchors"]={"lo":0,"mid":.25,"hi":.5}
        self.spec["position_tolerance"]=.01
        self.assertTrue(waterfall_contract(self.b))
        self.spec["final"]["value"]=.301
        with self.assertRaisesRegex(ValueError,"does not close exactly"): waterfall_contract(self.b)
    def test_threefold_tiny_gain_is_rejected_even_inside_joint_position_tol(self):
        self.p["rows"][1]["end_px"]=80
        with self.assertRaisesRegex(ValueError,"per-delta"):check_waterfall(self.b,self.p)
    def test_reversed_movement_fails(self):
        self.p["rows"][1]["end_px"]=120
        with self.assertRaisesRegex(ValueError,"rise/fall"):check_waterfall(self.b,self.p)
    def test_redrawn_continuity_fails(self):
        self.p["rows"][1]["start_px"]=90
        self.p["rows"][1]["end_px"]=80
        self.p["rows"][0]["end_px"]=130
        with self.assertRaisesRegex(ValueError,"continue previous"):check_waterfall(self.b,self.p)
    def test_fake_height_for_zero_fails(self):
        self.p["rows"][3]["end_px"]=118
        with self.assertRaisesRegex(ValueError,"zero movement"):check_waterfall(self.b,self.p)
    def test_actual_axis_can_be_smaller_than_planned_and_fail(self):
        self.p["anchors_px"]={"lo":500,"mid":375,"hi":250}
        for row in self.p["rows"]:
            for key in ("start_px","end_px"):row[key]=500-(510-row[key])/2
        with self.assertRaisesRegex(ValueError,"not independently distinguishable"):check_waterfall(self.b,self.p)
    def test_low_resolution_fallback_no_pseudo_proportion(self):
        self.spec["planned_plot_px"]=150
        with self.assertRaisesRegex(ValueError,"below resolution"):waterfall_contract(self.b)
        self.spec.update(mode="direct_labels",fallback_reason="cannot resolve the smallest movement")
        rows=[self.spec["initial"],*self.spec["steps"],self.spec["final"]]
        for r,t in zip(rows,self.b["on_slide"]):r["exact_copy"]=t
        p={"encoding":"direct_labels","proportional_marks_present":False,
           "non_proportional_evidence":"uniform term widths, no quantitative geometry",
           "rows":[dict(id=r["id"],exact_copy=r["exact_copy"],location="row "+str(i)) for i,r in enumerate(rows)]}
        self.assertEqual(check_waterfall(self.b,p)["rows"],5)
        self.b["on_slide"].append("甲 +11点")
        rows[1]["exact_copy"]="甲 +11点"
        with self.assertRaisesRegex(ValueError,"exact source label"):waterfall_contract(self.b)
        rows[1]["exact_copy"]="甲 +1点"
        self.assertIn("不画柱、台阶、斜率",waterfall_direction(self.b))
        mixed=deepcopy(p);mixed["proportional_marks_present"]=True
        with self.assertRaisesRegex(ValueError,"must not use distance"):check_waterfall(self.b,mixed)
        p["rows"][1]["exact_copy"]="甲 +2点"
        with self.assertRaisesRegex(ValueError,"missing or changed"):check_waterfall(self.b,p)
