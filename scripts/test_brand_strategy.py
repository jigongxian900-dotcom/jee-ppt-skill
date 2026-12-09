import unittest
from brand_strategy import direction, inspect

def b():
    return {"brand_strategy_required":True,"brand_strategy":{"mode":"identity","identity_state":"proposed","decision":"选择原型",
       "first_read":"取物动作","audience":"现场技师","occasion":"随身携带小工具","positioning":"用触觉辨识开合",
       "business_basis":"现有纸样保留两处固定环","rejected_direction":"不做传统旅行皮袋","validation":"遮标辨认并试开合",
       "cues":{"stitch":{"form":"双排短针","role":"定位开启","basis":"工艺概念"},
              "tab":{"form":"扁布环","role":"无须抬头即可拉开","basis":"纸样草案"}},
       "current_touchpoint":"packaging","touchpoints":{"packaging":{"visual_task":"开包","adaptation":"拉手露出","uses":["stitch","tab"]},
                     "demo":{"visual_task":"教程","adaptation":"局部近景","uses":["stitch","tab"]}}}}

class BrandStrategyTest(unittest.TestCase):
    def test_concept_not_official(self):
        self.assertIn("提案概念",direction(b()))
        x=b(); x["brand_audit"]={}
        with self.assertRaisesRegex(ValueError,"impersonate"): direction(x)
    def test_identity_transfer_and_visual_witness(self):
        x=b(); w={"brand_strategy_review":{"first_seen":"取物动作","location":"左半","logo_hidden_inspected":True,
                                           "no_unsupported_claim":True,"cue_locations":{"tab":"上缘","stitch":"入口下方"}}}
        inspect(x,w)
        del w["brand_strategy_review"]["cue_locations"]["stitch"]
        with self.assertRaisesRegex(ValueError,"visible cue"): inspect(x,w)
        x["brand_strategy"]["touchpoints"]["demo"]["uses"]=["tab"]
        with self.assertRaisesRegex(ValueError,"cross-touchpoint"): direction(x)
    def test_accent_cannot_lead_report(self):
        x={"brand_strategy":{"mode":"accent","identity_state":"proposed","decision":"复盘","first_read":"关键证据",
           "accent_job":"辨认章节","protect":"图表与脚注","calls_attention_to_brand":False}}
        self.assertIn("不要做营销主视觉",direction(x))
        with self.assertRaisesRegex(ValueError,"intended first read"):inspect(x,{"brand_strategy_review":{"first_seen":"标志","location":"居中"}})

    def test_visible_product_count_must_match_locked_structure(self):
        x=b(); x["brand_strategy"]["structure_checks"]={"loops":{"component":"铅笔环","count":6,"basis":"批准纸样"}}
        w={"brand_strategy_review":{"first_seen":"取物动作","location":"左半","logo_hidden_inspected":True,
           "no_unsupported_claim":True,"cue_locations":{"tab":"上缘","stitch":"入口下方"},
           "observed_structure":{"loops":{"location":"笔袋开口","visible":True,"count":7}}}}
        self.assertIn("恰好6",direction(x))
        with self.assertRaisesRegex(ValueError,"cannot be counted"):inspect(x,w)
        w["brand_strategy_review"]["observed_structure"]["loops"]["count"]=6
        inspect(x,w)
