import unittest

from direction_divergence import compare


def direction(name, **tokens):
    return {"id": name, "tokens": tokens}


class DirectionDivergenceTests(unittest.TestCase):
    def test_palette_only_change_is_flagged(self):
        result = compare([
            direction("A", mode="editorial", composition="split", typography="serif", image_relation="fullbleed", density="high", palette="warm"),
            direction("B", mode="editorial", composition="split", typography="serif", image_relation="fullbleed", density="high", palette="cool")
        ])
        self.assertEqual(result["status"], "review_required")
        self.assertEqual(result["pairs"][0]["status"], "too_similar")

    def test_two_core_axes_are_enough_for_review_not_auto_approval(self):
        result = compare([
            direction("A", mode="editorial", composition="split", typography="serif", image_relation="fullbleed", density="high", palette="warm"),
            direction("B", mode="stage", composition="centered", typography="sans", image_relation="cutout", density="low", palette="dark")
        ])
        self.assertEqual(result["status"], "distinct_enough")
        self.assertEqual(result["pairs"][0]["status"], "distinct_enough")
        self.assertIn("actual same-content renders", result["notice"])

    def test_duplicate_ids_are_rejected(self):
        with self.assertRaises(ValueError):
            compare([{"id": "A", "tokens": {}}, {"id": "A", "tokens": {}}])


if __name__ == "__main__":
    unittest.main()
