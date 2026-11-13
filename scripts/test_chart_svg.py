"""Behavior checks for supported chart geometry, omissions, and label fit."""
import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from verify_chart_svg import verify


FONT = Path("C:/Windows/Fonts/msyh.ttc")
SOURCE = {
    "charts": [
        {"id": "bump", "type": "bump", "periods": ["Jun", "Oct"], "rank_limit": 15,
         "plot": {"x": 100, "y": 100, "w": 200, "h": 280},
         "values": [{"series": "A", "period": "Jun", "rank": 1},
                    {"series": "A", "period": "Oct", "rank": 10},
                    {"series": "B", "period": "Oct", "rank": 15},
                    {"series": "B", "period": "Jun", "rank": None}]},
        {"id": "bars", "type": "bar_h", "plot": {"x": 500, "w": 150}, "max_value": 100,
         "values": [{"key": "A", "value": 80, "label": "80"}, {"key": "B", "value": 55, "label": "55"}]}
    ]
}
SVG = """<svg xmlns="http://www.w3.org/2000/svg" width="800" height="500">
<g id="bump">
 <circle data-role="rank-point" data-series="A" data-period="Jun" cx="100" cy="100" r="14"/>
 <text data-role="rank-label" data-series="A" data-period="Jun" x="100" y="100" text-anchor="middle" dominant-baseline="middle" font-size="16">1</text>
 <circle data-role="rank-point" data-series="A" data-period="Oct" cx="300" cy="280" r="14"/>
 <text data-role="rank-label" data-series="A" data-period="Oct" x="300" y="280" text-anchor="middle" dominant-baseline="middle" font-size="16">10</text>
 <circle data-role="rank-point" data-series="B" data-period="Oct" cx="300" cy="380" r="14"/>
 <text data-role="rank-label" data-series="B" data-period="Oct" x="300" y="380" text-anchor="middle" dominant-baseline="middle" font-size="16">15</text>
</g><g id="bars">
 <rect data-role="bar" data-key="A" x="500" y="265" width="120" height="18"/>
 <text data-role="bar-label" data-key="A">80</text>
 <rect data-role="bar" data-key="B" x="500" y="365" width="82.5" height="18"/>
 <text data-role="bar-label" data-key="B">55</text>
</g></svg>"""


