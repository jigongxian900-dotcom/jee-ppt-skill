import unittest
from editorial_layout import layout_direction
from compile_slide_prompt import compile_prompt
from test_l5_evidence import sample

class LayoutTests(unittest.TestCase):
    def make(self):
        return {"visual_route":"whole_slide_v1","editorial_layout":{"role":"choice","first_read":"邻近看到方案","anchor":"并排方案","scene_bridge":"同一底材","previous_page":{"carry":"字阶","change":"同列比较"}}}
    def test_choice(self):
        s=layout_direction(self.make())
        self.assertIn("同向同区间同样长度",s)
        self.assertIn("排除原因放在对应方案",s)
    def test_diagnosis(self):
        p=self.make();p["editorial_layout"]["role"]="diagnosis"
        self.assertIn("主证据横贯版心",layout_direction(p))
    def test_interior_changes(self):
        self.assertIn("内页换取景或阅读结构：同列比较",layout_direction(self.make()))
    def test_missing_change(self):
        p=self.make();del p["editorial_layout"]["previous_page"]["change"]
        with self.assertRaises(ValueError):layout_direction(p)
    def test_other_route_is_unaffected(self):
        p=self.make();p.pop("visual_route")
        self.assertEqual(layout_direction(p),"")
    def test_internal_l5_labels_omitted_with_layout(self):
        b=sample(); b.update(self.make())
        b["visual_composition"]={x:"旧布局不要盖过新版式" for x in ("focal_point","alignment","layers","lettering")}
        r=compile_prompt(b)
        self.assertIn("排除原因放在对应方案",r)
        self.assertIn("Demand rose; route A drove growth",r)
        self.assertNotIn("旧布局不要盖过新版式",r)
        self.assertNotIn("P2 question",r)
        self.assertNotIn("P2 inference",r)
