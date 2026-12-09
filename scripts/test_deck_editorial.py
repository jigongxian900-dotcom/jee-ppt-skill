import unittest
from deck_editorial import compile_deck_editorial


class DeckEditorialTests(unittest.TestCase):
    def setUp(self):
        self.brief = {"page_id": "change", "visual_route": "whole_slide_v1",
                      "takeaway": "Margin fell as freight rose",
                      "editorial_direction": {"focal_proof": "Freight +2.5 pts"}}
        self.plan = {"editorial_system": {
            "reader_promise": "Select the next shipping trial",
            "type_scale": "large editorial title, restrained supporting notes",
            "grid": "12 columns, aligned to the left canvas edge",
            "emphasis": "coral only for avoidable cost",
            "pages": [
                {"id": "overview", "role": "opening", "claim": "Margin target missed",
                 "proof": "Actual 18%; target 20%", "composition": "one target track"},
                {"id": "change", "role": "diagnosis", "claim": "Margin fell as freight rose",
                 "proof": "Freight +2.5 pts", "composition": "one common origin, cost deltas fan out",
                 "builds_on": "Margin target missed"},
                {"id": "next", "role": "decision", "claim": "Trial a different zone",
                 "proof": "Two matched regions", "composition": "treatment aligned with control",
                 "builds_on": "Margin fell as freight rose"}]}}

    def test_uses_common_and_local_direction(self):
        out = compile_deck_editorial(self.brief, self.plan)
        for x in ("12 columns", "cost deltas fan out", "Margin target missed", "Trial a different zone"):
            self.assertIn(x, out)

    def test_no_breakage_for_old_decks(self):
        self.assertEqual(compile_deck_editorial(self.brief, {}), "")

    def test_rejects_disconnected_page(self):
        self.plan["editorial_system"]["pages"][2]["builds_on"] = "wrong cause"
        with self.assertRaisesRegex(ValueError, "preceding claim"):
            compile_deck_editorial(self.brief, self.plan)

    def test_rejects_mismatched_focal_proof(self):
        self.brief["editorial_direction"]["focal_proof"] = "wrong value"
        with self.assertRaisesRegex(ValueError, "must match"):
            compile_deck_editorial(self.brief, self.plan)

    def test_same_grid_can_serve_a_different_composition(self):
        self.plan["editorial_system"]["pages"][0]["composition"] = "one common origin, cost deltas fan out"
        self.assertIn("cost deltas fan out", compile_deck_editorial(self.brief, self.plan))

