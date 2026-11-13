import copy,unittest
from design_composition import resolve_design_control,apply_design_control
class ProjectionTests(unittest.TestCase):
 def fixture(self):
  core={'facts':{'a':{'value':42,'unit':'家'},'b':{'value':12,'unit':'万元'}},'contexts':{'scope':'历史快照，非预测'},'required_context':['scope']}
  d={'core_content':core,'sources':{'x':'example'},'pages':[{'id':'p','components':[{'id':'c','type':'primitives','ops':[{'id':'v','kind':'text','text':'42 家'},{'id':'ctx','kind':'text','text':'历史快照，非预测'},{'id':'title','kind':'text','text':'作者结论'}]}]}],
  'content_projection':{'bindings':[{'fact_id':'a','target':{'page_id':'p','component_id':'c','op_id':'v'}},{'context_id':'scope','target':{'page_id':'p','component_id':'c','op_id':'ctx'}}]}}
  return d
 def control(self,d='D1',l=None):return resolve_design_control({'purpose':'report','style':'custom','density':d,'reason':'authored','reading_load':l})
 def apply(self,d,v):return apply_design_control(d,self.control(),{('custom','D1'):v})
 def test_correct_and_unverified(self):
  d=self.fixture();r=self.apply(d,d)['design_control_receipt']
  self.assertEqual(r['verified_fact_ids'],['a']);self.assertEqual(len(r['unverified_texts']),1)
 def test_wrong_fact_rejected(self):
  d=self.fixture();v=copy.deepcopy(d);v['pages'][0]['components'][0]['ops'][0]['text']='43 家'
  with self.assertRaisesRegex(ValueError,'differs'):self.apply(d,v)
 def test_missing_context_rejected(self):
  d=self.fixture();v=copy.deepcopy(d);v['content_projection']['bindings'].pop()
  with self.assertRaisesRegex(ValueError,'Required context'):self.apply(d,v)
 def test_unknown_fact_rejected(self):
  d=self.fixture();v=copy.deepcopy(d);v['content_projection']['bindings'][0]['fact_id']='unknown'
  with self.assertRaisesRegex(ValueError,'Unknown fact'):self.apply(d,v)
 def test_ambiguous_object_rejected(self):
  d=self.fixture();v=copy.deepcopy(d);v['pages'][0]['components'][0]['ops'].append(copy.deepcopy(v['pages'][0]['components'][0]['ops'][0]))
  with self.assertRaisesRegex(ValueError,'ambiguous'):self.apply(d,v)
 def test_density_load_independent(self):
  self.assertIsNone(self.control('D5')['reading_load']);self.assertEqual(self.control('D1','L5')['reading_load'],'L5')
  with self.assertRaises(ValueError):self.control('L1')
  with self.assertRaises(ValueError):self.control('D1','D5')
 def test_more_facts_allowed_same_source(self):
  d=self.fixture();v=copy.deepcopy(d)
  v['pages'][0]['components'][0]['ops'].append({'id':'b','kind':'text','text':'12 万元'})
  v['content_projection']['bindings'].append({'fact_id':'b','target':{'page_id':'p','component_id':'c','op_id':'b'}})
  r=apply_design_control(d,self.control('D5','L2'),{('custom','D5'):v})
  self.assertEqual(r['design_control_receipt']['verified_fact_ids'],['a','b'])
 def test_charts_fail_closed(self):
  d=self.fixture();v=copy.deepcopy(d);v['pages'][0]['components'].append({'type':'chart','id':'chart'})
  with self.assertRaisesRegex(ValueError,'unsupported'):self.apply(d,v)
 def test_unit_cannot_be_literal_omitted(self):
  d=self.fixture();v=copy.deepcopy(d);v['content_projection']['bindings'][0]['format']='{value} 家'
  with self.assertRaisesRegex(ValueError,'unit'):self.apply(d,v)
 def test_fact_source_change_rejected(self):
  d=self.fixture();v=copy.deepcopy(d);v['core_content']['facts']['a']['value']=43
  with self.assertRaisesRegex(ValueError,'core_content'):self.apply(d,v)
 def test_legacy_deprecated(self):
  c=self.control('standard');self.assertTrue(c['deprecated'])
  d=self.fixture();self.assertTrue(apply_design_control(d,c,{('custom','standard'):d})['design_control_receipt']['deprecated'])
if __name__=='__main__':unittest.main()
