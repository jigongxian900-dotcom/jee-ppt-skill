import unittest
from copy import deepcopy
from evidence_display import direction,inspect
from compile_slide_prompt import compile_prompt

def fixture(mode="direct"):
    b=dict(id="试饮",question="哪里先试",copy="通勤36/120；社区18/120",placement="相同基线上并列两个店别")
    if mode=="measured":
        b.update(axis=[0,100],marks={"通勤":30,"社区":15},tolerance=2,threshold=20)
    b["mode"]=mode
    return dict(style="暖纸与蓝灰",takeaway="先试通勤",scene="早餐柜台",reading="标题后到对照",
        on_slide=["先试通勤",b["copy"]],evidence_display_required=True,evidence_display=dict(audience_action="只试通勤",
        nonclaim="不把观察归因为促销",visual_first="试饮",blocks=[b],scene=dict(place="取餐台",object="两份试饮签",
        operation="两位店员在相同窗口递出试饮",material="磨砂纸与橡木",light="窗从左照进来",
        seam="柜台前缘对齐两组文字",evidence_id="试饮",counterfactual="分不出试饮和购买的归属",source_mode="illustrative")))

def seen():
    return {"evidence_display_review":{"first_seen":"试饮","unfrozen_labels":[],"scene":dict(object_location="左下",operation_seen="递出试饮",seam_seen="台沿对齐",
      loss_if_removed="店别归属消失",evidence_id="试饮",supports_relation=True),"blocks":{"试饮":dict(location="中间",observed_copy="通勤36/120；社区18/120",
      looks_proportional=False,axis_pixels=[0,500],mark_pixels={"通勤":150,"社区":75},threshold_pixel=100)}}}

class EvidenceDisplayTest(unittest.TestCase):
    def test_direct_compiles_real_scene_not_a_new_caption(self):
        out=compile_prompt(fixture())
        self.assertIn("柜台前缘对齐两组文字",out)
        self.assertIn("禁止进度条",out)
        self.assertNotIn("材质/光",out.split("【逐字上屏文字】")[1])
    def test_false_geometry_rejected_in_direct_mode(self):
        b=fixture();w=seen();inspect(b,w)
        w["evidence_display_review"]["blocks"]["试饮"]["looks_proportional"]=True
        with self.assertRaisesRegex(ValueError,"unverified mark"):inspect(b,w)
    def test_recurring_error_checked_against_pixels(self):
        b=fixture("measured");w=seen();inspect(b,w)
        d=w["evidence_display_review"]["blocks"]["试饮"]
        d["mark_pixels"]["通勤"]=162.5
        with self.assertRaisesRegex(ValueError,"32.5 vs 30"):inspect(b,w)
    def test_scene_posing_as_decoration_blocks_release(self):
        b=fixture();w=seen()
        w["evidence_display_review"]["scene"]["supports_relation"]=False
        with self.assertRaisesRegex(ValueError,"visibly carry"):inspect(b,w)
    def test_reused_legacy_form_conflicts_with_direct_reading(self):
        b=fixture();b["l5_evidence"]={"panels":[{"id":"试饮","form":"bar"}]}
        with self.assertRaisesRegex(ValueError,"conflicts"): direction(b)


class CriticalExpressionTest(unittest.TestCase):
    def prepared(self, expr):
        b=fixture(); w=seen(); d=b["evidence_display"]["blocks"][0]
        d["copy"]=expr["verbatim"]; b["on_slide"]=["先试通勤",d["copy"]]
        d["expression"]=expr
        b["evidence_display"]["required_expression_ids"]=["试饮"]
        r=w["evidence_display_review"]["blocks"]["试饮"]
        r["observed_copy"]=d["copy"]
        r["observed_expression"]=dict(expr,location="主读区")
        return b,w,r
    def test_offset_must_keep_operators(self):
        b,w,r=self.prepared(dict(kind="calculation",verbatim="节电 900 − 新增报损 900 = 净节省 0 元",
                                 tokens=["900","−","900","=","0"],unit="元"))
        self.assertIn("不换运算符",compile_prompt(b)); inspect(b,w)
        r["observed_expression"]=dict(location="底部",verbatim="节电 900 = 0 = 新增报损 900 元",tokens=["900","=","0","=","900"],unit="元")
        with self.assertRaisesRegex(ValueError,"printed equation"):inspect(b,w)
        del r["observed_expression"]
        with self.assertRaisesRegex(ValueError,"independent readback"):inspect(b,w)
    def test_ratio_rounded_and_wrong_value_not_accepted(self):
        b,w,r=self.prepared(dict(kind="calculation",verbatim="48 × 60 ÷ 840 = 3.43 分钟/人次",
                                 tokens=["48","×","60","÷","840","=","3.43"],unit="分钟/人次"))
        inspect(b,w)
        d=b["evidence_display"]["blocks"][0]
        d["expression"]["tokens"][-1]="3.34"
        d["copy"]=d["expression"]["verbatim"]="48 × 60 ÷ 840 = 3.34 分钟/人次"
        b["on_slide"][-1]=d["copy"]
        with self.assertRaisesRegex(ValueError,"contradicts"): direction(b)
    def test_direction_and_legible_boundary(self):
        b,w,r=self.prepared(dict(kind="threshold",verbatim="报损增量 ≤ 0 元",tokens=["报损增量","≤","0"],unit="元"))
        b["evidence_display"]["blocks"][0]["operating_boundary"]=True
        with self.assertRaisesRegex(ValueError,"readable main area"):inspect(b,w)
        r.update(main_read_area=True,half_width_readable=True)
        inspect(b,w)
        r["observed_expression"]["tokens"]=["报损增量","≥","0"]
        with self.assertRaisesRegex(ValueError,"direction"):inspect(b,w)
    def test_required_formula_cannot_disappear(self):
        b=fixture(); b["evidence_display"]["required_expression_ids"]=["试饮"]
        with self.assertRaisesRegex(ValueError,"missing declared critical"):direction(b)
