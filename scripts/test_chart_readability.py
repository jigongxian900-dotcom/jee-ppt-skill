import unittest
from engine import component
class ReadabilityTests(unittest.TestCase):
 def spec(self,n,show=False):return {'kind':'butterfly','show_value_labels':show,'data':{'categories':[str(i) for i in range(n)],'left':{'name':'Increase','values':[0]*n},'right':{'name':'Decrease','values':[-1]*n}}}
 def ops(self,s):return component({'id':'r','type':'chart','spec':s})[0]
 def test_default_five_eight(self):
  for n in (5,8):self.assertFalse(any('left-value' in o['id'] for o in self.ops(self.spec(n))))
 def test_optin_dense_rejected(self):
  for n in (8,100):
   with self.assertRaisesRegex(ValueError,'paginate'):self.ops(self.spec(n,True))
 def test_optin_zero_and_signed(self):
  texts=[o.get('text') for o in self.ops(self.spec(4,True))];self.assertIn('0',texts);self.assertIn('-1',texts)
 def test_long_values_rejected(self):
  s=self.spec(2,True);s['data']['left']['values']=[0.1234567890123456]*2
  with self.assertRaisesRegex(ValueError,'value label'):self.ops(s)
 def test_long_categories_rejected(self):
  s=self.spec(2,True);s['data']['categories'][0]='Very long category label'
  with self.assertRaisesRegex(ValueError,'category'):self.ops(s)
 def test_switch_boolean(self):
  s=self.spec(2);s['show_value_labels']='true'
  with self.assertRaises(ValueError):self.ops(s)
 def test_waterfall_decimal_ticks_zero(self):
  ops=self.ops({'kind':'waterfall','data':{'start':.08,'changes':[{'value':-.11},{'value':.015}]}})
  self.assertTrue(any(o['id'].endswith('zero-baseline') for o in ops));labels=[o['text'] for o in ops if o['kind']=='text' and 'axis-' in o['id']];self.assertEqual(len(labels),len(set(labels)));self.assertIn('0',labels)
if __name__=='__main__':unittest.main()
