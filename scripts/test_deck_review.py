import copy
import hashlib
import json
import re
import shutil
import struct
import subprocess
import tempfile
import unittest
import zlib
from pathlib import Path

from deck_review import audit_design_commitments, HTML, audit_deck, build_review, collect_renders, normalize_reviews


def png(rgb=(24, 88, 140)):
    """A real 2x1 RGB PNG, with CRC-checked chunks and a zlib image stream."""
    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff)
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', 2, 1, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(b'\0' + bytes(rgb) * 2)) + chunk(b'IEND', b'')


def deck():
    return {'schema': 'slide-master/v1', 'id': 'review-test', 'title': 'Review fixture', 'sources': {'brief': {'label': 'Synthetic fixture'}},
            'required_source_pages': [1, 2], 'pages': [
                {'id': 'p1', 'title': 'Question', 'source_ids': ['brief'], 'source_page': 1, 'layout': 'hero', 'density': 'low',
                 'components': [{'id': 'heading', 'type': 'text', 'text': 'A synthetic question'}]},
                {'id': 'p2', 'title': 'Evidence', 'source_ids': ['brief'], 'coverage_source_pages': [2], 'layout': 'chart', 'density': 'medium', 'components': []}]}


class DeckReviewTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.renders = self.root / 'renders'
        self.renders.mkdir()
        (self.renders / 'office-1.png').write_bytes(png())
        (self.renders / 'page-02.png').write_bytes(png((200, 90, 50)))
        self.deck = deck()

    def tearDown(self):
        self.temp.cleanup()

    def result(self, data=None, reviews=None):
        d = data or self.deck
        return audit_deck(d, collect_renders(d, self.renders), reviews)

    def codes(self, report):
        return {f['code'] for f in report['findings']}

    def test_png_fixture_hashes_and_explicit_positional_priority(self):
        (self.renders / 'page-01.png').write_bytes(png((1, 2, 3)))
        renders = collect_renders(self.deck, self.renders)
        self.assertEqual(renders[0]['file'], 'office-1.png')
        self.assertEqual(renders[1]['file'], 'page-02.png')
        self.assertEqual(renders[0]['render_sha256'], hashlib.sha256(png()).hexdigest())
        self.assertTrue(renders[0]['data_url'].startswith('data:image/png;base64,'))

    def test_no_approval_or_semantic_completeness_from_clean_audit(self):
        r = self.result()
        self.assertEqual(r['status'], 'checked')
        self.assertEqual(r['visual_acceptance'], 'not_run')
        self.assertEqual(r['approval'], 'not_recorded')
        self.assertEqual(r['coverage']['semantic_completeness'], 'not_assessed')
        self.assertEqual(r['review_summary']['status'], 'not_run')

    def test_coverage_omission_fails(self):
        self.deck['pages'][1]['coverage_source_pages'] = []
        r = self.result()
        self.assertEqual(r['status'], 'fail')
        self.assertEqual(r['coverage']['missing_source_pages'], ['2'])

    def test_qualified_pages_keep_source_identity(self):
        self.deck['required_source_pages'] = [{'source_id': 'brief', 'page': 1}, {'source_id': 'other', 'page': 1}]
        self.deck['pages'][0]['source_page'] = {'source_id': 'brief', 'page': 1}
        r = self.result()
        self.assertEqual(len(r['coverage']['missing_source_pages']), 1)
        self.assertIn('other', r['coverage']['missing_source_pages'][0])

    def test_duplicate_id_and_unknown_source_fail(self):
        self.deck['pages'][1]['id'] = 'p1'
        self.deck['pages'][1]['source_ids'] = ['missing']
        self.assertTrue({'page_id_not_unique', 'unknown_source_id'} <= self.codes(self.result()))

    def test_missing_or_invalid_render_does_not_pass(self):
        (self.renders / 'office-1.png').unlink()
        (self.renders / 'page-02.png').write_text('not a PNG')
        r = self.result()
        self.assertEqual(r['status'], 'fail')
        self.assertTrue({'render_missing', 'render_invalid_png'} <= self.codes(r))

    def test_repetition_is_review_hint_and_comparison_group_exempts(self):
        p1, p2 = self.deck['pages']
        p2.update(layout='hero', density='low')
        self.assertEqual(self.result()['status'], 'review')
        self.assertIn('consecutive_layout', self.codes(self.result()))
        p1['comparison_group'] = p2['comparison_group'] = 'before-after'
        self.assertNotIn('consecutive_layout', self.codes(self.result()))
        self.assertEqual(self.result()['status'], 'checked')

    def test_flow_metadata_is_used_for_rhythm(self):
        self.deck['deck_flow'] = {'pages': [{'page_id': pid, 'layout_name': 'two-column', 'density': 'high'} for pid in ['p1', 'p2']]}
        self.assertIn('consecutive_layout', self.codes(self.result()))

    def test_corrupted_png_crc_is_rejected(self):
        corrupted = bytearray(png())
        corrupted[-6] ^= 1
        (self.renders / 'office-1.png').write_bytes(corrupted)
        self.assertIn('render_invalid_png', self.codes(self.result()))

    def test_empty_feedback_never_creates_approval_or_comment(self):
        r = self.result(reviews={'reviews': [{'comment': '  ', 'status': 'resolved', 'page_id': 'p1'}]})
        self.assertEqual(r['review_summary']['actual_comments'], 0)
        self.assertEqual(r['review_summary']['current_resolved'], 0)

    def test_render_change_invalidates_previous_resolution(self):
        original = collect_renders(self.deck, self.renders)
        feedback = {'reviews': [{'page_id': 'p1', 'render_sha256': original[0]['render_sha256'], 'shape_id': 'heading', 'comment': 'Increase heading contrast', 'status': 'resolved'}]}
        self.assertEqual(self.result(reviews=feedback)['review_summary']['current_resolved'], 1)
        (self.renders / 'office-1.png').write_bytes(png((99, 100, 101)))
        result = self.result(reviews=feedback)
        self.assertEqual(result['review_summary']['current_resolved'], 0)
        self.assertEqual(result['review_summary']['stale'], 1)
        normalized = normalize_reviews(feedback, collect_renders(self.deck, self.renders))
        self.assertEqual(normalized[0]['status'], 'resolved')
        self.assertEqual(normalized[0]['effective_status'], 'stale')
        self.assertEqual(normalized[0]['render_sha256'], original[0]['render_sha256'])

    def test_portable_html_embeds_sources_pngs_and_safe_json(self):
        self.deck['pages'][0]['notes'] = '</script><script>alert(1)</script>'
        before = copy.deepcopy(self.deck)
        result = build_review(self.deck, self.renders, self.root / 'out')
        content = Path(result['html']).read_text(encoding='utf-8')
        payload = json.loads(re.search(r'<script id="review-payload" type="application/json">(.*?)</script>', content, re.S)[1])
        self.assertEqual(payload['deck'], self.deck)
        self.assertEqual(self.deck, before)
        self.assertIn('data:image/png;base64,', content)
        self.assertNotIn('</script><script>alert(1)</script>', content)
        self.assertNotRegex(content, r'<(?:script|link)[^>]+(?:src|href)=["\']https?://')
        self.assertEqual(json.loads(Path(result['audit_path']).read_text(encoding='utf-8'))['approval'], 'not_recorded')

    @unittest.skipUnless(shutil.which('node'), 'Node required to execute browser feedback core')
    def test_actual_javascript_export_structure_and_stale_feedback(self):
        # Execute the same JS functions shipped in HTML, with a minimal DOM-free scope.
        normalize = re.search(r'function normalize\(rows\)\{.*?(?=\ntry\{)', HTML, re.S)[0]
        export = re.search(r'function exportReviews\(\)\{.*?(?=\nfunction ids)', HTML, re.S)[0]
        program = "const byId=new Map([['p1',{render_sha256:'current'}]]);const DATA={review_key:'test'};let reviews=[{page_id:'p1',render_sha256:'old',comment:'Check the title',status:'resolved',shape_id:'heading'},{comment:'   '}];" + normalize + export + '\nconsole.log(JSON.stringify(exportReviews()));'
        value = json.loads(subprocess.run(['node', '-e', program], text=True, capture_output=True, check=True).stdout)
        self.assertEqual(value['schema'], 'slide-master/reviews/v1')
        self.assertEqual(value['approval'], 'not_recorded')
        self.assertEqual(len(value['reviews']), 1)
        self.assertEqual(value['reviews'][0]['page_id'], 'p1')
        self.assertEqual(value['reviews'][0]['shape_id'], 'heading')
        self.assertEqual(value['reviews'][0]['effective_status'], 'stale')
        self.assertEqual(value['reviews'][0]['render_sha256'], 'old')



