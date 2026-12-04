import unittest
from evidence_pagination import paginate
class Tests(unittest.TestCase):
 def rows(self):return [{'source_id':str(i),'label':'为暂时无法到馆的读者提供容易理解且完整的服务申请说明和办理入口','value':i if i<15 else None} for i in range(16)]
 def test_all_rows_order_and_exact_labels_preserved(self):
  rows=self.rows();p=paginate(rows);flat=[r for page in p['pages'] for r in page];self.assertEqual([r['source_id'] for r in flat],[r['source_id'] for r in rows]);self.assertEqual([''.join(r['lines']) for r in flat],[r['label'] for r in rows]);self.assertTrue(all(r['font_size']==26 for r in flat))
 def test_missing_is_not_zero(self):
  p=paginate(self.rows());self.assertEqual(p['missing_source_ids'],['15']);self.assertIsNone(p['pages'][-1][-1]['value']);self.assertEqual(p['pages'][0][0]['value'],0)
 def test_duplicate_id_refused(self):
  r=self.rows();r[1]['source_id']=r[0]['source_id']
  with self.assertRaises(ValueError):paginate(r)
 def test_incompatible_values_refused(self):
  for value in [-1,201,float('nan'),float('inf'),True]:
   r=self.rows();r[0]['value']=value
   with self.assertRaises(ValueError):paginate(r)
 def test_unfit_label_not_shrunk(self):
  r=self.rows();r[0]['label']='复杂的需求描述'*100
  with self.assertRaisesRegex(ValueError,'cannot fit'):paginate(r)
 def test_page_capacity_and_shared_domain(self):
  p=paginate(self.rows());self.assertEqual(p['domain'],[0,200]);self.assertTrue(all(sum(r['height'] for r in page)<=p['body_height'] for page in p['pages']))
 def test_unbreakable_token_refused(self):
  r=self.rows();r[0]['label']='X'*500
  with self.assertRaises(ValueError):paginate(r)
 def test_missing_value_key_refused(self):
  r=self.rows();del r[0]['value']
  with self.assertRaisesRegex(ValueError,'must include value'):paginate(r)
 def test_boolean_gap_refused(self):
  with self.assertRaises(ValueError):paginate(self.rows(),gap=True)
 def test_empty_and_bad_layout_refused(self):
  with self.assertRaises(ValueError):paginate([])
  with self.assertRaises(ValueError):paginate(self.rows(),font_size=0)
if __name__=='__main__':unittest.main()



