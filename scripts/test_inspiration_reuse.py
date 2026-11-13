import json
import unittest
from inspiration_search import INDEX, search, reusable

class InspirationReuseTests(unittest.TestCase):
 def test_existing_sources_preserved(self):
  old={'slides-wiki','pptnest','gdusa-reports','iib-awards','datawrapper-dispatch','flourish-examples','pudding','siteinspire','dataviz-inspiration','from-data-to-viz','efil-brgm-case','world-bank-case'}
  current={s['id'] for s in json.loads(INDEX.read_text(encoding='utf-8-sig'))['sources']}
  self.assertTrue(old<=current)
 def test_public_tableau_reference_not_code(self):
  self.assertIn('tableau-public',{s['id'] for s in search('Tableau',None,reuse='reference')})
  self.assertNotIn('tableau-public',{s['id'] for s in search('',None,reuse='code')})
 def test_restricted_skill_not_code(self):
  self.assertFalse(search('QIFEI',None,reuse='code'))
 def test_reference_unknown_rights_is_not_asset_permission(self):
  row={'id':'legacy'};self.assertTrue(reusable(row));self.assertFalse(reusable(row,'code'));self.assertFalse(reusable(row,'assets'))
 def test_permissive_requires_license_evidence(self):
  self.assertFalse(reusable({'rights':{'code':'permissive'}},'code'))
 def test_code_and_assets_separate(self):
  row={'rights':{'code':'permissive','assets':'verify_item','license_url':'https://example.com/LICENSE'}}
  self.assertTrue(reusable(row,'code'));self.assertFalse(reusable(row,'assets'))
 def test_open_themes_retrievable(self):
  names={s['id'] for s in search('',None,reuse='code',source_type='presentation_theme')}
  self.assertTrue({'slidev-themes','marp-themes','reveal-themes'}<=names)
 def test_defaults_backward_compatible(self):
  self.assertTrue(search('图表','chart',5))
 def test_new_taxonomy_terms(self):
  for q in ['偏差','distribution','correlation']:
   with self.subTest(q=q):self.assertTrue(search(q,'chart',5))
 def test_ids_unique_and_sources_well_formed(self):
  rows=json.loads(INDEX.read_text(encoding='utf-8-sig'))['sources']
  self.assertEqual(len(rows),len({s['id'] for s in rows}))
  for row in rows:
   self.assertTrue(row['url'].startswith('https://'));self.assertTrue(row['examples'])
   if row.get('rights',{}).get('code')=='permissive':self.assertTrue(row['rights'].get('license_url'))
 def test_invalid_filters_fail_closed(self):
  with self.assertRaises(ValueError):search('',None,reuse='everything-free')
  with self.assertRaises(ValueError):search('',None,source_type='unknown')
  with self.assertRaises(ValueError):search('',None,0)

 def test_tableau_reading_flow_research_is_searchable(self):
  rows=search('阅读路径','report',reuse='reference',source_type='dashboard_research')
  ids={row['id'] for row in rows}
  self.assertIn('tableau-reading-flow-2026',ids)
  census=search('看板布局','report',reuse='reference',source_type='dashboard_research')
  self.assertIn('tableau-dashboard-census-2025',{row['id'] for row in census})
 def test_vizwright_code_license_does_not_clear_assets(self):
  row=next(s for s in json.loads(INDEX.read_text(encoding='utf-8-sig'))['sources'] if s['id']=='vizwright-design-standards')
  self.assertTrue(reusable(row,'code'))
  self.assertFalse(reusable(row,'assets'))

if __name__=='__main__':unittest.main(verbosity=2)