class ChartAuditTests(unittest.TestCase):
    def run_case(self, svg=SVG, font=FONT if FONT.exists() else None, source=SOURCE, tolerance=0.75):
        with tempfile.TemporaryDirectory() as tmp:
            source_path = Path(tmp) / "source.json"
            actual = Path(tmp) / "actual.svg"
            source_path.write_bytes(json.dumps(source).encode("utf-8"))
            actual.write_bytes(svg.encode("utf-8"))
            return verify(source_path, actual, font, tolerance)

    def test_matches_source_and_marks(self):
        result = self.run_case()
        self.assertEqual(result["status"], "pass" if FONT.exists() else "not_run")
        self.assertEqual([c["status"] for c in result["charts"]][1], "pass")

    def test_moved_point_fails(self):
        result = self.run_case(SVG.replace('cx="300" cy="280"', 'cx="300" cy="270"'))
        self.assertEqual(result["status"], "fail")

    def test_double_digit_clipping_fails(self):
        if not FONT.exists():
            self.skipTest("font unavailable")
        result = self.run_case(SVG.replace('cx="300" cy="280" r="14"', 'cx="300" cy="280" r="4"'))
        self.assertEqual(result["status"], "fail")
        self.assertEqual(result["charts"][0]["font_check"], "fail")

    def test_incorrect_bar_length_fails(self):
        result = self.run_case(SVG.replace('width="82.5"', 'width="70"'))
        self.assertEqual(result["charts"][1]["status"], "fail")

    def test_missing_font_is_not_a_pass(self):
        result = self.run_case(font=None)
        self.assertEqual(result["charts"][0]["font_check"], "not_run")
        self.assertEqual(result["status"], "not_run")

    def test_unhandled_transform_is_not_a_pass(self):
        result = self.run_case(SVG.replace('<g id="bump">', '<g transform="translate(2 0)"><g id="bump">').replace('</g><g id="bars">', '</g></g><g id="bars">'))
        self.assertEqual(result["charts"][0]["status"], "not_run")

    def test_unobserved_rank_must_not_appear(self):
        invented = '<circle data-role="rank-point" data-series="B" data-period="Jun" cx="100" cy="120" r="14"/>'
        result = self.run_case(SVG.replace('<g id="bump">', '<g id="bump">' + invented))
        self.assertEqual(result["charts"][0]["status"], "fail")

    def test_extra_value_label_fails(self):
        extra = '<text data-role="bar-label" data-key="UNKNOWN">999</text>'
        result = self.run_case(SVG.replace('<g id="bars">', '<g id="bars">' + extra))
        self.assertEqual(result["charts"][1]["status"], "fail")
        self.assertTrue(any("extra=" in e for e in result["charts"][1]["errors"]))

    def test_unknown_bar_key_fails(self):
        extra = '<rect data-role="bar" data-key="UNKNOWN" x="500" width="100"/>'
        result = self.run_case(SVG.replace('<g id="bars">', '<g id="bars">' + extra))
        self.assertEqual(result["charts"][1]["status"], "fail")

    def test_missing_value_label_fails(self):
        result = self.run_case(SVG.replace('<text data-role="bar-label" data-key="B">55</text>', ''))
        self.assertEqual(result["charts"][1]["status"], "fail")

    def test_label_requires_declared_source_label(self):
        source = copy.deepcopy(SOURCE)
        del source["charts"][1]["values"][0]["label"]
        result = self.run_case(source=source)
        self.assertEqual(result["charts"][1]["status"], "fail")

    def test_optional_labels_can_be_omitted_from_both_inputs(self):
        source = copy.deepcopy(SOURCE)
        for record in source["charts"][1]["values"]:
            del record["label"]
        svg = SVG.replace('<text data-role="bar-label" data-key="A">80</text>', '').replace(
            '<text data-role="bar-label" data-key="B">55</text>', '')
        result = self.run_case(svg, source=source)
        self.assertEqual(result["charts"][1]["status"], "pass")

    def test_inline_css_geometry_is_not_a_pass(self):
        result = self.run_case(SVG.replace('width="82.5"', 'width="82.5" style="width:20px"'))
        self.assertEqual(result["charts"][1]["status"], "not_run")

    def test_inherited_css_is_not_a_pass(self):
        result = self.run_case(SVG.replace('<g id="bars">', '<g id="bars" style="display:none">'))
        self.assertEqual(result["charts"][1]["status"], "not_run")

    def test_svg_stylesheet_is_not_a_pass(self):
        result = self.run_case(SVG.replace('<g id="bump">', '<style>rect { width:20px }</style><g id="bump">'))
        self.assertEqual(result["status"], "not_run")
        self.assertTrue(all(c["status"] == "not_run" for c in result["charts"]))

    def test_xml_stylesheet_is_not_a_pass(self):
        result = self.run_case('<?xml-stylesheet href="external.css" type="text/css"?>' + SVG)
        self.assertEqual(result["status"], "not_run")

    def test_hidden_or_clipped_marks_are_not_a_pass(self):
        for attributes in ('display="none"', 'visibility="hidden"', 'opacity="0"',
                           'fill-opacity="0"', 'fill="none"', 'clip-path="url(#clip)"',
                           'mask="url(#mask)"', 'filter="url(#filter)"'):
            with self.subTest(attributes=attributes):
                result = self.run_case(SVG.replace('<g id="bars">', '<g id="bars" ' + attributes + '>'))
                self.assertEqual(result["charts"][1]["status"], "not_run")

    def test_dynamic_svg_is_not_a_pass(self):
        result = self.run_case(SVG.replace('</svg>', '<script>document.querySelector("rect").setAttribute("width","20")</script></svg>'))
        self.assertEqual(result["status"], "not_run")

    def test_invalid_tolerances_are_rejected(self):
        for tolerance in (float("inf"), float("-inf"), float("nan"), -0.01, True, 5.01):
            with self.subTest(tolerance=tolerance):
                with self.assertRaises(ValueError):
                    self.run_case(tolerance=tolerance)

    def test_exact_and_default_tolerances_keep_valid_geometry(self):
        for tolerance in (0, 0.75):
            with self.subTest(tolerance=tolerance):
                result = self.run_case(tolerance=tolerance)
                self.assertEqual(result["charts"][1]["status"], "pass")

    def test_hashes_bind_exact_inputs_and_checker(self):
        source_text = json.dumps(SOURCE)
        result = self.run_case()
        self.assertEqual(result["hash_algorithm"], "sha256")
        self.assertEqual(result["hashes"]["source"], hashlib.sha256(source_text.encode("utf-8")).hexdigest())
        self.assertEqual(result["hashes"]["svg"], hashlib.sha256(SVG.encode("utf-8")).hexdigest())
        self.assertEqual(result["hashes"]["checker"], hashlib.sha256(Path(result["checker"]).read_bytes()).hexdigest())
        changed_svg = self.run_case(SVG + "\n")
        self.assertNotEqual(result["hashes"]["svg"], changed_svg["hashes"]["svg"])
        changed_source = copy.deepcopy(SOURCE)
        changed_source["audit_note"] = "different source snapshot"
        changed = self.run_case(source=changed_source)
        self.assertNotEqual(result["hashes"]["source"], changed["hashes"]["source"])



if __name__ == "__main__":
    unittest.main()
