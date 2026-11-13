import copy,json,tempfile,unittest,hashlib
from pathlib import Path
from PIL import Image
from self_evolution import (add_case,propose_lesson,support_lesson,evaluate_lesson,adopt_lesson,retire_lesson,rollback_registry,recommendations,observe_build,load_registry,recover_registry,file_hash,EvolutionError)

def write(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False),encoding='utf8')

def fixture(root,index,scenario=None,content=None,role='independent_agent',major=0):
 p=Path(root)/('case'+str(index));p.mkdir(exist_ok=True);source=p/'source.json';write(source,{'schema':'slide-master/v1','sources':{'data':{'value':index if content is None else content}},'design':{'color':str(index)}})
 image=p/'render.png';Image.new('RGB',(80,45),(index*45%255,60,110)).save(image);h=file_hash(image)
 tech=p/'technical.json';write(tech,{'status':'pass','render_sha256':h,'kind':'technical'})
 review=p/'review.json';write(review,{'status':'pass','render_sha256':h,'reviewer_role':role,'unresolved_major':major})
 base={'pass_check':{'pointer':'/status','equals':'pass'},'artifact_hash_pointer':'/render_sha256'}
 return {'id':'case-'+str(index),'scenario':scenario or 'scenario-'+str(index),'tags':['type','chart'],'source':{'kind':'own_task','locator':'synthetic-test','license':'owned','reuse':'owned'},'observation':'A declared comparison was made readable.','conditions':['Comparable data and readable output'],'not_for':['Not a universal aesthetic score'],'content_ref':{'path':str(source),'pointer':'/sources'},'evidence':{'render':{'path':str(image)},'technical':{'path':str(tech),**base},'review':{'path':str(review),**base,'reviewer_role_pointer':'/reviewer_role','unresolved_major_pointer':'/unresolved_major'}}}

def lesson(ids):return {'id':'direct-comparison','statement':'Expose the numeric support of a comparison.','scope':'comparative evidence pages','conditions':['Comparison is the reading task'],'not_for':['Do not force all pages into a numeric layout'],'tags':['chart','evidence'],'case_ids':ids}

