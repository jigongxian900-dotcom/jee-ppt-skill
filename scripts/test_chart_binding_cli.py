"""CLI output-safety tests; no Office, network or upstream code execution."""
import contextlib
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import chart_bindings as bindings


class ReportSafetyTests(unittest.TestCase):
    def call(self, argv, action):
        out=io.StringIO()
        with patch.object(sys,'argv',['chart_bindings.py',*map(str,argv)]), patch.object(bindings,'refresh_pptx',side_effect=action) as refresh, contextlib.redirect_stdout(out):
            code=bindings.main()
        return code,json.loads(out.getvalue()),refresh.call_count

    def test_existing_inputs_reports_and_hardlink_are_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);src=root/'source.pptx';src.write_bytes(b'original')
            config=root/'bindings.json';config.write_bytes(b'configuration')
            existing=root/'old-report.json';existing.write_bytes(b'old evidence')
            alias=root/'alias.json';os.link(src,alias)
            for report in (src,config,existing,alias):
                with self.subTest(report=report.name):
                    before=report.read_bytes()
                    code,result,calls=self.call([src,'--report',report],lambda *a,**kw: {'status':'pass'})
                    self.assertEqual((code,calls),(2,0));self.assertEqual(result['status'],'fail')
                    self.assertEqual(report.read_bytes(),before)
            self.assertEqual(src.read_bytes(),b'original')

    def test_explicit_and_default_output_conflicts_stop_before_refresh(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);src=root/'source.pptx';src.write_bytes(b'original')
            for explicit in (False,True):
                out=root/('custom.pptx' if explicit else 'source-refreshed.pptx')
                argv=[src,'--report',out]+(['--out',out] if explicit else [])
                code,_,calls=self.call(argv,lambda *a,**kw: {'status':'pass'})
                self.assertEqual((code,calls),(2,0));self.assertFalse(out.exists())

    def test_new_report_contains_actual_result(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);src=root/'source.pptx';report=root/'report.json'
            src.write_bytes(b'original')
            code,result,calls=self.call([src,'--report',report],lambda *a,**kw: {'status':'pass','bindings_updated':6})
            self.assertEqual((code,calls),(0,1));self.assertEqual(json.loads(report.read_text()),result)

    def test_report_created_during_refresh_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);report=root/'report.json';src=root/'source.pptx';src.write_bytes(b'original')
            def action(*args,**kw):
                report.write_text('other evidence');return {'status':'pass','output':'finished.pptx'}
            code,result,calls=self.call([src,'--report',report],action)
            self.assertEqual((code,calls),(2,1));self.assertEqual(report.read_text(),'other evidence')
            self.assertEqual(result['refresh_result']['status'],'pass')

    def test_review_required_report_does_not_claim_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);report=root/'report.json'
            def action(*args,**kw):raise bindings.BindingReviewRequired('threshold crossed')
            code,result,calls=self.call([root/'source.pptx','--report',report],action)
            self.assertEqual((code,calls),(3,1));self.assertEqual(result['status'],'review_required')
            self.assertEqual(json.loads(report.read_text()),result)

if __name__=='__main__':unittest.main()

