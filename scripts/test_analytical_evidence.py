from copy import deepcopy
import unittest
from compile_slide_prompt import compile_backdrop, compile_prompt
from analytical_evidence import contract, verify_chart_values
from test_signed_report import SignedProofTests


def record():
    return {"kind":"source_delta_v1","metric":"吞吐量","scope":"同港区集装箱","unit":"TEU",
            "prior_period":"2025-10","current_period":"2026-10","comparison":"yoy",
            "source":"https://example.org/stats","source_location":"Table 4","source_state":"observed",
            "display_divisor":"10", "prior_total":"170","current_total":"182","source_conflicts":[],
            "rows":[{"name":"x","prior":"100","current":"120"},{"name":"y","prior":"70","current":"62"}]}


class AnalyticalEvidenceTests(unittest.TestCase):
    def test_mislabelled_comparison_and_unknown_block(self):
        d=record()
        self.assertEqual(str(contract(d)["total_delta"]), "12")
        for k,v in [("comparison","mom"),("current_total",None),("source_state","forecast"),("current_period","2026FY")]:
            x=deepcopy(d); x[k]=v
            with self.subTest(k=k), self.assertRaises(ValueError): contract(x)

    def test_conflicts_must_be_resolved_with_basis(self):
        d=record(); d["source_conflicts"]=[{"issue":"different period labels","resolution":"Use detail table"}]
        with self.assertRaisesRegex(ValueError,"basis"): contract(d)

    def test_signed_chart_and_source_rows_reconcile(self):
        d=record()
        chart={"spec":{"data":{"categories":["x","y"],"series":[{"values":[2,-.8]}]}}}
        self.assertEqual(verify_chart_values({"analytics_evidence":d},chart)["values"],["2","-0.8"])
        chart["spec"]["data"]["series"][0]["values"]=[1.9,-.7]  # same total, wrong rows
        with self.assertRaisesRegex(ValueError,"unrounded"):
            verify_chart_values({"analytics_evidence":d},chart)

    def test_illustration_is_not_data_authority(self):
        b={"takeaway":"Finding","scene":"Port","reading":"Clear","style":"Daylight","on_slide":["Finding"],
           "editable_layout":{"backdrop":"Port haze","quiet_area":"Left","editable_content":"Chart and labels"},
           "source_data_authority":"source_delta_v1","analytics_evidence":record()}
        self.assertIn("不得直接把手绘模型几何",compile_prompt(b))
        self.assertIn("不能画参考刻度",compile_backdrop(b))

    def test_real_protected_slide_gate_validates_rows(self):
        fixture=SignedProofTests()
        fixture.setUp()
        from report_first_draft import verify_composition
        with self.assertRaisesRegex(ValueError,"evidence"):
            verify_composition(dict(fixture.page,first_draft_standard="source_exact_v1"), fixture.size)
