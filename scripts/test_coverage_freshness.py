import copy,hashlib,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from build import build
class FreshnessTests(unittest.TestCase):
 def fixture(self):
  return {'schema':'slide-master/v1','title':'test','size':[1600,900],'sources':{'s':{'state':'synthetic','description':'fixture','n':20}},'pages':[{'id':'test','title':'样本','source_ids':['s'],'components':[{'id':'t','type':'primitives','ops':[{'id':'x','kind':'text','text':'样本20件','x':40,'y':40,'w':500,'h':80,'size':30,'font':'Microsoft YaHei','color':'#000000'}]}]}]}
 def run_sequence(self,mutation,stage):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td);src=p/'source.json';out=p/'out'
   d=self.fixture();src.write_text(json.dumps(d),encoding='utf8')
   build(src,out)
   before=json.loads((out/'acceptance-coverage.json').read_text('utf8'))
   self.assertEqual(before['build_state'],'completed')
   mutation(d);src.write_text(json.dumps(d),encoding='utf8')
   with self.assertRaises(Exception):build(src,out)
   after=json.loads((out/'acceptance-coverage.json').read_text('utf8'))
   self.assertNotEqual(before['run_id'],after['run_id'])
   self.assertEqual(after['source_sha256'],hashlib.sha256(src.read_bytes()).hexdigest())
   self.assertEqual(after['status'],'build_failed')
   self.assertEqual(after['failure']['stage'],stage)
   self.assertEqual(after['chart']['state'],'not_run')
   return after
 def test_success_then_content_failure_same_directory(self):
  def bad(d):d['pages'][0]['content_contract']={'protected_facts':[{'text':'不存在的必要限定'}]}
  r=self.run_sequence(bad,'content_audit')
  self.assertEqual(r['audit_outcomes']['copy'],'fail')
 def test_success_then_preflight_failure_same_directory(self):
  r=self.run_sequence(lambda d:d.update(schema='invalid'),'preflight')
  self.assertEqual(r['audit_outcomes']['chart'],'not_run')
 def test_bad_json_clears_previous_report(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td);src=p/'source.json';out=p/'out';out.mkdir()
   (out/'acceptance-coverage.json').write_text('{"status":"old"}')
   src.write_text('{bad')
   with self.assertRaises(Exception):build(src,out)
   r=json.loads((out/'acceptance-coverage.json').read_text())
   self.assertEqual(r['failure']['stage'],'source_parse')
   self.assertEqual(r['source_sha256'],hashlib.sha256(src.read_bytes()).hexdigest())
   self.assertEqual(r['copy']['state'],'not_run')
 def test_missing_source_clears_previous_report(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td);out=p/'out';out.mkdir();(out/'acceptance-coverage.json').write_text('{"status":"old"}')
   with self.assertRaises(FileNotFoundError):build(p/'missing.json',out)
   r=json.loads((out/'acceptance-coverage.json').read_text())
   self.assertEqual(r['failure']['stage'],'source_read');self.assertIsNone(r['source_sha256'])
 def test_pending_exists_before_parsing(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td);src=p/'source.json';out=p/'out';src.write_text(json.dumps(self.fixture()))
   def stop(*a,**k):
    r=json.loads((out/'acceptance-coverage.json').read_text())
    self.assertEqual(r['status'],'pending');self.assertEqual(r['stage'],'source_parse')
    self.assertIsNotNone(r['source_sha256']);raise RuntimeError('injected')
   with patch('build.resolve_image_paths',side_effect=stop):
    with self.assertRaises(RuntimeError):build(src,out)
if __name__=='__main__':unittest.main()
