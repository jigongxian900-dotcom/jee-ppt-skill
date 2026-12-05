import unittest
from engine import component

def compile(spec):
    return component({'id':'case','type':'chart','spec':spec})[0]
def bar(ops,suffix):
    return next(o for o in ops if o['id'].endswith(suffix))

class HeldOutTests(unittest.TestCase):
    def test_margin_bridge_crosses_zero(self):
        # Synthetic holdout 1: operating contribution; no Indonesia values.
        ops=compile({'kind':'waterfall','value_decimals':1,'data':{'start':80.2,'changes':[{'name':'Cost','value':-110.7},{'name':'Recovery','value':15.5}],'end':-15.0}})
        self.assertGreater(bar(ops,'bar-3')['h'],0)
        self.assertAlmostEqual(bar(ops,'bar-0')['h']/bar(ops,'bar-3')['h'],80.2/15.0)
    def test_cash_bridge_negative_start_and_end(self):
        # Synthetic holdout 2: balance movement, both endpoints below zero.
        ops=compile({'kind':'waterfall','value_decimals':1,'data':{'start':-42.5,'changes':[{'name':'Collections','value':8.0},{'name':'Payment','value':-16.5}],'end':-51.0}})
        self.assertGreater(bar(ops,'bar-0')['h'],0)
        self.assertGreater(bar(ops,'bar-3')['h'],0)
        self.assertAlmostEqual(bar(ops,'bar-0')['h']/bar(ops,'bar-3')['h'],42.5/51)
    def test_custom_endpoint_label_keeps_the_end_bar(self):
        data = {'start': 0, 'changes': [{'name': 'Sales', 'value': 5}], 'end': 5}
        self.assertTrue(bar(compile({'kind': 'waterfall', 'data': data}), 'value-2'))
        ops = compile({'kind': 'waterfall', 'data': data, 'show_end_label': False})
        self.assertGreater(bar(ops, 'bar-2')['h'], 0)
        self.assertFalse(any(op['id'].endswith('value-2') for op in ops))
    def test_value_label_offset_preserves_waterfall_bar_geometry(self):
        spec = {'kind': 'waterfall', 'data': {'start': 4, 'changes': [{'name': 'Queue', 'value': 16}], 'end': 20}}
        original = compile(spec)
        spaced = compile(dict(spec, value_label_offset=12))
        self.assertEqual(bar(original, 'bar-1'), bar(spaced, 'bar-1'))
        self.assertEqual(bar(spaced, 'value-1')['y'], bar(original, 'value-1')['y'] - 12)
        with self.assertRaisesRegex(ValueError, 'value_label_offset'):
            compile(dict(spec, value_label_offset=-1))
    def test_rank_holdouts_same_shared_axis(self):
        for left,right in [([6,3],[-3,-1]),([18,0],[-9,-4.5])]:
            ops=compile({'kind':'butterfly','axis_max':20,'data':{'categories':['A','B'],'left':{'values':left},'right':{'values':right}}})
            self.assertAlmostEqual(bar(ops,'lb-0')['w']/bar(ops,'rb-0')['w'],2)
    def test_zero_rank(self):
        ops=compile({'kind':'butterfly','data':{'categories':['A'],'left':{'values':[0]},'right':{'values':[0]}}})
        self.assertEqual(bar(ops,'lb-0')['w'],0)
    def test_invalid_axis(self):
        for value in [0,-1,5,float('nan')]:
            with self.assertRaises(ValueError):compile({'kind':'butterfly','axis_max':value,'data':{'categories':['A'],'left':{'values':[6]},'right':{'values':[2]}}})
    def test_nan_rejected(self):
        with self.assertRaises(ValueError):compile({'kind':'butterfly','data':{'categories':['A'],'left':{'values':[float('nan')]},'right':{'values':[2]}}})
    def test_printed_residual_not_repaired(self):
        with self.assertRaises(ValueError):compile({'kind':'waterfall','data':{'start':10.1,'changes':[{'name':'A','value':2.2},{'name':'B','value':-.3}],'end':12.1}})
    def test_nonfinite_and_boolean_rejected(self):
        for value in [True,float('inf'),float('-inf'),'6']:
            with self.assertRaises(ValueError):compile({'kind':'butterfly','data':{'categories':['A'],'left':{'values':[value]},'right':{'values':[2]}}})
    def test_axis_scales_absolute_width(self):
        base={'kind':'butterfly','data':{'categories':['A'],'left':{'values':[6]},'right':{'values':[3]}}}
        a=compile(dict(base,axis_max=10));b=compile(dict(base,axis_max=20))
        self.assertAlmostEqual(bar(a,'lb-0')['w']/bar(b,'lb-0')['w'],2)
if __name__=='__main__':unittest.main(verbosity=2)
