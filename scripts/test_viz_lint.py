#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""viz_lint 回归测试。"""
import importlib.util
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("viz_lint", HERE / "viz_lint.py")
V = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(V)

BAD = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 800">
<text x="10" y="10" font-size="9">图1</text>
<text x="20" y="40" font-size="12">销售</text>
<rect x="0" y="100" width="60" height="300" fill="#ff0000"/>
<rect x="70" y="150" width="60" height="250" fill="#00ff00"/>
<rect x="140" y="120" width="60" height="280" fill="#0000ff"/>
<rect x="210" y="180" width="60" height="220" fill="#ffff00"/>
<rect x="280" y="200" width="60" height="200" fill="#ff00ff"/>
<rect x="350" y="160" width="60" height="240" fill="#00ffff"/>
<text x="100" y="500" font-size="10">1234567</text>
</svg>'''

GOOD = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 800">
<text x="40" y="60" font-size="26" font-weight="800" fill="#1F2D38">西区贡献 31% 利润</text>
<text x="40" y="88" font-size="12" fill="#6E6A64">2026 Q1-Q3</text>
<rect x="60" y="140" width="80" height="240" fill="#D7DBE0"/>
<rect x="160" y="120" width="80" height="260" fill="#D7DBE0"/>
<rect x="360" y="100" width="80" height="280" fill="#D71921"/>
<text x="400" y="92" font-size="13" font-weight="700" fill="#D71921">470.5K</text>
</svg>'''


def _lint(txt, scope='chart'):
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "t.svg"
        f.write_text(txt, encoding="utf-8")
        return V.lint(str(f), scope=scope)


def test_bad_chart_fails():
    r = _lint(BAD)
    assert r["verdict"] == "ITERATE", r
    assert r["score"] < 85
    print("PASS test_bad_chart_fails", r["score"])


def test_good_chart_passes():
    r = _lint(GOOD)
    assert r["verdict"] == "PASS", r
    assert r["score"] >= 85
    print("PASS test_good_chart_passes", r["score"])


def test_rainbow_detected():
    r = _lint(BAD)
    assert any("彩虹" in i["what"] for i in r["issues"])
    print("PASS test_rainbow_detected")


def test_no_title_flagged():
    r = _lint(BAD)
    assert any("标题" in i["what"] for i in r["issues"])
    print("PASS test_no_title_flagged")


