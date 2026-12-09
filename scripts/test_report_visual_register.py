import unittest
from report_visual_register import register, report_direction
from compile_slide_prompt import compile_prompt

class ReportRegisterTests(unittest.TestCase):
    def brief(self):
        return {"visual_route":"whole_slide_v1","takeaway":"结论","scene":"夕阳渲染","reading":"读图","style":"浅白",
            "reading_mode":"report","on_slide":["结论"],"visual_composition":{x:"普通" for x in ("focal_point","alignment","layers","lettering")},
            "chart":{x:"普通" for x in ("question","form","encoding","hierarchy","labels","check")}}
    def test_report_is_default(self):
        self.assertEqual(register(self.brief()),"operating_report")
    def test_default_persists_business_theme_at_edge(self):
        b=self.brief();b["scene"]="阴天靠港的渡轮"
        s=compile_prompt(b)
        self.assertIn("主画面与动作：阴天靠港的渡轮",s)
        self.assertIn("不画整页纯白板",s)
    def test_report_bias_wins_scene(self):
        b=self.brief();b["report_visual"]="diagram"
        s=compile_prompt(b)
        self.assertNotIn("主画面与动作：夕阳渲染",s)
        self.assertIn("不生成照片背景",s)
        self.assertIn("已冻结的图表",s)
    def test_reference_can_be_explicit(self):
        b=self.brief(); b["visual_register"]="inherit_reference"
        self.assertEqual(report_direction(b),"")
    def test_documentary(self):
        b=self.brief();b["report_visual"]="documentary"
        self.assertIn("不得当实地证据",report_direction(b))
    def test_bad_choice(self):
        b=self.brief();b["report_visual"]="other"
        with self.assertRaises(ValueError):report_direction(b)
    def test_presentation_not_forced(self):
        b=self.brief();b["reading_mode"]="presentation"
        self.assertIsNone(register(b))
