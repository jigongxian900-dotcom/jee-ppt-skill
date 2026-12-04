import unittest,copy
from growth_composition import compose,tick_label

def fixture(n=5):
 return dict(id='test',eyebrow='Test',period='Synthetic data',title='Growth sources',unit='units',contribution_label='Share of total growth',chart_title='Change',baseline_label='Previous',current_label='Current',growth_label='Growth',metric_label='Quality',metric_format='{:.0f}%',total_label='Total',footnote='Synthetic test data',source_id='synthetic',digits=2,rows=[dict(name=f'Group {i+1}',previous=100+40*i,current=130+45*i,metric=80+i) for i in range(n)])

class GrowthTests(unittest.TestCase):
 def test_rows_and_geometry(self):
  for n in range(2,7):
   page,c=compose(fixture(n));ops={x['id']:x for x in page['components'][0]['ops']}
   self.assertEqual(len(c['rows']),n)
   for i,r in enumerate(c['rows']):
    self.assertAlmostEqual(ops[f'previous{i}']['w']+ops[f'delta{i}']['w'],r['current']/c['scale_max']*672)
 def test_derived_contribution(self):
  s=fixture();_,c=compose(s)
  ds=sorted([r['current']-r['previous'] for r in s['rows']],reverse=True)
  self.assertAlmostEqual(c['contribution'],sum(ds[:2])/sum(ds)*100)
 def test_fractional_ticks(self):
  self.assertEqual([tick_label(i,2.5) for i in range(5)],['0.0','2.5','5.0','7.5','10.0'])
  self.assertEqual([tick_label(i,.025) for i in range(5)],['0.000','0.025','0.050','0.075','0.100'])
  self.assertEqual(tick_label(4,250000),'1,000,000')
 def test_decline_zero_and_nonfinite(self):
  for field,value in [('previous',0),('current',1),('metric',float('nan'))]:
   s=fixture();s['rows'][0][field]=value
   with self.assertRaises(ValueError):compose(s)
 def test_scope_guards(self):
  for n in [1,7]:
   with self.assertRaises(ValueError):compose(fixture(n))
  s=fixture();s['rows'][0]['name']='A very long category name that should require another composition'
  with self.assertRaises(ValueError):compose(s)
  s=fixture();s['rows'][0]['name']=s['rows'][1]['name']
  with self.assertRaises(ValueError):compose(s)
 def test_color_does_not_change_geometry(self):
  s=fixture();p,_=compose(s);s['theme']=dict(accent='#087F8C',background='#F8FAFC');q,_=compose(s)
  a=p['components'][0]['ops'];b=q['components'][0]['ops']
  for x,y in zip(a,b):
   for key in ['x','y','w','h','text']:self.assertEqual(x.get(key),y.get(key))

if __name__=='__main__':unittest.main()
