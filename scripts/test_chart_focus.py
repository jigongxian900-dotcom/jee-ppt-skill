import unittest,copy,tempfile
from pathlib import Path
from engine import component
from native_pptx import build
from pptx import Presentation
class ChartFocusTests(unittest.TestCase):
 def fixture(self):return {'id':'by-segment','type':'chart','at':[100,100],'spec':{'kind':'column','width':900,'height':450,'data':{'categories':['小型','大型'],'series':[{'name':'目标','values':[80,100]},{'name':'实际','values':[40,90]}]},'colors':['#CCCCCC','#326C6C']}}
 def test_highlight_shared_svg_native_and_geometry_unchanged(self):
  base=self.fixture();focus=copy.deepcopy(base);focus['spec']['point_colors']={'实际':{'小型':'#B16A49'}}
  a,_=component(base);b,_=component(focus)
  for before,after in zip(a,b):self.assertEqual({k:v for k,v in before.items() if k!='color'},{k:v for k,v in after.items() if k!='color'})
  self.assertEqual(next(o for o in b if o['id']=='by-segment--s1-bar0')['color'],'#B16A49')
  with tempfile.TemporaryDirectory() as td:
   p=Path(td)/'x.pptx';build({'size':[1200,700],'pages':[{'id':'x','components':[focus]}]},p);chart=Presentation(p).slides[0].shapes[0].chart;self.assertEqual(str(chart.series[1].points[0].format.fill.fore_color.rgb),'B16A49')
 def test_unknown_highlight_is_rejected(self):
  d=self.fixture();d['spec']['point_colors']={'实际':{'不存在':'#B16A49'}}
  with self.assertRaises(ValueError):component(d)
 def test_preview_respects_declared_frame_and_axis_domain(self):
  d=self.fixture();d['spec']['value_max']=200;ops,_=component(d)
  title=next(o for o in ops if o['id']=='by-segment--chart-title');self.assertEqual(title['w'],900)
  bar=next(o for o in ops if o['id']=='by-segment--s0-bar1');self.assertAlmostEqual(bar['h'],(450-115)*100/200)
 def test_waterfall_first_connector_reaches_both_bars(self):
  d={'id':'cycle','type':'chart','at':[0,0],'spec':{'kind':'waterfall','data':{'start':4,'changes':[{'name':'排队','value':16},{'name':'审核','value':3}],'end':23}}};ops,_=component(d)
  get=lambda n:next(o for o in ops if o['id']=='cycle--'+n)
  line=get('connector-start');left=get('bar-0');right=get('bar-1');self.assertAlmostEqual(line['points'][0][0],left['x']+left['w']);self.assertAlmostEqual(line['points'][1][0],right['x'])
if __name__=='__main__':unittest.main()
