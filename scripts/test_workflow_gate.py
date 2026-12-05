import tempfile,unittest,hashlib,json
from pathlib import Path
from workflow_gate import validate,SCHEMA
class WorkflowGateTests(unittest.TestCase):
 def base(self):return {'schema':SCHEMA,'project_id':'test','task_mode':'full_deck','owner':'Owner','content':{'freeze_id':'freeze-1','sha256':'a'*64,'approved':True,'approved_by':'Owner','record_id':'c-1','approved_sha256':'a'*64},'design':{'version':'d1','visual_family_id':'family-a','approved':True,'approved_by':'Owner','record_id':'d-1','approved_version':'d1','calibration':{'profile':'compact','sample_count':6,'sample_types':['cover','contents','closing','dense-low','dense-high','critical'],'approved':True,'approved_by':'Owner','record_id':'cal-1'}},'pages':[{'slide_id':'s1','content_sha256':'b'*64,'design_version':'d1','visual_family_id':'family-a'}],'production':{'mode':'sequential'}}
 def test_valid_production_gate_passes(self):self.assertEqual(validate(self.base(),'production')['status'],'pass')
 def test_missing_content_freeze_fails(self):
  p=self.base();p['content']['approved']=False;self.assertEqual(validate(p,'production')['status'],'fail')
 def test_conversation_preview_must_match_the_frozen_content(self):
  p=self.base()
  p['content']['presented']={'sha256':'a'*64,'locations':['draft v1, chapter 1','draft v1, chapter 2']}
  self.assertEqual(validate(p,'content')['status'],'pass')
  p['content']['presented']['sha256']='b'*64
  self.assertIn('content_presentation_stale',[x['code'] for x in validate(p,'production')['errors']])
  p['content']['presented']['locations']=[]
  self.assertIn('content_presentation_missing',[x['code'] for x in validate(p,'content')['errors']])
 def test_standalone_module_uses_light_calibration(self):
  p=self.base();p['task_mode']='standalone_module';p['design']['calibration']={'profile':'module','sample_count':1,'sample_types':['representative'],'approved':True,'approved_by':'Owner','record_id':'cal-1'}
  self.assertEqual(validate(p,'design')['status'],'pass')
 def test_design_version_drift_fails(self):
  p=self.base();p['pages'][0]['design_version']='old';self.assertIn('page_design_stale',[x['code'] for x in validate(p,'production')['errors']])
 def test_calibration_requires_page_roles(self):
  p=self.base();p['design']['calibration']['sample_types']=['cover','dense-low','dense-high','critical','chart','process'];self.assertIn('calibration_roles',[x['code'] for x in validate(p,'design')['errors']])
 def test_parallel_plan_must_cover_each_slide_once(self):
  p=self.base();p['production']={'mode':'parallel_after_gates','max_agents':3,'plan':{'slide_ids':['s1','s2'],'waves':[['s1'],['s2']]}};p['phase_gates_passed']=True;self.assertIn('parallel_coverage',[x['code'] for x in validate(p,'production')['errors']])
 def test_parallel_wave_overlap_fails(self):
  p=self.base();p['production']={'mode':'parallel_after_gates','max_agents':3,'plan':{'slide_ids':['s1'],'waves':[['s1'],['s1']]}};p['phase_gates_passed']=True;self.assertIn('parallel_wave_coverage',[x['code'] for x in validate(p,'production')['errors']])
 def test_parallel_requires_gate_pass(self):
  p=self.base();p['production']={'mode':'parallel_after_gates','max_agents':3,'plan':{'slide_ids':['s1'],'waves':[['s1']]}};self.assertIn('parallel_before_gates',[x['code'] for x in validate(p,'production')['errors']])
 def test_export_requires_independent_review_and_owner_approval(self):
  p=self.base()
  with tempfile.TemporaryDirectory() as td:
   f=Path(td)/'x.png';f.write_bytes(b'fake png');h=hashlib.sha256(b'fake png').hexdigest();p['pages'][0].update({'render':{'path':'x.png','sha256':h},'review':{'status':'pass','reviewer':'Reviewer','render_sha256':h},'owner_approval':{'approved':True,'approved_by':'Owner','record_id':'a1','render_sha256':h}})
   self.assertEqual(validate(p,'export',td)['status'],'pass')
 def test_render_path_cannot_escape_project_root(self):
  p=self.base()
  with tempfile.TemporaryDirectory() as td:
   p['pages'][0].update({'render':{'path':'../outside.png','sha256':'c'*64},'review':{'status':'pass','reviewer':'Reviewer','render_sha256':'c'*64}})
   Path(td).parent.joinpath('outside.png').write_bytes(b'fake')
   self.assertIn('render_stale',[x['code'] for x in validate(p,'review',td)['errors']])
 def test_stale_render_hash_fails(self):
  p=self.base()
  with tempfile.TemporaryDirectory() as td:
   Path(td,'x.png').write_bytes(b'not same');p['pages'][0].update({'render':{'path':'x.png','sha256':'c'*64},'review':{'status':'pass','reviewer':'Reviewer','render_sha256':'c'*64},'owner_approval':{'approved':True,'approved_by':'Owner','record_id':'a1','render_sha256':'c'*64}})
   self.assertIn('render_stale',[x['code'] for x in validate(p,'export',td)['errors']])

 def frozen_project(self):
  from proposal_workbench import SCHEMA as MANUSCRIPT, frozen, update
  manuscript = {
      'schema': MANUSCRIPT, 'project_id': 'proof', 'title': 'Proof', 'owner': 'Owner', 'task_mode': 'full_deck',
      'chapters': [
          {'id':'first', 'title':'Evidence', 'pages':[{'id':'s1','title':'Finding','body':'Evidence','notes':'Explain.'}]},
          {'id':'last', 'title':'Decision', 'pages':[{'id':'s2','title':'Action','body':'Next step','notes':'Connect.'}]},
      ],
      'review': {'threads': [], 'pages': {}, 'chapters': {}, 'history': [], 'visual': {}},
  }
  for chapter in manuscript['chapters']:
      update(manuscript, {'action':'confirm_chapter', 'id':chapter['id']})
  project = {**self.base(), **json.loads(json.dumps(frozen(manuscript)))}
  for page in project['pages']:
      page.update(design_version='d1', visual_family_id='family-a')
  return manuscript, project

 def test_workbench_frozen_pages_bind_order_and_copy(self):
  _, project = self.frozen_project()
  self.assertEqual(validate(project,'production')['status'],'pass')
  project['pages'].reverse()
  project['pages'][0]['content_sha256'] = 'f' * 64
  errors = validate(project,'production')['errors']
  self.assertIn('frozen_page_order_changed',[entry['code'] for entry in errors])
  self.assertIn(('frozen_page_content_changed','s2'),[(entry['code'], entry['scope']) for entry in errors])

 def test_live_workbench_draft_displaces_old_approval(self):
  from proposal_workbench import update
  manuscript, project = self.frozen_project()
  with tempfile.TemporaryDirectory() as folder:
      filename = Path(folder)/'manuscript.json'
      filename.write_text(json.dumps(manuscript),encoding='utf-8')
      self.assertEqual(validate(project,'production',manuscript=filename)['status'],'pass')
      manuscript['chapters'][1]['pages'][0]['body'] = 'Revised next step.'
      filename.write_text(json.dumps(manuscript),encoding='utf-8')
      errors = validate(project,'production',manuscript=filename)['errors']
      self.assertIn('live_manuscript_unconfirmed',[entry['code'] for entry in errors])
      update(manuscript, {'action':'confirm_chapter', 'id':'last'})
      filename.write_text(json.dumps(manuscript),encoding='utf-8')
      errors = validate(project,'production',manuscript=filename)['errors']
      self.assertIn('live_manuscript_changed',[entry['code'] for entry in errors])
if __name__=='__main__':unittest.main(verbosity=2)


