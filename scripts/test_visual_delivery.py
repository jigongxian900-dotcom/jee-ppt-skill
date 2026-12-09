import json,subprocess,sys,tempfile,unittest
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

 def test_internally_consistent_late_output_cannot_pass_new_live_workflow(self):
  source=self.p/'current-source.json'; source.write_text('R70')
  workflow=self.p/'current-workflow.json'; workflow.write_text('confirmed R70')
  evidence=self.p/'e.json'
  for name in ('office-render.json','production.json'):
   path=self.p/name; rec=json.loads(path.read_text())
   rec['source_sha256']=sha(source)
   if name=='production.json': rec['workflow_manifest_sha256']=sha(workflow)
   path.write_text(json.dumps(rec))
  self.e['source_sha256']=sha(source); evidence.write_text(json.dumps(self.e))
  self.assertEqual(inspect(self.p,evidence)['status'],'blocked')
  check=lambda:inspect(self.p,evidence,current_source=source,current_workflow=workflow)['status']
  self.assertEqual(check(),'review_evidence_bound')
  workflow.write_text('confirmed R75')
  self.assertEqual(check(),'blocked')
  workflow.write_text('confirmed R70')
  source.write_text('R75')
  self.assertEqual(check(),'blocked')

 def test_final_pptx_with_failed_layer_audit_cannot_pass(self):
  production_file = self.p / 'production.json'
  production = json.loads(production_file.read_text())
  production['final_layer_audit'] = {'status': 'fail'}
  production_file.write_text(json.dumps(production))
  self.assertEqual(self.check(), 'blocked')

 def test_final_cli_distinguishes_reviewed_pptx_from_draft(self):
  command = [sys.executable, str(Path(__file__).with_name('visual_delivery.py')), str(self.p)]
  draft = subprocess.run(command, capture_output=True, text=True)
  self.assertEqual(draft.returncode, 0)
  self.assertEqual(json.loads(draft.stdout)['status'], 'draft_unreviewed')
  pending = subprocess.run([*command, '--final'], capture_output=True, text=True)
  self.assertEqual(pending.returncode, 3)
  self.assertEqual(json.loads(pending.stdout)['status'], 'draft_unreviewed')

  evidence = self.p / 'review.json'
  evidence.write_text(json.dumps(self.e), encoding='utf8')
  final_command = [*command, '--final', '--evidence', str(evidence)]
  final = subprocess.run(final_command, capture_output=True, text=True)
  self.assertEqual(final.returncode, 0)
  self.assertEqual(json.loads(final.stdout)['status'], 'review_evidence_bound')
  (self.p / 'office-1.png').write_bytes(b'new render')
  stale = subprocess.run(final_command, capture_output=True, text=True)
  self.assertEqual(stale.returncode, 2)
  self.assertEqual(json.loads(stale.stdout)['status'], 'blocked')

if __name__=='__main__':unittest.main()
