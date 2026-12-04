import copy,json,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from chart_quality import audit
from content_review import audit_copy
from audit_coverage import CoverageRun, acceptance_coverage
class CoverageTests(unittest.TestCase):
 def base(self):
  return {'sources':{'s':{'n':20}},'pages':[{'id':'p','components':[{'id':'t','type':'primitives','ops':[{'kind':'text','id':'x','text':'样本20件'}]}]}]}
 def test_empty_legacy_pass_not_verified(self):
  d=self.base(); a=audit(d); c=audit_copy(d)
  self.assertEqual(a['status'],'pass');self.assertEqual(c['status'],'pass')
  self.assertEqual(a['coverage']['semantic']['state'],'not_checked')
  self.assertEqual(c['coverage']['claims']['state'],'not_checked')
  self.assertEqual(acceptance_coverage(d,a,c)['status'],'not_certified')
 def test_empty_contract_not_checked(self):
  d=self.base();d['pages'][0]['content_contract']={}
  self.assertEqual(audit_copy(d)['coverage']['claims']['state'],'not_checked')
 def test_claim_no_evidence_does_not_claim_provenance(self):
  d=self.base();d['pages'][0]['content_contract']={'claims':[{'object_id':'x'}]}
  r=audit_copy(d);self.assertEqual(r['coverage']['claims']['state'],'declared')
  self.assertEqual(r['coverage']['evidence_refs']['state'],'not_checked')
 def test_partial_pages(self):
  d=self.base();d['pages'][0]['content_contract']={'claims':[{'object_id':'x','evidence_refs':[{'source_id':'s','path':'n'}]}]}
  d['pages'].append({'id':'p2','components':[]})
  self.assertEqual(audit_copy(d)['coverage']['claims']['state'],'partial')
 def test_missing_fact_still_fails(self):
  d=self.base();d['pages'][0]['content_contract']={'protected_facts':[{'text':'仅示例','placement':'visible'}]}
  r=audit_copy(d);self.assertEqual(r['status'],'fail')
  self.assertEqual(r['coverage']['protected_facts']['state'],'declared')
 def test_wrong_number_still_fails(self):
  d=self.base();d['pages'][0]['components'][0]['ops'][0]['text']='样本21件'
  d['pages'][0]['content_contract']={'claims':[{'object_id':'x','evidence_refs':[{'source_id':'s','path':'n'}]}]}
  self.assertEqual(audit_copy(d)['status'],'fail')
 def chart(self):
  d=self.base();d['pages'][0]['components']=[{'id':'w','type':'chart','spec':{'kind':'waterfall','title':'桥图','data':{'start':100,'changes':[{'name':'A','value':20}],'end':120}}}];return d
 def test_structural_without_semantics(self):
  r=audit(self.chart());self.assertEqual(r['status'],'pass')
  self.assertEqual(r['coverage']['structural']['state'],'checked')
  self.assertEqual(r['coverage']['semantic']['state'],'not_checked')
 def test_empty_or_unknown_semantics_not_checked(self):
  for c in ({},{'task':'change'},{'madeup':True}):
   d=self.chart();d['pages'][0]['components'][0]['spec']['semantic_contract']=c
   self.assertEqual(audit(d)['coverage']['semantic']['state'],'not_checked')
 def test_bad_chart_still_fails(self):
  d=self.chart();d['pages'][0]['components'][0]['spec']['data']['end']=125
  self.assertEqual(audit(d)['status'],'fail')
 def test_invalid_contract_still_fails(self):
  d=self.base();d['pages'][0]['content_contract']='bad'
  self.assertEqual(audit_copy(d)['status'],'fail')
 def test_primitives_not_auto_chart(self):
  d=self.base();d['pages'][0]['components'][0]['ops'].append({'id':'bar','kind':'rect','x':0,'y':0,'w':500,'h':100,'color':'#FF0000'})
  self.assertEqual(audit(d)['coverage']['structural']['state'],'not_checked')
 def test_null_assertion_not_verified(self):
  d=self.chart();d['pages'][0]['components'][0]['spec']['semantic_contract']={'comparison_compatible':None}
  r=audit(d);self.assertEqual(r['status'],'warn')
  self.assertEqual(r['coverage']['semantic']['state'],'declared')


class CoverageWriteTests(unittest.TestCase):
    def test_windows_destination_lock_can_clear_before_atomic_replace(self):
        with TemporaryDirectory() as tmp:
            output = Path(tmp)
            error = PermissionError("Temporary Windows sharing violation")
            error.winerror = 5
            replace = Path.replace
            locked = True

            def briefly_locked(path, destination):
                nonlocal locked
                if locked:
                    locked = False
                    raise error
                return replace(path, destination)

            with patch.object(Path, "replace", briefly_locked), patch("audit_coverage.sleep") as pause:
                run = CoverageRun(output, output / "input.json")

            pause.assert_called_once_with(0.02)
            report = json.loads(run.path.read_text(encoding="utf-8"))
            self.assertEqual(report["run_id"], run.data["run_id"])
            self.assertFalse(run.path.with_suffix(".pending.json").exists())


if __name__=='__main__':unittest.main()
