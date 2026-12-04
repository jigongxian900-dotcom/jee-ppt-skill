import unittest,math
from engine import _chart_ops,path_commands
class CircularPreviewTests(unittest.TestCase):
 def spec(self,kind='doughnut',vals=None):
  vals=vals if vals is not None else [512,283,257.2,141.5,92.6]
  return dict(kind=kind,width=495,height=500,plot_area=dict(x=0,y=0,w=1,h=1),legend=False,data_labels=False,colors=['#57102B','#E62B68','#F36B8C','#FF853E','#FFB372'],data=dict(categories=[str(i) for i in range(len(vals))],series=[dict(name='GMV',values=vals)]))
 def test_five_sectors_not_line_or_ticks(self):
  ops=_chart_ops(self.spec(),[40,275]);self.assertEqual(len(ops),5)
  for op in ops:self.assertEqual(op['kind'],'path');path_commands(op)
  self.assertEqual(ops[0]['commands'][0],['M',287.5,277.5])
  lastcurve=next(c for c in reversed(ops[0]['commands']) if c[0]=='C')
  self.assertAlmostEqual(lastcurve[-2],287.5,places=6);self.assertAlmostEqual(lastcurve[-1],401.25,places=6)
 def test_zero_and_full_circle(self):
  ops=_chart_ops(self.spec(vals=[0,1]),[0,0]);self.assertEqual(len(ops),1)
  self.assertEqual(sum(c[0]=='C' for c in ops[0]['commands']),16);path_commands(ops[0])
 def test_pie_closes_to_center(self):
  ops=_chart_ops(self.spec('pie',[1,1]),[0,0]);self.assertEqual(ops[0]['commands'][-2],['L',247.5,250.0])
 def test_two_doughnut_rings_are_concentric_and_independently_scaled(self):
  spec=self.spec(vals=[2,0])
  spec['data']['series'].append(dict(name='second',values=[0,1]))
  inner,outer=_chart_ops(spec,[0,0])
  self.assertEqual(inner['id'],'ring-0-sector-0')
  self.assertEqual(outer['id'],'ring-1-sector-1')
  self.assertEqual(inner['commands'][0],['M',247.5,64.375])
  self.assertEqual(outer['commands'][0][0],'M')
  self.assertAlmostEqual(outer['commands'][0][1],247.5)
  self.assertAlmostEqual(outer['commands'][0][2],2.5)
  self.assertEqual(sum(c[0]=='C' for c in outer['commands']),16)
  spec['kind']='pie'
  with self.assertRaises(ValueError):_chart_ops(spec,[0,0])
 def test_invalid_data_rejected(self):
  for vals in ([0,0],[-1,2],[float('nan'),2]):
   with self.assertRaises(ValueError):_chart_ops(self.spec(vals=vals),[0,0])
 def test_unsupported_options_fail_closed(self):
  for name in ('legend','data_labels'):
   s=self.spec();s[name]=True
   with self.assertRaises(ValueError):_chart_ops(s,[0,0])
if __name__=='__main__':unittest.main()
