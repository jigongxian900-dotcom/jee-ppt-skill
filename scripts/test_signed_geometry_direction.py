import unittest
from copy import deepcopy
from signed_geometry_direction import signed_geometry


class SignedGeometryDirectionTests(unittest.TestCase):
    def setUp(self):
        self.chart = {"signed_geometry": {"axis": [-3, 8], "unit": "%",
                     "series": ["A", "B"], "rows": [["category", -2.5, 0.1], ["other", 7, 0]]}}
        self.refs = {"attachments": [{"role": "chart_geometry"}]}

    def test_signed_near_zero_and_zero(self):
        result = signed_geometry(self.chart, self.refs)
        for s in ("-3 到 8%", "-2.5%：向左", "+0.1%：向右", "+0%：基线"):
            self.assertIn(s, result)

    def test_missing_authoritative_reference(self):
        with self.assertRaisesRegex(ValueError, "source-derived"):
            signed_geometry(self.chart, {})

    def test_axis_cannot_hide_negative_or_exclude_zero(self):
        for axis in ([-2, 8], [0, 8]):
            m = deepcopy(self.chart)
            m["signed_geometry"]["axis"] = axis
            with self.assertRaises(ValueError):
                signed_geometry(m, self.refs)

    def test_repeated_source_labels_fail(self):
        self.chart["signed_geometry"]["rows"].append(["category", 1, 2])
        with self.assertRaisesRegex(ValueError, "unique"):
            signed_geometry(self.chart, self.refs)

    def test_legacy_is_unchanged(self):
        self.assertEqual(signed_geometry({}, {}), "")