class VizLintTests(unittest.TestCase):
    # Keep the original public functions, but also run them in unittest discovery.
    def test_existing_cases(self):
        test_bad_chart_fails()
        test_good_chart_passes()
        test_rainbow_detected()
        test_no_title_flagged()

    def svg(self, body):
        return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 800">' + body + '</svg>'

    def test_title_or_background_does_not_prove_chart(self):
        title = '<text x="40" y="60" font-size="26">2026</text>'
        for body in ('', title, '<rect width="1200" height="800" fill="#fff"/>' + title):
            result = _lint(self.svg(body))
            self.assertEqual(result['verdict'], 'ITERATE')
            self.assertIn('no_nonbackground_graphics', result['structure']['blockers'])

    def test_slide_scope_allows_text_page_but_not_offcanvas(self):
        text_page = self.svg('<text x="40" y="60" font-size="26">2026经营分析</text>')
        self.assertEqual(_lint(text_page)['verdict'], 'ITERATE')
        result = _lint(text_page, scope='slide')
        self.assertEqual(result['verdict'], 'PASS')
        self.assertEqual(result['verdict_scope'], 'slide_static_checks_only')
        result = _lint(text_page.replace('x="40"', 'x="2000"'), scope='slide')
        self.assertEqual(result['verdict'], 'ITERATE')
        self.assertIn('wholly_off_canvas_content', result['structure']['blockers'])

    def test_html_metadata_is_not_visible_title(self):
        result = _lint('<html><head><title>2026</title></head><body>' + self.svg('') + '</body></html>')
        self.assertEqual(result['verdict'], 'ITERATE')
        self.assertTrue(any(i['what'] == '无标题' for i in result['issues']))

    def test_offcanvas_content_blocks_high_score(self):
        result = _lint(GOOD.replace('x="360"', 'x="2000"'))
        self.assertGreaterEqual(result['score'], 85)
        self.assertEqual(result['verdict'], 'ITERATE')
        self.assertIn('wholly_off_canvas_content', result['structure']['blockers'])

    def test_hidden_marks_do_not_count(self):
        for attr in ('display="none"', 'opacity="0"', 'style="display:none"', 'visibility="hidden"'):
            result = _lint(self.svg('<text font-size="26">2026</text><g '+attr+'><rect x="40" y="100" width="100" height="100"/></g>'))
            self.assertEqual(result['verdict'], 'ITERATE')
        result = _lint(self.svg('<defs><rect width="50" height="50"/></defs>'))
        self.assertEqual(result['structure']['graphic_candidates'], 0)

    def test_offcanvas_text_and_nonzero_viewbox(self):
        result = _lint(GOOD.replace('x="40" y="60"', 'x="2000" y="60"'))
        self.assertEqual(result['verdict'], 'ITERATE')
        result = _lint(self.svg('<text x="140" y="160" font-size="26">2026</text><rect x="160" y="180" width="80" height="200"/>').replace('0 0 1200 800', '100 100 1200 800'))
        self.assertEqual(result['verdict'], 'PASS')

    def test_explicit_canvas_dimensions_without_viewbox(self):
        result = _lint(self.svg('<text font-size="26">2026</text><rect x="700" y="100" width="80" height="100"/>').replace('viewBox="0 0 1200 800"', 'width="600" height="400"'))
        self.assertEqual(result['verdict'], 'ITERATE')

    def test_transform_bounds_not_falsely_rejected(self):
        result = _lint(GOOD.replace('x="360"', 'transform="translate(-1800 0)" x="2160"'))
        self.assertEqual(result['verdict'], 'PASS')
        self.assertIn('transformed_bounds_require_render', result['structure']['limitations'])

    def test_score_never_claims_human_acceptance(self):
        result = _lint(GOOD)
        self.assertEqual(result['human_review']['insight'], 'not_run')
        self.assertEqual(result['human_review']['aesthetics'], 'not_run')
        self.assertEqual(result['score_kind'], 'static_heuristic_not_visual_quality')

    def test_axis_units_are_reviewed_not_penalized(self):
        result = _lint(GOOD.replace('2026 Q1-Q3', '纵轴：万元'))
        self.assertEqual(result['categories']['hygiene'], 20)
        hints = [i for i in result['issues'] if '轴说明' in i['what']]
        self.assertEqual(hints[0]['delta'], 0)
        self.assertIn('保留必要单位', hints[0]['fix'])

    def test_title_keywords_do_not_validate_semantics(self):
        results = [_lint(GOOD.replace('西区贡献 31% 利润', title)) for title in ('2026', '销售概况')]
        self.assertEqual(results[0]['categories']['insight'], results[1]['categories']['insight'])
        for result in results:
            self.assertEqual(result['human_review']['insight'], 'not_run')
            self.assertTrue(any(i['what'] == '标题语义需人工核对' and i['delta'] == 0 for i in result['issues']))

    def test_hierarchy_advice_does_not_shrink_body_to_fixed_size(self):
        result = _lint(GOOD.replace('西区贡献 31% 利润', '这是足够长的正文说明文字用于检查标题与正文同样大小的提示是否会机械缩小字体'))
        hints = [i for i in result['issues'] if i['what'] == '正文与标题同大']
        self.assertTrue(hints)
        self.assertIn('实际展示尺寸', hints[0]['fix'])
        self.assertNotIn('8–10pt', hints[0]['fix'])


if __name__ == '__main__':
    unittest.main()
