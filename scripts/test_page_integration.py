import unittest
from page_integration import contract, compile_integration, integration_axes, check_actions
from compile_slide_prompt import compile_prompt

def fixture():
    return {"takeaway":"夜间读数仅诊断","scene":"控制台局部","reading":"证据先行","style":"克制的内刊","on_slide":["夜间读数仅诊断"],
        "page_integration":{"policy":"page_integration_v1","reader_job":"看出何处偏离","focus":"夜间差距","read_path":["夜间差距","关键读数","分组证据"],
        "role":"structure","carrier":"仪表框的边界","join":"仪表斜边形成图表外缘，标签不压图","after_removal":"失去设备模块和图的对应","allowed_actions":[]}}

class IntegrationTest(unittest.TestCase):
    def test_prompt_compiles_priority_and_scope(self):
        out=compile_prompt(fixture())
        self.assertIn("夜间差距 → 关键读数 → 分组证据",out)
        self.assertIn("不得在标题、小字、页脚或图旁擅加",out)
        self.assertIn("仪表斜边形成图表外缘",out)
    def test_focus_must_be_first(self):
        b=fixture(); b["page_integration"]["read_path"].reverse()
        with self.assertRaises(ValueError): contract(b)
    def test_existing_brief_unchanged(self):
        b=fixture(); del b["page_integration"]
        self.assertNotIn("【构图主角与视觉作用】",compile_prompt(b))
    def test_observed_action_scope(self):
        s=contract(fixture())
        check_actions(s,{"observed_action_copy":[]})
        for x in ({},{"observed_action_copy":["提前关闭"]}):
            with self.assertRaises(ValueError):check_actions(s,x)
    def test_action_must_match_frozen_copy(self):
        b=fixture(); b["page_integration"]["allowed_actions"]=["仅南组复核"]
        with self.assertRaises(ValueError):contract(b)
        b["on_slide"].append("仅南组复核")
        check_actions(contract(b),{"observed_action_copy":["仅南组复核"]})
    def test_showcase_requires_material(self):
        b=fixture(); s=b["page_integration"]; s["subject_dominant"]=True
        with self.assertRaises(ValueError):contract(b)
        s["material"]={"surface":"窄高光下看见胎色","light":"左侧擦光","identity":"同一个弧口"}
        self.assertIn("subject_surface_and_light",integration_axes(contract(b)))
        self.assertIn("窄高光下看见胎色",compile_integration(b))


    def numeric_fixture(self):
        b=fixture()
        b["on_slide"] += ["南组实际缺陷 5 件"]
        row={"surface":"chart","role":"actual","text":"5 件","context":"南组实际缺陷","frozen_copy":"南组实际缺陷 5 件"}
        b["page_integration"]["numeric_claim_audit"]={"approved":[row]}
        o={"surface":"chart","role":"actual","text":"5 件","context":"南组实际缺陷","location":"左侧主图南组条末"}
        review={"numeric_surface_scan":{"copy":"标题和页脚","chart":"三组条形及注释","prop":"扫描场景和铭牌"},"observed_numeric_claims":[o]}
        return b,review
    def test_supported_numeric_claim_is_preserved(self):
        from page_integration import check_numeric_claims
        b,review=self.numeric_fixture()
        check_numeric_claims(contract(b),review)
        out=compile_prompt(b)
        self.assertIn("南组实际缺陷 5 件",out)
        self.assertIn("操作要求的数字",out)
    def test_equal_number_as_new_threshold_is_not_approved(self):
        from page_integration import check_numeric_claims
        b,review=self.numeric_fixture()
        review["observed_numeric_claims"].append({"surface":"chart","role":"threshold","text":"5 件","context":"南组实际缺陷","location":"主图虚线"})
        with self.assertRaisesRegex(ValueError,"unsupported visible"):check_numeric_claims(contract(b),review)
    def test_prop_number_does_not_become_incidental_by_default(self):
        from page_integration import check_numeric_claims
        b,review=self.numeric_fixture()
        review["observed_numeric_claims"].append({"surface":"prop","role":"qualifier","text":"≤7 kPa","context":"箱体压力上限","location":"右缘设备铭牌"})
        with self.assertRaisesRegex(ValueError,"unsupported visible"):check_numeric_claims(contract(b),review)
        review["observed_numeric_claims"][-1].update(role="identifier",incidental_reason="旁边写了批号，看起来像编号")
        with self.assertRaisesRegex(ValueError,"unsupported visible"):check_numeric_claims(contract(b),review)
    def test_changed_unit_or_missing_surface_is_rejected(self):
        from page_integration import check_numeric_claims
        b,review=self.numeric_fixture()
        review["observed_numeric_claims"][0]["text"]="5%"
        with self.assertRaisesRegex(ValueError,"unsupported visible"):check_numeric_claims(contract(b),review)
        del review["numeric_surface_scan"]["prop"]
        with self.assertRaisesRegex(ValueError,"visual props"):check_numeric_claims(contract(b),review)
