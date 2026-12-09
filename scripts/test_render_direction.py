import unittest
from compile_slide_prompt import compile_prompt
from test_visual_context_direction import VisualContextTest

class RenderDirectionTests(unittest.TestCase):
    def setUp(self):
        fixture = VisualContextTest()
        fixture.setUp()
        self.brief = fixture.brief
        self.brief["first_draft_standard"] = "render_review_v1"
        self.brief["render_direction"] = dict(
            medium="带号码的车桩，手绘横向剖面",
            camera="从街道侧看，一段裁切",
            integration="还车桩的序列与时间段同向",
            accent="满桩时刻",
            preserve="刻度和零点",
            vary="保留主体，改变观察距离")

    def test_new_style_in_actual_prompt(self):
        p = compile_prompt(self.brief)
        self.assertIn("还车桩的序列与时间段同向", p)
        self.assertIn("刻度和零点", p)
        self.assertIn("【题材场景与证据各司其职】", p)

    def test_missing_visual_decision_fails(self):
        del self.brief["render_direction"]["integration"]
        with self.assertRaisesRegex(ValueError, "integration"):
            compile_prompt(self.brief)
