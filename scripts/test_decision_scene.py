import unittest
from copy import deepcopy
from decision_scene import contract, validate_pairs, prompt, check_render

def page(stage="diagnose"):
    dx=stage=="diagnose"
    copy="北区｜按75%基准少5单" if dx else "北区｜26人，目标≥75%，至少20单，待验证"
    d=dict(stage=stage,key="renewal",entity="北区",panel="主证",proof_copy=copy,
           source="同分群订单底表",metric="续单率",material="真实门店台面",physical_anchor="订单签左缘",
           layout_join="票据边沿对齐两期读数",read_loss="分不清原值属于哪一份订单",
           stats=dict(eligible=40 if dx else 26,rate="0.75",actual=25,operator=">=",status="pending"))
    return {"on_slide":[copy],"l5_evidence":{"panels":[{"id":"主证","role":"attribution" if dx else "process"}]},"decision_scene":d}

class SceneTest(unittest.TestCase):
    def test_shift_and_threshold_close_exactly(self):
        a,b=page(),page("test")
        self.assertIn("至少20单",prompt(b))
        validate_pairs([a,b])
        for bad in ("少4单","多5单"):
            z=deepcopy(a)
            z["on_slide"][0]="北区｜按75%基准"+bad
            z["decision_scene"]["proof_copy"]=z["on_slide"][0]
            with self.assertRaisesRegex(ValueError,"signed shortfall"): contract(z)
        z=deepcopy(b);z["on_slide"][0]=z["on_slide"][0].replace("20单","19单");z["decision_scene"]["proof_copy"]=z["on_slide"][0]
        with self.assertRaisesRegex(ValueError,"integer successes"):contract(z)
    def test_cannot_expand_scope_or_skip_pair(self):
        a,b=page(),page("test")
        with self.assertRaisesRegex(ValueError,"follow-up"):validate_pairs([a])
        x=deepcopy(b);x["decision_scene"]["metric"]="成交率"
        with self.assertRaisesRegex(ValueError,"inherit"):validate_pairs([a,x])
        with self.assertRaisesRegex(ValueError,"required"):contract({"decision_scene_required":True})
    def test_render_needs_actual_anchor_and_label(self):
        b=page()
        w=dict(proof_copy=b["on_slide"][0],proof_location="左侧",anchor_location="第二张票据",
            reader_loss="找不到订单组别",fit_observation="边缘落在标签外侧",anchor_resolves=True,geometry_unambiguous=True)
        check_render(b,{"decision_scene_witness":w})
        w["anchor_resolves"]=False
        with self.assertRaisesRegex(ValueError,"misleads"):check_render(b,{"decision_scene_witness":w})
    def test_strict_threshold_differs_at_exact_integer(self):
        b=page("test"); b["decision_scene"]["stats"].update(eligible=40,operator=">")
        b["on_slide"]=["北区｜40人，目标>75%，至少30单，待验证"];b["decision_scene"]["proof_copy"]=b["on_slide"][0]
        with self.assertRaisesRegex(ValueError,"integer successes"):contract(b)
        b["on_slide"]=["北区｜40人，目标>75%，至少31单，待验证"];b["decision_scene"]["proof_copy"]=b["on_slide"][0]
        self.assertIn("31单",prompt(b))
