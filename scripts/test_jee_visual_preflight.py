import unittest
from jee_visual_preflight import clause,inspect,contrast

from visual_evidence_contract import svg
from test_visual_evidence_contract import SPEC
import copy
def fake():
 b={"jee_visual_preflight_required":True,"jee_visual_preflight":{"scene_mode":"full_scene","evidence_job":"比较进度","reading_order":"主图到动作","handoff_type":"visual_first","camera":"侧远景","natural_seam":"连续地面","action_object":"检查门口","regions":[{"id":"measure","role":"chart","box":[.1,.50,.3,.3]}],"quantitative":{"model":"movement","primary":"双点","highlight":"重点行","scale_policy":"0到100，同尺"}}}
 o={"scene_edges":[],"seam_observed":"地面延展","source_scale_verified":True,"label_to_mark_verified":True,"observed":{"measure":{"box":[.12,.53,.25,.24],"foreground_rgb":[24,32,29],"background_rgb":[[240,241,242],[245,245,245],[246,245,247]]}}}
 return b,{"jee_visual_regions":o}
class VisualPreflightTests(unittest.TestCase):
 def test_grouping_in_actual_prompt_for_training_and_participation(self):
  from compile_slide_prompt import compile_prompt
  b,_=fake()
  b["jee_visual_preflight"].pop("quantitative")
  b.update(style="编辑排版",scene="培训签到簿",takeaway="满足两项条件可结业",reading="条件再到结果",
           on_slide=["实习 20 小时","出勤率达到 90% 且实习达标，方可结业"])
  prompt=compile_prompt(b)
  self.assertIn("按字形边缘留小空隙",prompt)
  self.assertIn("多个门槛同级近排",prompt)
  self.assertIn("条件与背景说明分层",prompt)
  self.assertTrue(prompt.rstrip().endswith("\n".join(b["on_slide"])))
  b["on_slide"]=["提交作品或参加展示"]
  self.assertNotIn("紧随的单位",compile_prompt(b))
 def test_valid(self):
  b,r=fake();self.assertIn("检查门口",clause(b));inspect(b,r)
 def test_protect_photo_boundary(self):
  b,r=fake();r["jee_visual_regions"]["scene_edges"]=[[.13,.65,.1,.1]]
  with self.assertRaisesRegex(ValueError,"busy scene"):inspect(b,r)
 def test_protect_contrast(self):
  b,r=fake();r["jee_visual_regions"]["observed"]["measure"]["background_rgb"][0]=[48,40,38]
  with self.assertRaisesRegex(ValueError,"low local"):inspect(b,r)
 def test_cannot_just_claim_a_chart(self):
  b,r=fake();r["jee_visual_regions"]["label_to_mark_verified"]=False
  with self.assertRaisesRegex(ValueError,"label attachment"):inspect(b,r)
 def test_old_ink_and_edit(self):
  b,r=fake();b["jee_visual_preflight"]["handoff_type"]="precision_restore"
  with self.assertRaisesRegex(ValueError,"edited copy"):inspect(b,r)
 def test_bound_labels_keep_origins(self):
  d=copy.deepcopy(SPEC);d["label_mode"]="bound"
  x=svg(d)
  self.assertIn('text-anchor="end"',x);self.assertIn('>85%<',x)
  self.assertIn('35',x)
if __name__=="__main__":unittest.main()
