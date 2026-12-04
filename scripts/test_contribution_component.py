import unittest
from contribution_component import contribution_component

class ContributionTests(unittest.TestCase):
    def test_cross_data(self):
        for values in ([-40,-20,120],[-14,-15,104],[40,20,-120],[1,2,3],[-1,-2,-3],[0,0,0],[0,4,-3],[.001,-.002,0],[100000,-1,5]):
            with self.subTest(values=values):
                c=contribution_component([{'label':f'组{i}','value':v} for i,v in enumerate(values)])
                m=c['contribution_metadata'];ops={o['id']:o for o in c['ops']}
                self.assertAlmostEqual(m['net_change'],sum(values))
                for i,v in enumerate(values):
                    t=ops[f'value-{i}']
                    if v<0:self.assertLessEqual(t['x']+t['w'],ops[f'bar-{i}']['x'])
                    if v>0:self.assertGreaterEqual(t['x'],ops[f'bar-{i}']['x']+ops[f'bar-{i}']['w'])
                    if v:self.assertAlmostEqual(ops[f'bar-{i}']['w'],abs(v)*m['scale'])
                    else:self.assertNotIn(f'bar-{i}',ops)
                for o in c['ops']:
                    self.assertGreaterEqual(o['x'],0);self.assertLessEqual(o['x']+o['w'],901)
                    self.assertGreaterEqual(o['y'],0);self.assertLessEqual(o['y']+o['h'],400)
    def test_reject_invalid(self):
        for v in (True,'3',float('nan'),float('inf')):
            with self.assertRaises(ValueError):contribution_component([{'label':'A','value':v}])
        for rows in ([],[{'label':'A','value':1}]*2,[{'label':'long'*100,'value':1}]):
            with self.assertRaises(ValueError):contribution_component(rows)
    def test_tiny_values_refused(self):
        with self.assertRaises(ValueError):contribution_component([{'label':'A','value':1e-310}])
    def test_bounds(self):
        with self.assertRaises(ValueError):contribution_component([{'label':'A','value':1}],size=(400,50))

if __name__=='__main__': unittest.main()

