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
 def test_highlight_for_negative_column_disables_point_inversion(self):
  d=self.fixture()
  d['spec'].update(value_min=-100, point_colors={'实际':{'小型':'#B16A49'}})
  d['spec']['data']['series'][1]['values'][0]=-40
  with tempfile.TemporaryDirectory() as td:
   p=Path(td)/'x.pptx'
   build({'size':[1200,700],'pages':[{'id':'x','components':[d]}]},p)
   chart=Presentation(p).slides[0].shapes[0].chart
   self.assertEqual(chart.series[1]._element.xpath('c:dPt/c:invertIfNegative/@val'), ['0'])
   self.assertEqual(str(chart.series[1].points[0].format.fill.fore_color.rgb), 'B16A49')
 def test_preview_respects_declared_frame_and_axis_domain(self):
  d=self.fixture();d['spec']['value_max']=200;ops,_=component(d)
  title=next(o for o in ops if o['id']=='by-segment--chart-title');self.assertEqual(title['w'],900)
  bar=next(o for o in ops if o['id']=='by-segment--s0-bar1');self.assertAlmostEqual(bar['h'],(450-115)*100/200)
 def test_waterfall_first_connector_reaches_both_bars(self):
  d={'id':'cycle','type':'chart','at':[0,0],'spec':{'kind':'waterfall','data':{'start':4,'changes':[{'name':'排队','value':16},{'name':'审核','value':3}],'end':23}}};ops,_=component(d)
  get=lambda n:next(o for o in ops if o['id']=='cycle--'+n)
  line=get('connector-start');left=get('bar-0');right=get('bar-1');self.assertAlmostEqual(line['points'][0][0],left['x']+left['w']);self.assertAlmostEqual(line['points'][1][0],right['x'])

 def test_direct_line_projects_values_and_preserves_missing_period(self):
  spec = {'kind':'line','presentation':'direct','width':800,'height':240,
          'value_min':0,'value_max':120,'value_prefix':'¥','value_suffix':'M',
          'data':{'periods':['2021','2022','2023','2024','2025'],
                  'series':[{'name':'Sales','values':[12,48,None,96,108]}]}}
  chart = {'id':'precise','type':'chart','at':[100,130],'spec':spec}
  ops,_ = component(chart)
  by_id = {o['id']:o for o in ops}
  point = by_id['precise--point-1']
  self.assertEqual((point['x']+point['w']/2,point['y']+point['h']/2),(300,274))
  self.assertNotIn('precise--point-2',by_id)
  self.assertEqual([o['id'] for o in ops if o['kind']=='path'],
                   ['precise--segment-1','precise--segment-4'])
  label = by_id['precise--value-0']
  first_marker = by_id['precise--point-0']
  self.assertLess(label['y']+label['size'],first_marker['y']-12)
  self.assertEqual(by_id['precise--value-1']['text'],'¥48M')
  with tempfile.TemporaryDirectory() as td:
   file = Path(td)/'precise.pptx'
   build({'size':[1100,700],'pages':[{'id':'x','components':[chart]}]},file)
   shapes = {s.name:s for s in Presentation(file).slides[0].shapes}
   self.assertEqual(shapes['precise--value-1'].text,'¥48M')
   self.assertAlmostEqual(shapes['precise--point-1'].top/9525,269)
  spec['data']['series'][0]['values'][1] = 121
  with self.assertRaises(ValueError):
   component(chart)

 def test_paired_line_shares_scale_and_labels_gaps_in_native_and_preview(self):
  spec = {
   'title':'Active and total','kind':'line','presentation':'paired','width':800,'height':200,
   'value_min':0,'value_max':100,'value_ticks':[0,50,100],'difference_fill':'#F0E9EB','value_decimals':1,
   'end_labels':True,
   'data':{'categories':['Jan','Feb','Mar','Apr','May'],
           'series':[{'name':'Total','values':[90,95,95,100,100]},
                     {'name':'Active','values':[70,80,None,83,84]}]}
  }
  chart = {'id':'paired','type':'chart','at':[105,190],'spec':spec}
  scene,_ = component(chart)
  marks = {op['id']:op for op in scene}
  self.assertEqual([name for name in marks if '--gap-' in name],['paired--gap-0','paired--gap-3'])
  self.assertNotIn('paired--track-1-segment-3',marks)
  self.assertEqual([marks[f'paired--period-{i}']['text'] for i in range(5)], ['Jan','Feb','Mar','Apr','May'])
  self.assertEqual(marks['paired--track-1-value-1']['text'],'80.0')
  self.assertEqual(marks['paired--track-1-name']['text'],'Active')
  point = marks['paired--track-1-point-1']
  self.assertAlmostEqual(point['y']+point['h']/2,230)
  with tempfile.TemporaryDirectory() as td:
   file = Path(td)/'paired.pptx'
   build({'size':[1100,700],'pages':[{'id':'sample','components':[chart]}]},file)
   shapes = {shape.name:shape for shape in Presentation(file).slides[0].shapes}
   self.assertEqual(shapes['paired--track-1-value-1'].text,'80.0')
   self.assertAlmostEqual(shapes['paired--track-1-point-1'].top/9525,point['y'],places=3)
   self.assertIn('paired--gap-3',shapes)
  spec['data']['series'][1]['values'][1] = 101
  with self.assertRaisesRegex(ValueError,'shared value domain'):
   component(chart)

if __name__=='__main__':unittest.main()
