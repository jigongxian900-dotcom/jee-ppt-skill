import unittest
from chart_precision import check_precision,precision_direction
from l5_evidence import compile_l5
from test_l5_evidence import sample
class AxisDisplayTests(unittest.TestCase):
    def build(self):
        return dict(chart_precision=dict(policy="linear_marks_v1",values={"actual":140,"target":160,"evening":180},ticks=[0,125,250],tolerance=2,
            axis_visibility="hidden",scale_anchors={"origin":0,"registered_track_end":250}))
    def record(self):
        return dict(anchors_px={"origin":110,"registered_track_end":610},
          anchor_evidence={"origin":"verified common track start","registered_track_end":"registered, inspected track end"},
          marks_px={"actual":390,"target":430,"evening":470})
    def test_hidden_measurable(self):
        self.assertEqual(check_precision(self.build(),self.record())["actual"],140)
    def test_no_visible_axis_in_prompt(self):
        self.assertIn("页面不印数轴线",precision_direction(self.build()))
    def test_bad_ratio_not_covered_by_labels(self):
        p=self.record();p["marks_px"]["actual"]=410
        with self.assertRaisesRegex(ValueError,"outside tolerance"):check_precision(self.build(),p)
    def test_fails_when_scale_unknown(self):
        p=self.record();del p["anchor_evidence"]
        with self.assertRaisesRegex(ValueError,"document where"):check_precision(self.build(),p)
    def test_no_circular_scale(self):
        b=self.build();b["chart_precision"]["scale_anchors"]={"origin":0,"actual":140}
        with self.assertRaisesRegex(ValueError,"own scale"):precision_direction(b)
    def test_chart_type_matches_reader(self):
        b=sample();p=b["l5_evidence"]["panels"][0];p["read_task"]="actual_vs_target_gap";p["form"]="dumbbell"
        with self.assertRaisesRegex(ValueError,"reader task"):compile_l5(b)
        p["form"]="bullet"
        self.assertIn("bullet",compile_l5(b))
