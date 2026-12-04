import json,tempfile,unittest
from pathlib import Path
from visual_delivery import inspect,sha
class Gate(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.p=Path(self.t.name)
  (self.p/'office-final.pptx').write_bytes(b'pptx');(self.p/'office-1.png').write_bytes(b'png')
  (self.p/'office-render.json').write_text(json.dumps({'status':'rendered_saved_reopened','page_count':1,'generation_id':'generation-1','source_sha256':'source-1','pptx_sha256':sha(self.p/'office-final.pptx'),'render_hashes':{'1':sha(self.p/'office-1.png')}}))
  (self.p/'production.json').write_text(json.dumps({'generation_id':'generation-1','source_sha256':'source-1','office':{'status':'rendered_saved_reopened'},'final_pptx_sha256':sha(self.p/'office-final.pptx')}))
  self.e={'generation_id':'generation-1','source_sha256':'source-1','reviewer':'self','pptx_sha256':sha(self.p/'office-final.pptx'),'pages':[dict(index=1,render_sha256=sha(self.p/'office-1.png'),unresolved_defects=[],**{k:'specific observation' for k in ['first_read','supporting_evidence','reference_fit','visual_hierarchy','legibility_and_collisions','revision_decision']})]}
 def tearDown(self):self.t.cleanup()
 def check(self):
  e=self.p/'e.json';e.write_text(json.dumps(self.e));return inspect(self.p,e)['status']
 def test_missing(self):self.assertEqual(inspect(self.p)['status'],'draft_unreviewed')
 def test_bound(self):self.assertEqual(self.check(),'review_evidence_bound')
 def test_changed_image(self): (self.p/'office-1.png').write_bytes(b'changed');self.assertEqual(self.check(),'blocked')
 def test_changed_pptx(self): (self.p/'office-final.pptx').write_bytes(b'changed');self.assertEqual(self.check(),'blocked')
 def test_open_defect(self):self.e['pages'][0]['unresolved_defects']=['major semantic issue'];self.assertEqual(self.check(),'blocked')
 def test_missing_observation(self):del self.e['pages'][0]['first_read'];self.assertEqual(self.check(),'blocked')
 def test_duplicate_page(self):self.e['pages']*=2;self.assertEqual(self.check(),'blocked')
 def test_missing_render(self):(self.p/'office-render.json').unlink();self.assertEqual(self.check(),'blocked')
 def test_zero_pages(self):
  (self.p/'office-render.json').write_text(json.dumps({'status':'rendered_saved_reopened','page_count':0}));self.e['pages']=[];self.assertEqual(self.check(),'blocked')
 def test_rebuild_no_render(self):
  (self.p/'production.json').write_text(json.dumps({'generation_id':'generation-2','source_sha256':'source-2','office':{'status':'not_requested'}}));self.assertEqual(self.check(),'blocked')
 def test_bad_rows(self):self.e['pages']=[None];self.assertEqual(self.check(),'blocked')
 def test_bad_manifest(self):(self.p/'office-render.json').write_text('{bad');self.assertEqual(self.check(),'blocked')
 def test_bad_evidence(self):
  e=self.p/'bad.json';e.write_text('{bad');self.assertEqual(inspect(self.p,e)['status'],'blocked')
 def test_wrong_generation(self):self.e['generation_id']='old';self.assertEqual(self.check(),'blocked')
 def test_old_manifest_generation(self):
  f=self.p/'office-render.json';m=json.loads(f.read_text());m['generation_id']='old';f.write_text(json.dumps(m));self.assertEqual(self.check(),'blocked')
 def test_old_manifest_png(self):
  f=self.p/'office-render.json';m=json.loads(f.read_text());m['render_hashes']['1']='old';f.write_text(json.dumps(m));self.assertEqual(self.check(),'blocked')
if __name__=='__main__':unittest.main()
