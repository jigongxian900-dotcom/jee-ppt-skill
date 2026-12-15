import itertools
import unittest
from decision_frontier import frontier


class Thresholds(unittest.TestCase):
    def test_exhaustive_small_inputs(self):
        for values in itertools.product([-2,0,1],repeat=3):
            for i, floor, count, cap, step in itertools.product(
                    range(3),[-1,2],range(4),[0,1,5],[1,2,3]):
                got = frontier(values, i, cap, floor, count, step)
                valid = []
                for x in range(0,cap+1,step):
                    new = list(values)
                    new[i] += x
                    if sum(new) >= floor and sum(z>0 for z in new)>=count:
                        valid.append(x)
                self.assertEqual(got['minimum'], min(valid,default=None))
                self.assertEqual(got['reachable']['passes'], bool(valid))
                if got['previous']:
                    self.assertFalse(got['previous']['passes'])

    def test_invalid(self):
        for args in [([],0,1,1,0),([1],-1,1,1,0),([True],0,2,1,0),
                     ([0.1],0,2,1,0),([0],0,-1,1,0),([0],0,1,1,1,0)]:
            with self.assertRaises(ValueError):
                frontier(*args)

    def test_positive_count_can_be_unreachable(self):
        self.assertIsNone(frontier([-8,0,1],2,100,5,3)['minimum'])