class SelfEvolutionTests(unittest.TestCase):
 def populated(self,root):
  reg=Path(root)/'registry/registry.json';add_case(reg,fixture(root,1));add_case(reg,fixture(root,2));propose_lesson(reg,lesson(['case-1','case-2']));return reg
 def test_single_case_stays_candidate_and_no_adoption(self):
  with tempfile.TemporaryDirectory() as td:
   reg=Path(td)/'registry';add_case(reg,fixture(td,1));propose_lesson(reg,lesson(['case-1']));r=evaluate_lesson(reg,'direct-comparison');self.assertFalse(r['eligible_for_validation']);self.assertEqual(load_registry(reg)['lessons']['direct-comparison']['status'],'candidate')
   with self.assertRaises(EvolutionError):adopt_lesson(reg,'direct-comparison','current authorized task')
 def test_full_scoped_lifecycle_retrieval_and_retirement(self):
  with tempfile.TemporaryDirectory() as td:
   reg=self.populated(td);self.assertTrue(evaluate_lesson(reg,'direct-comparison')['eligible_for_validation']);self.assertEqual(load_registry(reg)['lessons']['direct-comparison']['status'],'validated')
   adopted=adopt_lesson(reg,'direct-comparison','User requested scoped skill learning in this task');self.assertEqual(adopted['status'],'adopted');self.assertEqual(len(recommendations(reg,['chart'])['recommendations']),1);self.assertEqual(recommendations(reg,['photo'])['recommendations'],[])
   self.assertNotEqual(load_registry(reg)['cases']['case-1']['user_acceptance'],'approved');retire_lesson(reg,'direct-comparison','New failure revealed a scope issue');self.assertEqual(recommendations(reg,['chart'])['recommendations'],[])
 def test_support_new_case_requires_revalidation(self):
  with tempfile.TemporaryDirectory() as td:
   reg=Path(td)/'reg';add_case(reg,fixture(td,1));propose_lesson(reg,lesson(['case-1']));add_case(reg,fixture(td,2));support_lesson(reg,'direct-comparison','case-2');self.assertTrue(evaluate_lesson(reg,'direct-comparison')['eligible_for_validation']);adopt_lesson(reg,'direct-comparison','authorized')
   add_case(reg,fixture(td,3));support_lesson(reg,'direct-comparison','case-3');self.assertEqual(recommendations(reg,['chart'])['recommendations'],[])
 def test_style_variants_do_not_count_as_distinct_content(self):
  with tempfile.TemporaryDirectory() as td:
   reg=Path(td)/'reg';add_case(reg,fixture(td,1,content=24));add_case(reg,fixture(td,2,content=24));propose_lesson(reg,lesson(['case-1','case-2']));r=evaluate_lesson(reg,'direct-comparison');self.assertFalse(r['eligible_for_validation']);self.assertEqual(r['distinct_content_count'],1)
 def test_same_scenario_does_not_validate_generalization(self):
  with tempfile.TemporaryDirectory() as td:
   reg=Path(td)/'reg';add_case(reg,fixture(td,1,scenario='same'));add_case(reg,fixture(td,2,scenario='same'));propose_lesson(reg,lesson(['case-1','case-2']));self.assertFalse(evaluate_lesson(reg,'direct-comparison')['eligible_for_validation'])
 def test_author_self_review_and_open_major_are_not_independent_passes(self):
  for role,major in [('author',0),('independent_agent',1)]:
   with self.subTest(role=role,major=major),tempfile.TemporaryDirectory() as td:
    reg=Path(td)/'reg';add_case(reg,fixture(td,1));add_case(reg,fixture(td,2,role=role,major=major));propose_lesson(reg,lesson(['case-1','case-2']));self.assertFalse(evaluate_lesson(reg,'direct-comparison')['eligible_for_validation'])
 def test_expected_failure_cannot_be_mislabeled_as_a_pass(self):
  with tempfile.TemporaryDirectory() as td:
   reg=Path(td)/'reg';a=fixture(td,1);b=fixture(td,2);p=Path(b['evidence']['technical']['path']);r=json.loads(p.read_text());r['status']='fail';write(p,r);b['evidence']['technical']['pass_check']['equals']='fail';add_case(reg,a);add_case(reg,b);propose_lesson(reg,lesson(['case-1','case-2']));self.assertFalse(evaluate_lesson(reg,'direct-comparison')['eligible_for_validation'])
 def test_changed_evidence_withholds_adopted_guidance(self):
  with tempfile.TemporaryDirectory() as td:
   reg=self.populated(td);adopt_lesson(reg,'direct-comparison','authorized');case=load_registry(reg)['cases']['case-1'];p=Path(case['evidence']['technical']['path']);p.write_text('{"status":"pass"}')
   r=recommendations(reg,['chart']);self.assertEqual(r['recommendations'],[]);self.assertEqual(len(r['withheld']),1)
 def test_reports_must_bind_to_actual_render(self):
  with tempfile.TemporaryDirectory() as td:
   reg=Path(td)/'reg';a=fixture(td,1);b=fixture(td,2);rpath=Path(b['evidence']['review']['path']);r=json.loads(rpath.read_text());r['render_sha256']='0'*64;write(rpath,r);add_case(reg,a);add_case(reg,b);propose_lesson(reg,lesson(['case-1','case-2']));self.assertFalse(evaluate_lesson(reg,'direct-comparison')['eligible_for_validation'])
 def test_rollback_preserves_history_and_monotonic_revision(self):
  with tempfile.TemporaryDirectory() as td:
   reg=self.populated(td);adopt_lesson(reg,'direct-comparison','authorized');revision=load_registry(reg)['revision'];retire_lesson(reg,'direct-comparison','scope regression');n=len((reg.parent/'events.jsonl').read_text().splitlines());rollback_registry(reg,revision,'Restore last tested guidance');self.assertGreater(load_registry(reg)['revision'],revision);self.assertEqual(len((reg.parent/'events.jsonl').read_text().splitlines()),n+1);self.assertEqual(len(recommendations(reg,['chart'])['recommendations']),1)
 def test_event_corruption_is_rejected_and_cache_recovery_is_explicit(self):
  with tempfile.TemporaryDirectory() as td:
   reg=self.populated(td);expected=load_registry(reg);write(reg,{'schema':'bad'});
   with self.assertRaises(EvolutionError):load_registry(reg)
   recover_registry(reg);self.assertEqual(load_registry(reg),expected)
   log=reg.parent/'events.jsonl';log.write_text(log.read_text().replace('propose','forged',1))
   with self.assertRaises(EvolutionError):load_registry(reg)
 def test_observation_is_local_and_omits_business_text(self):
  with tempfile.TemporaryDirectory() as td:
   out=Path(td)/'out';out.mkdir();(out/'page-01.svg').write_text('<svg/>');deck={'title':'Private Business Name','sources':{'s':{'customer':'Secret Name','value':987654}},'learning_context':{'scenario':'generic','tags':['comparison']},'pages':[{'id':'p','components':[{'type':'primitives','ops':[{'text':'Sensitive sentence'}]}]}]};r=observe_build(deck,out);text=json.dumps(r,ensure_ascii=False);self.assertNotIn('Secret Name',text);self.assertNotIn('Sensitive sentence',text);self.assertNotIn('Private Business Name',text);self.assertNotIn('987654',text);self.assertFalse(r['registry_mutated']);self.assertTrue((out/'evolution-observation.json').exists());self.assertEqual(recommendations(Path(td)/'missing')['recommendations'],[]);self.assertFalse((Path(td)/'missing').exists())
 def test_bad_hash_license_and_visual_content_pointer_fail_before_write(self):
  for mode in ('hash','license','pointer','image'):
   with self.subTest(mode=mode),tempfile.TemporaryDirectory() as td:
    reg=Path(td)/'reg';r=fixture(td,1)
    if mode=='hash':r['evidence']['render']['sha256']='0'*64
    elif mode=='license':r['source'].update(reuse='licensed',license='unknown')
    elif mode=='pointer':r['content_ref']['pointer']='/design'
    else:Path(r['evidence']['render']['path']).write_text('not a real image')
    with self.assertRaises(EvolutionError):add_case(reg,r)
    self.assertFalse(reg.exists())
 def test_existing_lock_prevents_concurrent_update(self):
  with tempfile.TemporaryDirectory() as td:
   reg=Path(td)/'reg/registry.json';reg.parent.mkdir();reg.with_suffix('.lock').write_text('other writer')
   with self.assertRaises(EvolutionError):add_case(reg,fixture(td,1))
   self.assertTrue(reg.with_suffix('.lock').exists());self.assertFalse(reg.exists())

if __name__=='__main__':unittest.main()
