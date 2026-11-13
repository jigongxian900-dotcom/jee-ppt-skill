import unittest,math,tempfile
from pathlib import Path
from kpi_card_ops import render_card,semantic_icon_ops,label_ops
from engine import _kpi,component
class Cards(unittest.TestCase):
 def spec(self,**kw):
  return dict(presentation='card',icon='wallet',title='GMV',value=120,target=100,comparison='target',width=480,height=320,**kw)
 def test_legacy_unchanged(self):
  a=_kpi({'value':10,'title':'x'},[0,0],'#123456')
  self.assertEqual([q['id'] for q in a],['kpi--title','kpi--value']);self.assertEqual(a[1]['text'],'10')
  self.assertEqual(a,_kpi({'value':10,'title':'x','presentation':'legacy'},[0,0],'#123456'))
 def test_no_invented_missing(self):
  for s in ({'value':None,'target':100,'comparison':'target'},{'value':10,'comparison':'target'},{'value':10,'comparison':'none'}):
   a=render_card(s,[0,0]);self.assertFalse(any(q['id'].endswith('actual-bar') for q in a))
  self.assertEqual(next(q['text'] for q in render_card({'value':None,'display_value':'999'},[0,0]) if q['id'].endswith('--value')),'—')
 def test_common_zero_and_over_target(self):
  a=render_card(self.spec(),[20,30]);b=next(q for q in a if q['id'].endswith('actual-bar'));m=next(q for q in a if q['id'].endswith('reference-mark'))
  self.assertGreater(b['x']+b['w'],m['commands'][0][1]);self.assertLess(b['w'],428);self.assertEqual(b['x'],46)
 def test_lower_is_not_completion(self):
  s=self.spec(direction='lower');a=render_card(s,[0,0]);txt=' '.join(q.get('text','') for q in a)
  self.assertIn('未达标',txt);self.assertNotIn('%',txt)
  s['value']=80;a=render_card(s,[0,0]);self.assertIn('目标 ≤', ' '.join(q.get('text','') for q in a))
 def test_baseline_no_target_claim(self):
  a=render_card({'value':80,'baseline':100,'comparison':'baseline'},[0,0])
  self.assertIn('基准 100',' '.join(q.get('text','') for q in a));self.assertNotIn('达标',' '.join(q.get('text','') for q in a))
 def test_invalid(self):
  for s in ({'value':True},{'value':float('nan')},{'target':float('inf')},{'width':200},{'height':200},{'direction':'up'},{'icon':'emoji'},{'theme':{'accent':'red'}},{'comparison':'sparkline'}):
   with self.subTest(s=s),self.assertRaises(ValueError):render_card(s,[0,0])
 def test_icons_scale_and_identity(self):
  for name in ('wallet','receipt','users','target','bag','return','calendar','document','trend'):
   a=semantic_icon_ops(name,[10,20],24);b=semantic_icon_ops(name,[10,20],48)
   self.assertTrue(all(q['kind']=='path' and q['fill'] is None for q in a))
   self.assertEqual(b[0]['width'],2*a[0]['width'])
   self.assertAlmostEqual(b[0]['commands'][0][1]-10,2*(a[0]['commands'][0][1]-10))
 def test_zero_negative_theme(self):
  a=render_card({'value':0,'target':0,'comparison':'target'},[0,0]);self.assertFalse(any(q['id'].endswith('actual-bar') for q in a))
  a=render_card({'value':-2,'target':1,'comparison':'target','theme':{'font':'Noto Serif SC','number_font':'Arial'}},[0,0]);self.assertFalse(any(q['id'].endswith('actual-bar') for q in a))
  self.assertTrue(all(q['font'] in ('Noto Serif SC','Arial') for q in a if q['kind']=='text'))
 def test_native_export(self):
  from native_pptx import build
  from pptx import Presentation
  from build import svg
  from engine import compile_page
  p={'id':'a','title':'a','components':[{'id':'metric','type':'kpi','at':[10,10],'spec':self.spec()}]}
  d={'size':[600,400],'pages':[p]}
  with tempfile.TemporaryDirectory() as td:
   f=Path(td)/'a.pptx';build(d,f);prs=Presentation(f)
   self.assertGreater(len(prs.slides[0].shapes),10)
   self.assertFalse(any(s.shape_type==13 for s in prs.slides[0].shapes))
   self.assertIn('120',svg(compile_page(p,[600,400])))
 def test_wide_hero_dark_theme_and_reference_position(self):
  s=self.spec(variant='hero',theme={'surface':'#25101B','ink':'#FFF9F3','muted':'#E1CED7','line':'#684354'})
  s.update(width=975,height=300,delta_label='源给定 +8.0%')
  a=render_card(s,[50,230]);v=next(q for q in a if q['id'].endswith('--value'));b=next(q for q in a if q['id'].endswith('actual-bar'))
  self.assertGreater(b['x'],v['x']+v['w']);self.assertEqual(v['color'],'#FFF9F3')
  self.assertEqual(v['size'],90)
  self.assertTrue(all(q['x']>=50 and q['x']+q['w']<=1025.01 for q in a if q['kind']=='text'))
 def test_badge_unit_and_baseline_bars(self):
  s={'icon':'users','value':199.6,'display_value':'199.6','unit':'万人','baseline':180,'comparison':'baseline','reference_label':'原稿反算','width':363,'height':300}
  a=render_card(s,[0,0]);ids={q['id'].split('--')[-1] for q in a}
  self.assertTrue({'icon-badge','actual-bar','baseline-bar','unit'}<=ids);self.assertNotIn('reference-mark',ids)
  bars=[q for q in a if q['id'].endswith(('actual-bar','baseline-bar'))]
  self.assertEqual(bars[0]['x'],bars[1]['x']);self.assertAlmostEqual(bars[0]['w']/bars[1]['w'],199.6/180)
  u=next(q for q in a if q['id'].endswith('--unit'));self.assertEqual(u['size'],20);self.assertLessEqual(u['x']+u['w'],363)
 def test_warning_pill(self):
  a=render_card({'value':80,'target':100,'comparison':'target','theme':{'warning':'#9B4D2F'}},[0,0])
  p=next(q for q in a if q['id'].endswith('status-pill'));self.assertEqual(p['fill'],'#9B4D2F')
 def test_attainment_only_for_positive_higher_target(self):
  a=render_card(dict(value=1286.3,target=1200,comparison='target',variant='hero',width=975,height=300),[0,0])
  self.assertEqual(next(q['text'] for q in a if q['id'].endswith('--attainment')),'107.2%')
  a=render_card(dict(value=8.4,target=9,comparison='target',direction='lower',variant='hero',width=975,height=300),[0,0])
  self.assertFalse(any(q['id'].endswith('--attainment') for q in a))
 def test_no_unspecified_semantic_icon(self):
  for s in ({'value':12},{'value':12,'icon':None}):
   self.assertFalse(any('icon-' in q['id'] for q in render_card(s,[0,0])))
 def test_display_value_agrees_with_rounding(self):
  for value,shown in [(8.4,'9.5'),(1286.3,'1,28,6.3'),(1200,'1.2k')]:
   with self.subTest(value=value,shown=shown),self.assertRaises(ValueError):
    render_card({'value':value,'display_value':shown},[0,0])
  for value,shown in [(1286.3,'1,286.3'),(118.814,'118.81'),(118.806,'118.81'),(-12.34,'-12.3')]:
   with self.subTest(value=value,shown=shown):
    a=render_card({'value':value,'display_value':shown},[0,0])
    self.assertEqual(next(q['text'] for q in a if q['id'].endswith('--value')),shown)
  a=render_card({'value':None,'display_value':'unknown'},[0,0])
  self.assertEqual(next(q['text'] for q in a if q['id'].endswith('--value')),'—')
 def test_microchart_auto_preserves_comparisons(self):
  from kpi_card_ops import microchart_kind
  self.assertEqual(microchart_kind({'value':120,'target':100,'comparison':'target'}),'bullet')
  self.assertEqual(microchart_kind({'value':4,'baseline':5,'comparison':'baseline'}),'paired')
  self.assertEqual(microchart_kind({'value':4}),'none')
  self.assertEqual(microchart_kind({'value':4,'total':10}),'donut')
 def test_sparkline_requires_real_ordered_data(self):
  for seq in ({'labels':['a','b'],'values':[1,2]}, {'ordered':True,'labels':['a','b'],'values':[1,None]}, {'ordered':True,'labels':['a','a'],'values':[1,2]}):
   with self.assertRaises(ValueError):render_card({'value':2,'microchart':'sparkline','sequence':seq},[0,0])
  seq={'ordered':True,'labels':['Jan','Feb','Mar'],'values':[-2,0,3]}
  a=render_card({'value':3,'microchart':'sparkline','sequence':seq},[0,0])
  line=next(q for q in a if q['id'].endswith('sequence-line'))
  self.assertEqual(len(line['commands']),3);self.assertGreater(line['commands'][0][2],line['commands'][-1][2])
 def test_donut_never_clamps_or_accepts_lower_attainment(self):
  for spec in ({'value':101,'target':100,'comparison':'target'}, {'value':-1,'total':100}, {'value':1,'total':0}, {'value':8,'target':9,'comparison':'target','direction':'lower'}):
   with self.assertRaises(ValueError):render_card(dict(spec,microchart='donut'),[0,0])
  for value in (0,25,100):
   a=render_card({'value':value,'total':100,'microchart':'donut'},[0,0])
   sectors=[q for q in a if 'donut-sector' in q['id']]
   self.assertEqual(len(sectors),1 if value in (0,100) else 2)
   self.assertTrue(all(q['commands'][-1]==['Z'] for q in sectors))
 def test_new_visuals_export_native(self):
  from native_pptx import build
  from pptx import Presentation
  from build import svg
  from engine import compile_page
  specs=[{'value':25,'total':100,'microchart':'donut'}, {'value':3,'microchart':'sparkline','sequence':{'ordered':True,'labels':['A','B'],'values':[1,3]}}]
  for spec in specs:
   spec.update(presentation='card')
   page={'id':'micro','title':'micro','components':[{'id':'k','type':'kpi','spec':spec}]}
   with tempfile.TemporaryDirectory() as td:
    f=Path(td)/'test.pptx';build({'size':[600,400],'pages':[page]},f)
    self.assertTrue(len(Presentation(f).slides[0].shapes)>5)
    self.assertIn('<path',svg(compile_page(page,[600,400])))
 def test_open_target_period_is_not_final_failure(self):
  for value,expected in [(50,'尚未完成'),(100,'已完成目标')]:
   a=render_card({'value':value,'target':100,'comparison':'target','target_period':'open'},[0,0])
   self.assertEqual(next(q['text'] for q in a if q['id'].endswith('--status')),expected)
   self.assertNotIn('落后',' '.join(q.get('text','') for q in a))
  a=render_card({'value':50,'target':100,'comparison':'target'},[0,0])
  self.assertEqual(next(q['text'] for q in a if q['id'].endswith('--status')),'未达标')
  with self.assertRaises(ValueError):render_card({'value':50,'target_period':'unknown'},[0,0])
 def test_ids_unique(self):
  a,_=component({'id':'k','type':'kpi','spec':self.spec()})
  self.assertEqual(len(a),len({q['id'] for q in a}))
if __name__=='__main__':unittest.main()
