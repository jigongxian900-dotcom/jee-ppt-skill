import unittest
from factor_requirements import factor_bridge,remaining_requirement
class Tests(unittest.TestCase):
 def test_ordered_identity(self):
  for args in [(50542,1877.3903622354,43669,2581.6036587556),(2,3,4,5),(4,5,2,3),(0,0,4,5)]:
   for order in ['a_then_b','b_then_a']:
    r=factor_bridge(*args,order=order);self.assertAlmostEqual(r['start']+sum(v['value'] for v in r['changes']),r['end'],places=5)
 def test_order_changes_effects(self):
  a=factor_bridge(2,3,4,5,order='a_then_b');b=factor_bridge(2,3,4,5,order='b_then_a')
  self.assertNotEqual(a['changes'],b['changes']);self.assertEqual(a['end'],b['end'])
 def test_refuse_invalid(self):
  for v in [True,float('nan'),-1]:
   with self.assertRaises(ValueError):factor_bridge(v,2,3,4,order='a_then_b')
 def test_remaining_is_requirement(self):
  r=remaining_requirement(45154123.0053,49492800,cutoff='2026-10-26',period_end='2026-10-31')
  self.assertEqual(r['remaining_complete_days'],5);self.assertAlmostEqual(r['required_per_day'],867735.39894)
 def test_end_and_overachieved(self):
  self.assertIsNone(remaining_requirement(1,2,cutoff='2026-10-31',period_end='2026-10-31')['required_per_day'])
  self.assertEqual(remaining_requirement(3,2,cutoff='2026-10-26',period_end='2026-10-31')['required_per_day'],0)
if __name__=='__main__':unittest.main()
