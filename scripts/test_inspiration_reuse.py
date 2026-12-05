import json
import unittest
from inspiration_search import INDEX, RESEARCH_INDEX, search, reusable, search_pages

class InspirationReuseTests(unittest.TestCase):
 def test_default_visual_search_stays_curated(self):
  current={s['id'] for s in search('',None)}
  self.assertTrue({'chuangyi-sansan-xhs','academic-identity-guides'} <= current)
  self.assertFalse({'slides-wiki','siteinspire','pptnest','d3-examples','slidev-themes','awesome-ai-ppt-discovery','awesome-powerpoint-discovery'} & current)
  discovery={s['id'] for s in search('',None,research=True)}
  self.assertTrue({'slides-wiki','awesome-ai-ppt-discovery','awesome-powerpoint-discovery'} <= discovery)
  self.assertIn('d3-examples',{s['id'] for s in search('',None,research=True)})
  self.assertNotIn('siteinspire',{s['id'] for s in search('',None,research=True)})
 def test_public_tableau_reference_not_code(self):
  self.assertIn('tableau-public',{s['id'] for s in search('Tableau',None,reuse='reference',research=True)})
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
  rows=json.loads(INDEX.read_text(encoding='utf-8-sig'))['sources']+json.loads(RESEARCH_INDEX.read_text(encoding='utf-8-sig'))['sources']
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
  row=next(s for s in json.loads(RESEARCH_INDEX.read_text(encoding='utf-8-sig'))['sources'] if s['id']=='vizwright-design-standards')
  self.assertTrue(reusable(row,'code'))
  self.assertFalse(reusable(row,'assets'))

 def test_page_cases_find_evidence_relationships(self):
  cases=json.loads(INDEX.read_text(encoding='utf-8-sig'))['page_cases']
  self.assertEqual(len(cases),len({page['id'] for page in cases}))
  probes={
   '固定门店日店均反转 样本覆盖':'store-pool-bridge',
   '双十一 活动复盘 触点 截图':'wos-channel-proof',
   '前后对照 门店改造 现场图':'wos-store-before-after',
   '学术 蓝白 学院汇报':'xjtu-blue-white-academic',
   '学术 红白 章节':'stanford-red-white-academic',
  }
  for query,want in probes.items():
   with self.subTest(query=query):
    match=search_pages(query,cases,1)[0]
    self.assertEqual(match['id'],want)
    destination=match['url']
    if not destination.startswith('https://'):
     target=(INDEX.parent/destination).resolve()
     self.assertTrue(target.is_relative_to(INDEX.parent.parent.resolve()) and target.is_file())
    self.assertTrue(all(match[field] for field in ('locator','focus','composition','condition','pptx','url')))
  self.assertFalse(search_pages('无法配对的陌生问题',cases))

 def test_retired_page_cases_are_absent_from_default_search(self):
  catalog=json.loads(INDEX.read_text(encoding='utf-8-sig'))
  retired=set(catalog['retired_case_ids'])
  visible={case['id'] for case in search_pages('',catalog['page_cases'])}
  self.assertTrue({'dense-ft-vocabulary','cn-training-budget','sale-channel'} <= retired)
  self.assertFalse(retired & visible)
  self.assertTrue({'wos-channel-proof','sansan-beauty-category','cn-douyin-search','store-pool-bridge'} <= visible)

if __name__=='__main__':unittest.main(verbosity=2)
