import unittest
from copy import deepcopy
from compile_slide_prompt import compile_prompt


class VisualContextTest(unittest.TestCase):
    def setUp(self):
        self.brief = dict(takeaway="季内供需不同步", scene="站点服务现场", reading="先读差距再读场景",
                          style="米白墨灰", on_slide=["季内供需不同步", "场景示意"],
                          visual_route="whole_slide_v1", first_draft_standard="contextual_v1",
                          visual_composition=dict(focal_point="差距", alignment="左齐", layers="场景后退", lettering="雅黑"),
                          visual_context=dict(mode="generated_context", subject="公共自行车租借",
                              composition_move="车辆成排延伸到右下留白", reading_zone="轴线留在左侧连续浅底",
                              swap_test="一般私家车停车点没有还车位识别号",
                              caption="场景示意", cues=[
                                  dict(detail="连续带编号的还车桩", source="https://example.org/station", use="指认自助还车"),
                                  dict(detail="车辆沿街路缘插入卡槽", source="asset://station/photos/2", use="说明占用关系")]))

    def test_real_prompt_carries_cues_and_keeps_source_out_of_copy(self):
        prompt = compile_prompt(self.brief)
        direction, copy = prompt.split("【逐字上屏文字】")
        self.assertIn("连续带编号的还车桩", direction)
        self.assertIn("轴线留在左侧连续浅底", direction)
        self.assertNotIn("example.org", copy)
        self.assertIn("场景示意", copy)

    def test_old_briefs_still_compile(self):
        for k in ("first_draft_standard", "visual_context"):
            self.brief.pop(k)
        self.assertNotIn("题材场景与证据", compile_prompt(self.brief))

    def test_context_is_required_for_candidate_and_not_applicable_to_revision(self):
        invalid = deepcopy(self.brief)
        invalid.pop("visual_context")
        with self.assertRaisesRegex(ValueError, "Add visual_context"):
            compile_prompt(invalid)
        self.brief.pop("visual_route")
        with self.assertRaisesRegex(ValueError, "whole-slide"):
            compile_prompt(self.brief)

    def test_duplicate_or_unsourced_cues_fail(self):
        c = self.brief["visual_context"]["cues"]
        c[1]["source"] = "trust me"
        with self.assertRaisesRegex(ValueError, "inspectable"):
            compile_prompt(self.brief)
        c[1] = dict(c[0])
        with self.assertRaisesRegex(ValueError, "distinct"):
            compile_prompt(self.brief)

    def test_caption_and_scene_reference_are_checked(self):
        self.brief["on_slide"].remove("场景示意")
        with self.assertRaisesRegex(ValueError, "qualification"):
            compile_prompt(self.brief)
        self.brief["visual_context"].update(mode="referenced_context", reference="street.png")
        with self.assertRaisesRegex(ValueError, "actual ordered"):
            compile_prompt(self.brief)

    def test_chart_only_requires_explicit_reason(self):
        c = self.brief["visual_context"]
        c.update(mode="evidence_only")
        with self.assertRaisesRegex(ValueError, "no_scene_reason"):
            compile_prompt(self.brief)
        c.pop("caption")
        c.pop("cues")
        c["no_scene_reason"] = "只有存量组成，场景会干扰精确阅读"
        self.assertIn("不加无关照片", compile_prompt(self.brief))
