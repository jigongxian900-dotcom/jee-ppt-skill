import copy
import unittest
from engine import component

class BumpContractTests(unittest.TestCase):
 def spec(self):
  return {'kind':'bump','title':'Synthetic rank change','data':{'categories':['Q1','Q2','Q3','Q4'],'items':[{'name':'A','ranks':[1,2,1,2]},{'name':'B','ranks':[2,1,2,1]}]}}
 def compile(self,spec=None):return component({'id':'bump','type':'chart','spec':spec or self.spec()})[0]
 def test_default_has_no_gridlines(self):
  self.assertFalse(any('guideline' in o['id'] for o in self.compile()))
 def test_explicit_subtle_grid_is_limited(self):
  s=self.spec();s['gridlines']='subtle'
  self.assertTrue(0<len([o for o in self.compile(s) if 'guideline' in o['id']])<=3)
 def test_gap_never_bridged(self):
  s=self.spec();s['data']['items'][0]['ranks']=[1,None,1,2]
  paths=[o for o in self.compile(s) if 'line-0' in o['id']]
  self.assertEqual(len(paths),1);self.assertEqual(len(paths[0]['points']),2)
  self.assertGreater(paths[0]['points'][0][0],500)
 def test_bad_lengths_and_rank_types_fail(self):
  for ranks in [[1,2],[1,2,0,1],[1,2,-1,1],[1,2,1.5,1],[True,2,1,2]]:
   with self.subTest(ranks=ranks):
    s=self.spec();s['data']['items'][0]['ranks']=ranks
    with self.assertRaises(ValueError):self.compile(s)
 def test_rank_one_is_above_rank_two(self):
  ops={o['id']:o for o in self.compile()}
  self.assertLess(ops['bump--pt-0-0']['y'],ops['bump--pt-1-0']['y'])
 def test_last_observation_not_reported_as_latest(self):
  s=self.spec();s['data']['items'][0]['ranks']=[1,2,None,None]
  label=next(o for o in self.compile(s) if o['id']=='bump--name-0')
  self.assertIn('截至Q2',label['text'])
 def test_unobserved_rank_not_invented(self):
  s=self.spec();s['data']['items'][0]['ranks']=[None,None,None,None]
  self.assertFalse(any('pt-0-' in o['id'] for o in self.compile(s)))
 def test_large_rank_subset_has_bounded_axis_labels(self):
  s=self.spec();s['data']['items'][0]['ranks']=[1,100000,200000,300000]
  ops=self.compile(s)
  self.assertLessEqual(len([o for o in ops if 'rank-label-' in o['id']]),5)
 def test_invalid_grid_mode_fails(self):
  s=self.spec();s['gridlines']='bold'
  with self.assertRaises(ValueError):self.compile(s)
 def test_tied_ranks_allowed_not_reordered(self):
  s=self.spec();s['data']['items'][0]['ranks']=[1,1,1,1];s['data']['items'][1]['ranks']=[1,1,1,1]
  ops={o['id']:o for o in self.compile(s)}
  self.assertEqual(ops['bump--pt-0-0']['y'],ops['bump--pt-1-0']['y'])

if __name__=='__main__':unittest.main(verbosity=2)
