import unittest
from blind_scores import summarize


class BlindScoreTests(unittest.TestCase):
    def setUp(self):
        self.cases = {"x": [dict(candidate_id=k, label=k, sha256=k*64) for k in "ab"]}
        self.votes = {v: {"x": dict(pick=k, items={t:dict(art=9.9, scores=[10,9.9]) for t in "ab"})}
                      for v,k in zip("12","ab")}

    def calc(self):
        return summarize(self.cases, self.votes, 9.9, ["evidence","scale"])["cases"]["x"]

    def test_no_rounding_or_tie_break(self):
        self.votes["1"]["x"]["items"]["a"]["scores"][1]=9.89
        out=self.calc()
        self.assertEqual(out["most_picked"], ["a","b"])
        self.assertEqual(out["items"]["a"]["missed"], ["scale"])
        self.assertTrue(out["items"]["b"]["passed"])

    def test_art_is_independent(self):
        self.votes["2"]["x"]["items"]["b"]["art"]=7
        item=self.calc()["items"]["b"]
        self.assertFalse(item["passed"])
        self.assertEqual(item["mean"],9.95)

    def test_missing_vote(self):
        del self.votes["1"]["x"]["items"]["a"]
        with self.assertRaises(ValueError): self.calc()

    def test_nan_and_out_of_range(self):
        for v in [float("nan"),None,True,10.1,-1]:
            self.votes["1"]["x"]["items"]["b"]["art"]=v
            with self.assertRaises(ValueError): self.calc()

    def test_ambiguous_render(self):
        self.cases["x"][1]["sha256"]="a"*64
        with self.assertRaises(ValueError): self.calc()
