import unittest
from chart_quality import audit
from unittest.mock import patch
class ChartQualityTests(unittest.TestCase):
 def deck(self,spec):return {'pages':[{'id':'p','components':[{'id':'c','type':'chart','spec':spec}]}]}
 def test_waterfall_reconciles(self):
  r=audit(self.deck({'kind':'waterfall','title':'Bridge','data':{'start':100,'changes':[{'name':'A','value':20},{'name':'B','value':-5}],'end':115}}));self.assertEqual(r['status'],'pass')
 def test_native_size_alias_warns_without_explicit_dimensions(self):
  spec={'kind':'bar','size':[900,250],'data':{'categories':['A'],'series':[{'name':'S','values':[1]}]}}
  self.assertTrue(any(f['code']=='native_chart_size_not_applied' for f in audit(self.deck(spec))['findings']))
  spec.update(width=900,height=250)
  self.assertFalse(any(f['code']=='native_chart_size_not_applied' for f in audit(self.deck(spec))['findings']))
 def test_waterfall_mismatch_fails(self):
  r=audit(self.deck({'kind':'waterfall','title':'Bridge','data':{'start':100,'changes':[{'name':'A','value':20}],'end':125}}));self.assertEqual(r['status'],'fail')
 def test_combo_requires_two_axes(self):
  r=audit(self.deck({'kind':'combo','title':'Combo','data':{'categories':['A'],'series':[]}}));self.assertEqual(r['status'],'fail')
 def test_distribution_requires_ordered_observed_stats(self):
  r=audit(self.deck({'kind':'distribution','title':'Distribution','data':{'stats':[{'name':'A','whisker_low':1,'q1':3,'median':2,'q3':4,'whisker_high':5}]}}));self.assertEqual(r['status'],'fail')
 def test_dense_category_labels_warn_for_overlap(self):
  cats=[f'Long category {i}' for i in range(30)]
  r=audit(self.deck({'kind':'line','title':'Dense trend','data':{'categories':cats,'series':[{'name':'A','values':list(range(30))}]}}))
  self.assertTrue(any(x['code']=='label_overlap_risk' for x in r['findings']))
 def test_distribution_outlier_must_be_outside_whiskers(self):
  r=audit(self.deck({'kind':'distribution','title':'Box','data':{'stats':[{'name':'A','whisker_low':1,'q1':2,'median':3,'q3':4,'whisker_high':6,'outliers':[5]}]}}))
  self.assertEqual(r['status'],'fail')
 def test_single_series_redundant_legend_warns(self):
  r=audit(self.deck({'kind':'line','title':'Trend','show_legend':True,'data':{'categories':['A'],'series':[{'name':'x','values':[1]}]}}));self.assertEqual(r['status'],'warn')
 def test_series_contrast_uses_page_background(self):
  spec={'kind':'line','title':'Dark chart','colors':['#8BE9E2'],'data':{'categories':['A'],'series':[{'name':'A','values':[1]}]}}
  r=audit({'pages':[{'id':'p','background':'#0C1424','components':[{'id':'c','type':'chart','spec':spec}]}]})
  self.assertEqual(r['status'],'pass')
 def test_square_ring_not_rectangular_aspect_warning(self):
  for kind in ('pie','doughnut'):
   with self.subTest(kind=kind):
    r=audit(self.deck({'kind':kind,'title':'Share','size':[400,400],'data':{'categories':['A','B'],'series':[{'name':'Share','values':[75,25]}]}}))
    self.assertFalse(any(x['code']=='plot_aspect_ratio' for x in r['findings']))
 def test_rectangular_chart_aspect_warning_retained(self):
  r=audit(self.deck({'kind':'bar','title':'Compare','size':[400,400],'data':{'categories':['A','B'],'series':[{'name':'Value','values':[75,25]}]}}))
  self.assertTrue(any(x['code']=='plot_aspect_ratio' for x in r['findings']))


 def semantic_audit(self,kind,contract=None,declared=True,**extra):
  spec={'kind':kind,'title':'Semantic check','data':{},**extra}
  if declared:spec['semantic_contract']=contract
  with patch('engine.component',return_value=([],{})):
   return audit(self.deck(spec))
 def test_composition_rejects_false_denominator(self):
  for kind in ('pie','doughnut','treemap','waffle','sunburst'):
   with self.subTest(kind=kind):
    self.assertEqual(self.semantic_audit(kind,dict(denominator_known=False,whole_defined=True,components_disjoint=True))['status'],'fail')
 def test_composition_rejects_undefined_whole_and_overlap(self):
  for key in ('whole_defined','components_disjoint'):
   c=dict(denominator_known=True,whole_defined=True,components_disjoint=True);c[key]=False
   self.assertEqual(self.semantic_audit('pie',c)['status'],'fail')
 def test_contract_rejects_non_object(self):
  for c in (None,[],False,'false',1):
   self.assertEqual(self.semantic_audit('pie',c)['status'],'fail')
 def test_contract_requires_strict_booleans(self):
  for key in ('denominator_known','whole_defined','components_disjoint','comparison_compatible','multiple_units','normalized'):
   for value in ('false',0,1):
    with self.subTest(key=key,value=value):
     r=self.semantic_audit('stacked',{key:value})
     self.assertTrue(any(x['code']=='invalid_semantic_boolean' for x in r['findings']))
 def test_targets_reject_incompatible_comparison_or_units(self):
  for kind in ('progress','gauge','doughnut'):
   for c in ({'comparison_compatible':False,'multiple_units':False},{'comparison_compatible':True,'multiple_units':True}):
    self.assertEqual(self.semantic_audit(kind,dict(c,task='target'))['status'],'fail')
 def test_unknown_target_semantics_warn(self):
  for kind in ('progress','gauge','doughnut'):
   self.assertEqual(self.semantic_audit(kind,{'task':'target'})['status'],'warn')
 def test_plain_absolute_stacked_not_denominator_limited(self):
  self.assertEqual(self.semantic_audit('stacked',dict(denominator_known=False,whole_defined=False,components_disjoint=False))['status'],'pass')
 def test_normalized_or_part_whole_stacked_is_limited(self):
  for extra in ({'task':'part_to_whole'},{'normalized':True}):
   self.assertEqual(self.semantic_audit('stacked',{'denominator_known':False},**extra)['status'],'fail')
  self.assertEqual(self.semantic_audit('stacked',{'normalized':True,'denominator_known':False})['status'],'fail')
 def test_legacy_contract_absent_keeps_status_and_reports_limit(self):
  r=self.semantic_audit('pie',declared=False)
  self.assertEqual(r['status'],'pass')
  self.assertTrue(any('not verified' in limit for limit in r['limits']))
 def test_valid_composition_and_target_pass(self):
  self.assertEqual(self.semantic_audit('pie',dict(denominator_known=True,whole_defined=True,components_disjoint=True))['status'],'pass')
  self.assertEqual(self.semantic_audit('doughnut',dict(task='target',comparison_compatible=True,multiple_units=False))['status'],'pass')
 def test_unknown_composition_warns(self):
  self.assertEqual(self.semantic_audit('pie',{})['status'],'warn')

 def test_spec_target_and_normalized_false_compatibility(self):
  self.assertEqual(self.semantic_audit('doughnut',dict(comparison_compatible=True,multiple_units=False),task='target')['status'],'pass')
  self.assertEqual(self.semantic_audit('stacked',{'denominator_known':False},normalized=False)['status'],'pass')
 def test_spec_normalized_requires_boolean(self):
  for value in ('false',0,1):
   self.assertEqual(self.semantic_audit('stacked',{},normalized=value)['status'],'fail')

 def test_contract_null_flags_are_unknown_not_invalid(self):
  for key in ('denominator_known','whole_defined','components_disjoint','comparison_compatible','multiple_units','normalized'):
   with self.subTest(key=key):
    r=self.semantic_audit('stacked',{key:None})
    self.assertEqual(r['status'],'warn')
    self.assertFalse(r['charts'][0]['issues'])
    self.assertTrue(any(x['code']=='semantic_unknown' for x in r['findings']))
  c=dict(denominator_known=None,whole_defined=True,components_disjoint=True)
  self.assertEqual(self.semantic_audit('pie',c)['status'],'warn')
  self.assertEqual(self.semantic_audit('doughnut',dict(task='target',comparison_compatible=None,multiple_units=False))['status'],'warn')

 def test_declared_target_bullet_semantics(self):
  data={'rows':[{'name':'A','actual':50,'target':100,'ranges':[50,100]}]}
  for contract in (dict(task='target',comparison_compatible=False,multiple_units=False),dict(task='target',comparison_compatible=True,multiple_units=True)):
   self.assertEqual(self.semantic_audit('bullet',contract,data=data)['status'],'fail')
  for contract in ({'task':'target'},dict(task='target',comparison_compatible=None,multiple_units=None)):
   r=self.semantic_audit('bullet',contract,data=data)
   self.assertEqual(r['status'],'warn')
   self.assertTrue(any(x['code']=='semantic_unknown' for x in r['findings']))
  self.assertEqual(self.semantic_audit('bullet',dict(task='target',comparison_compatible=True,multiple_units=False),data=data)['status'],'pass')
 def test_ordinary_bullet_preserves_compatibility(self):
  data={'rows':[{'name':'A','actual':50,'target':100,'ranges':[50,100]}]}
  self.assertEqual(self.semantic_audit('bullet',declared=False,data=data)['status'],'pass')
  self.assertEqual(self.semantic_audit('bullet',dict(comparison_compatible=False,multiple_units=True),data=data)['status'],'pass')

 def test_safe_table_and_count_bar_fallback_not_denominator_limited(self):
  c=dict(task='part_to_whole',denominator_known=False,whole_defined=False,components_disjoint=False)
  for kind in ('table_chart','bar'):
   with self.subTest(kind=kind):
    data={'categories':['A','B'],'series':[{'name':'Count','values':[10,20]}]}
    self.assertEqual(self.semantic_audit(kind,c,data=data)['status'],'pass')
  self.assertEqual(self.semantic_audit('table_chart',dict(c,normalized=True))['status'],'pass')
 def test_normalized_supported_series_are_denominator_limited(self):
  for kind in ('bar','column','area','stacked'):
   data={'categories':['A','B'],'series':[{'name':'Count','values':[10,20]}]}
   r=self.semantic_audit(kind,{'denominator_known':False},normalized=True,data=data)
   self.assertTrue(any(x['code']=='semantic_incompatible' for x in r['findings']))

if __name__=='__main__':unittest.main(verbosity=2)






