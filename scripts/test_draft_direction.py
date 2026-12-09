from copy import deepcopy
import unittest
from draft_direction import analyze, visual, validate_sequence
from compile_slide_prompt import compile_prompt

def spec():
    return {"audience_decision":"确定唯一试点", "incoming_question":"全区为何没变化", "finding":"相同汇总率掩盖方向相反",
            "outgoing_question":"优先改哪一处", "alternative":"只是分母变化吗", "decision_impact":"先看单店偏离再试点",
            "proof":["weighted","gap"], "contribution":{"kind":"benchmark_residual","period":"本月","scope":"可比门店","unit":"单","rate":"0.20","total":0,
            "rows":[{"entity":"甲","actual":28,"population":100,"result":8},{"entity":"乙","actual":32,"population":200,"result":-8}]}}

def art():
    return {"surface":"暖浅灰搪瓷", "ink":"炭灰", "accent":"仅蓝色标识本次试点", "light":"左上窗光投向右下",
            "material":"搪瓷反光贴着机身转折", "scene_join":"压低右缘轮廓亮度，台面向读数区衔接",
            "page_variation":"下一角度近看操作面", "icon_mode":"embedded",
            "icons":[{"meaning":"提醒状态","form":"单线铃铛","anchor":"操作步骤右缘","role":"status","placement":"at_step","loss":"难辨操作是否开启"}]}

class DirectionTest(unittest.TestCase):
    def fixture(self):
        data=spec()
        return {"on_slide":[data["finding"]],"analytical_direction":data,"l5_evidence":{"panels":[{"id":"gap"},{"id":"weighted"}]}}
    def test_residual_signed_direction(self):
        b=self.fixture()
        self.assertIn("只是分母变化吗",analyze(b))
        for r in b["analytical_direction"]["contribution"]["rows"]: r["result"] *= -1
        with self.assertRaisesRegex(ValueError,"sign"):
            analyze(b)
    def test_delta_not_confused_with_residual(self):
        b=self.fixture(); c=b["analytical_direction"]["contribution"]
        c.update(kind="baseline_delta",total=10)
        c["rows"][0].update(prior=22,result=6)
        c["rows"][1].update(prior=28,result=4)
        self.assertIn("单店偏离",analyze(b))
        c["total"]="11"
        with self.assertRaisesRegex(ValueError,"reconcile"): analyze(b)
    def test_continuation_and_binding(self):
        b=self.fixture(); c=deepcopy(b)
        with self.assertRaisesRegex(ValueError,"next page"): validate_sequence([b,c])
        c["analytical_direction"]["incoming_question"]="优先改哪一处"
        validate_sequence([b,c])
        b["on_slide"]=["题目不匹配"]
        with self.assertRaisesRegex(ValueError,"frozen"): analyze(b)
    def test_art_in_actual_request_not_visible_copy(self):
        b={"style":"纪实","takeaway":"此页结论","scene":"门店","reading":"先主后次","on_slide":["正式标题"],"visual_grammar":art()}
        request=compile_prompt(b)
        self.assertIn("单线铃铛，贴住操作步骤右缘",request)
        self.assertEqual(request.split("【逐字上屏文字】")[1].splitlines()[-1],"正式标题")
        b["visual_grammar"]["icons"][0]["placement"]="data_anchor"
        with self.assertRaisesRegex(ValueError,"quantitative anchors"): visual(b)
    def test_no_icon_allowed_if_redundant(self):
        a=art(); a.update(icon_mode="none",icons=[],no_icon_reason="分类名称就在真实产品旁")
        self.assertIn("不额外画图标",visual({"visual_grammar":a}))