class DesignCommitmentBindingTests(unittest.TestCase):
    """Synthetic bindings exercise refusal paths; these are not actual visual reviews."""
    def setUp(self):
        self.deck = {'pages': [{'id': 'p1', 'components': [
            {'id': 'c1', 'type': 'primitives', 'ops': [{'id': 'o1'}]}]}],
            'design_commitments': [{'id': 'd1', 'page_id': 'p1', 'object_ids': ['o1'],
                                    'statement': 'Synthetic readability promise', 'machine_refs': []}]}
        self.renders = [{'page_id': 'p1', 'render_sha256': 'png', 'render_status': 'available'}]
        self.reviews = {'reviews': [{'id': 'r1', 'page_id': 'p1', 'commitment_id': 'd1',
            'comment': 'Synthetic fixture only', 'render_sha256': 'png', 'final_pptx_sha256': 'pptx',
            'visual_review_status': 'reviewed', 'reviewer': 'test fixture',
            'reviewed_at': '2026-11-12T00:00:00Z', 'status': 'resolved'}]}

    def result(self, pptx='pptx'):
        return audit_design_commitments(self.deck, self.renders, self.reviews, pptx)[0]

    def test_explicit_current_review_is_recorded_without_aesthetic_acceptance(self):
        result = self.result()
        self.assertEqual(result['visual_review_status'], 'reviewed')
        self.assertEqual(result['aesthetic_acceptance'], 'not_inferred')

    def test_unknown_object_cannot_be_reviewed(self):
        self.deck['design_commitments'][0]['object_ids'] = ['ghost']
        self.assertEqual(self.result()['machine_status'], 'fail')
        self.assertEqual(self.result()['visual_review_status'], 'not_run')

    def test_old_png_is_stale(self):
        self.reviews['reviews'][0]['render_sha256'] = 'old'
        self.assertEqual(self.result()['visual_review_status'], 'stale')

    def test_changed_pptx_is_stale_even_with_same_png(self):
        self.assertEqual(self.result('changed')['visual_review_status'], 'stale')

    def test_resolved_comment_without_explicit_visual_review_is_not_run(self):
        del self.reviews['reviews'][0]['visual_review_status']
        self.assertEqual(self.result()['visual_review_status'], 'not_run')

    def test_wrong_commitment_id_is_not_run(self):
        self.reviews['reviews'][0]['commitment_id'] = 'wrong'
        self.assertEqual(self.result()['visual_review_status'], 'not_run')

    def test_missing_reviewer_is_not_run(self):
        del self.reviews['reviews'][0]['reviewer']
        self.assertEqual(self.result()['visual_review_status'], 'not_run')

    def test_missing_final_pptx_is_not_run(self):
        self.assertEqual(self.result(None)['visual_review_status'], 'not_run')


if __name__ == '__main__':
    unittest.main()
