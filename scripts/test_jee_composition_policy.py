import unittest
from compile_slide_prompt import compile_prompt
from jee_composition_policy import inspect
from oil_brief_profile import BASELINE, TITLES
from test_oil_brief_profile import page, derived

class CompositionTests(unittest.TestCase):
    def test_formal_prompt_uses_new_text_not_upstream_bytes(self):
        p=compile_prompt(page())
        self.assertIn("先写听众必须辨认的对象",p)
        self.assertTrue(p.strip().endswith(BASELINE.read_text(encoding="utf-8").strip()))
        self.assertNotIn("以顶级独立设计工作室的水准设计这一页",p)
        self.assertEqual([s[1:-1] for s in p.splitlines() if s.startswith("【") and s.endswith("】")],list(TITLES))
    def test_chart_defaults_into_actual_prompt(self):
        b=page(); b["chart"]={"question":"两期变化","form":"差额对照","encoding":"共尺","hierarchy":"本期","labels":"单位与期间","check":"核几何"}
        p=compile_prompt(b)
        self.assertIn("任何轴标不能压到行动句",p)
    def test_replay_rejects_chart_footer_collision(self):
        b={"jee_readability_required":True,"chart":{"x":1}}
        r={"jee_readability":{"observed_join":"柜面","chart_boxes":[[.05,.41,.88,.49]],"nonchart_text_boxes":[[.06,.85,.79,.05]]}}
        with self.assertRaisesRegex(ValueError,"overlaps"):inspect(b,r)
        r["jee_readability"]["chart_boxes"]=[[.05,.41,.88,.40]]
        inspect(b,r)
    def test_replay_rejects_same_camera(self):
        b=derived();b["jee_readability_required"]=True
        r={"jee_readability":{"observed_join":"柜面","observable_change":"只有换字","repeats_prior_arrangement":True,"chart_boxes":[],"nonchart_text_boxes":[]}}
        with self.assertRaisesRegex(ValueError,"new shot"):inspect(b,r)
        r["jee_readability"].update(observable_change="远景改手部特写",repeats_prior_arrangement=False)
        inspect(b,r)
if __name__=="__main__": unittest.main()

