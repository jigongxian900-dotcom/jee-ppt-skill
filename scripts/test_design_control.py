import copy,unittest
from design_composition import resolve_design_control,apply_design_control
class ControlTests(unittest.TestCase):
 def choices(self):return dict(purpose='经营复盘',style='custom-editorial-27',density='standard',reason='同口径比较')
 def deck(self):return dict(core_content={'value':42,'unit':'家','qualifier':'历史快照'},sources={'s':{'value':42}},pages=[{'id':'p','components':[{'id':'c','type':'primitives','ops':[{'id':'t','kind':'text','text':'42家 · 历史快照','x':20,'color':'#123456'}]}]}])
 def test_recommendation_not_approval(self):
  r=resolve_design_control(self.choices());self.assertFalse(r['approved']);self.assertEqual(r['source'],'recommendation')
 def test_inheritance_and_override(self):
  r=resolve_design_control(self.choices(),{'density':'rich'},dict(style='unique-brand',density='concise'))
  self.assertEqual((r['style'],r['density']),('unique-brand','rich'));self.assertTrue(r['approved'])
  self.assertEqual(r['field_sources']['style'],'confirmed');self.assertEqual(r['field_sources']['density'],'current_override')
 def test_arbitrary_style_and_bad_density(self):
  r=resolve_design_control(self.choices(),{'style':'非模板/实验99','density':'rich'});self.assertTrue(r['approved'])
  with self.assertRaises(ValueError):resolve_design_control(self.choices(),{'density':'tiny'})
 def test_select_preserves_source(self):
  d=self.deck();v=copy.deepcopy(d);v['pages'][0]['components'][0]['ops'][0]['x']=100
  c=resolve_design_control(self.choices());out=apply_design_control(d,c,{('custom-editorial-27','standard'):v})
  self.assertEqual(out['pages'][0]['components'][0]['ops'][0]['x'],100);self.assertEqual(d['pages'][0]['components'][0]['ops'][0]['x'],20)
  self.assertFalse(out['design_control_receipt']['approved'])
 def test_missing_variant(self):
  with self.assertRaisesRegex(ValueError,'not authored'):apply_design_control(self.deck(),self.choices(),{})
 def test_core_fact_change_rejected(self):
  d=self.deck();v=copy.deepcopy(d);v['core_content']['unit']='万元'
  with self.assertRaisesRegex(ValueError,'core_content'):apply_design_control(d,self.choices(),{'custom-editorial-27::standard':v})
 def test_copied_core_cannot_hide_text_drift(self):
  d=self.deck();v=copy.deepcopy(d);v['pages'][0]['components'][0]['ops'][0]['text']='43家'
  with self.assertRaisesRegex(ValueError,'text/data/source'):apply_design_control(d,self.choices(),{'custom-editorial-27::standard':v})
 def test_chart_number_drift_rejected(self):
  d=self.deck();d['pages'][0]['components'].append({'id':'k','type':'kpi','spec':{'value':42,'unit':'家'}});v=copy.deepcopy(d);v['pages'][0]['components'][1]['spec']['value']=43
  with self.assertRaises(ValueError):apply_design_control(d,self.choices(),{'custom-editorial-27::standard':v})

 def anchored(self):
  d=self.deck();d['core_content']['required_texts']=['42','家','历史快照'];return d
 def apply(self,d,v):return apply_design_control(d,self.choices(),{'custom-editorial-27::standard':v})
 def test_required_text_delete_or_change_rejected(self):
  for text in ('42家','43家 · 历史快照'):
   d=self.anchored();v=copy.deepcopy(d);v['pages'][0]['components'][0]['ops'][0]['text']=text
   with self.assertRaisesRegex(ValueError,'Required text missing'):self.apply(d,v)
 def test_required_text_source_also_checked(self):
  d=self.anchored();d['pages'][0]['components'][0]['ops'][0]['text']='42家';v=copy.deepcopy(d)
  v['pages'][0]['components'][0]['ops'][0]['text']='42家 · 历史快照'
  with self.assertRaisesRegex(ValueError,'source'):self.apply(d,v)
 def test_merged_labels_and_additional_explanation_allowed(self):
  d=self.anchored();d['pages'][0]['components'][0]['ops']=[{'kind':'text','text':x} for x in ['42','家','历史快照']]
  v=copy.deepcopy(d);v['pages'][0]['components'][0]['ops']=[{'kind':'text','text':'42家 · 历史快照'},{'kind':'text','text':'新增有据说明与不同方向名'}]
  out=self.apply(d,v);self.assertEqual(out['design_control_receipt']['text_check_mode'],'required_texts')
 def test_invalid_required_texts_rejected(self):
  for anchors in ([],[''],['   '],[42],'42'):
   d=self.anchored();d['core_content']['required_texts']=anchors
   with self.assertRaisesRegex(ValueError,'nonempty'):self.apply(d,copy.deepcopy(d))
 def test_anchors_do_not_relax_data_or_sources(self):
  d=self.anchored();d['pages'][0]['components'].append({'type':'kpi','spec':{'value':42,'unit':'家'}})
  for kind in ('data','sources'):
   v=copy.deepcopy(d)
   if kind=='data':v['pages'][0]['components'][1]['spec']['value']=43
   else:v['sources']['s']['value']=43
   with self.assertRaisesRegex(ValueError,'data/source'):self.apply(d,v)

if __name__=='__main__':unittest.main()
