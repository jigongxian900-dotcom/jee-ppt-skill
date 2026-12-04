import copy,json,sys,unittest
from pathlib import Path
from engine import component
from risk_detail import plan,specs,render
BASE={'kind':'bubble','detail_view':True,'size':[1540,700],'title':'风险分布与逐项明细','x_min':0,'x_max':5,'y_min':0,'y_max':4,'x_label':'进销比','y_label':'库存月数','size_label':'门店数','data':{'points':[{'label':'区域'+str(i+1),'x':.5+i*.6,'y':.5+i*.4,'size':10+i*8} for i in range(6)]}}
class RiskTests(unittest.TestCase):
 def test_domain_validation_legacy(self):
  with self.assertRaises(ValueError): component({'id':'x','type':'chart','spec':{'kind':'bubble','x_min':0,'x_max':1,'y_min':0,'y_max':1,'data':{'points':[{'x':2,'y':.5,'size':1}]}}})
 def test_domain_nonfinite(self):
  for v in (float('nan'),float('inf'),True):
   s=copy.deepcopy(BASE);s['x_max']=v
   with self.assertRaises(ValueError):plan(s)
 def test_negative_size(self):
  s=copy.deepcopy(BASE);s['data']['points'][0]['size']=-1
  with self.assertRaises(ValueError):plan(s)
 def test_coordinates_preserved(self):
  p=plan(BASE)
  for i,x,y,r in p['coords']:
   d=BASE['data']['points'][i]
   self.assertAlmostEqual(x,p['left']+d['x']/5*p['plot_w']);self.assertAlmostEqual(y,p['bottom']-d['y']/4*p['plot_h'])
 def test_area_encoding(self):
  p=plan(BASE);self.assertFalse(p['fixed'])
  self.assertAlmostEqual(p['coords'][0][3]**2/p['coords'][1][3]**2,10/18)
 def test_all_rows_pages_once(self):
  for w,h in ((960,540),(1280,720),(1600,900),(1920,1080)):
   s=copy.deepcopy(BASE);s['size']=[w,h];s['data']['points']=[{'label':'某个较长的经营区域名称'+str(i),'x':2,'y':2,'size':0 if i==0 else 10} for i in range(24)]
   before=copy.deepcopy(s);p=plan(s)
   self.assertEqual(sorted(r['index'] for page in p['pages'] for r in page),list(range(24)))
   self.assertTrue(p['fixed']);self.assertEqual(before,s)
   for sp in specs(s):
    ops=render(sp,[0,0]);self.assertTrue(any(o['id']=='risk-point0' for o in ops))
 def test_missing_kept(self):
  s=copy.deepcopy(BASE);s['data']['points'][0]['x']=None;p=plan(s)
  self.assertEqual(p['missing_rows'],[0]);self.assertEqual(len(p['coords']),5)
 def test_no_silent_pagination_drop(self):
  s=copy.deepcopy(BASE);s['data']['points']*=6
  p=plan(s);self.assertGreater(len(specs(s)),1)
  with self.assertRaises(ValueError):render(s,[0,0])
  s['detail_page']=len(p['pages'])
  with self.assertRaises(ValueError):render(s,[0,0])
if __name__=='__main__':
 unittest.main(verbosity=2)

