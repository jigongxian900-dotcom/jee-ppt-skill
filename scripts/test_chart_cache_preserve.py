import copy
import io
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from lxml import etree as E
from pptx import Presentation
from pptx.oxml.ns import qn
from native_pptx import build
from chart_bindings import refresh_pptx,attach_bindings,BindingError,BindingReviewRequired
from test_chart_bindings import fixture,change_xlsx_only,shape


def chart(prs):return next(s.chart for sl in prs.slides for s in sl.shapes if s.has_chart)

def nondata(chart):
    node=copy.deepcopy(chart._chartSpace)
    for cache in node.findall('.//'+qn('c:numCache'))+node.findall('.//'+qn('c:strCache')):
        for pt in cache.findall(qn('c:pt')):cache.remove(pt)
    return E.tostring(node,method='c14n')


class PreserveCacheTests(unittest.TestCase):
    def make(self,root,domain='revenue'):
        d,s=fixture(domain);src=Path(root)/'source.pptx';build(d,src);attach_bindings(src,s,d)
        p=Presentation(src);c=chart(p)
        for fmt in c._chartSpace.findall('.//'+qn('c:formatCode')):fmt.text='0.000" units"'
        ext=E.SubElement(c._chartSpace,qn('c:extLst'));node=E.SubElement(ext,qn('c:ext'),uri='{local-test-preserve}')
        E.SubElement(node,'{urn:slide-master:test}opaque').text='preserve this extension'
        p.save(src);return src

    def test_revenue_and_operations_keep_nondata_xml_and_workbook(self):
        for domain,new_value in [('revenue',60),('operations',5)]:
            with self.subTest(domain=domain),tempfile.TemporaryDirectory() as tmp:
                src=self.make(tmp,domain);change_xlsx_only(src,'C2',new_value)
                p=Presentation(src);c=chart(p);before=src.read_bytes();style=nondata(c);book=c.part.chart_workbook.xlsx_part.blob
                r=refresh_pptx(src,preserve_chart_style=True);result=chart(Presentation(r['output']))
                self.assertEqual(result.series[1].values[0],new_value)
                self.assertEqual(nondata(result),style)
                self.assertEqual(result.part.chart_workbook.xlsx_part.blob,book)
                self.assertEqual(src.read_bytes(),before)

    def test_missing_cache_and_changed_point_count_refuse_no_output(self):
        for mode in ('missing','count'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as tmp:
                src=self.make(tmp);p=Presentation(src);cache=chart(p)._chartSpace.find('.//'+qn('c:numCache'))
                if mode=='missing':cache.getparent().remove(cache)
                else:cache.find(qn('c:ptCount')).set('val','99')
                p.save(src);out=Path(tmp)/'out.pptx';before=src.read_bytes()
                with self.assertRaises(BindingReviewRequired):refresh_pptx(src,out=out,preserve_chart_style=True)
                self.assertFalse(out.exists());self.assertEqual(src.read_bytes(),before)

    def test_cleanup_failure_discloses_already_published_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            src=self.make(tmp);out=Path(tmp)/'out.pptx';original=os.unlink
            def deny_temporary(path,*args,**kwargs):
                if Path(path).name.startswith('.out-'):raise PermissionError('injected cleanup denial')
                return original(path,*args,**kwargs)
            # Isolate cleanup from platform-specific publishing. Simulate an accepted
            # link that leaves the temporary name present, even on restricted Windows.
            def leave_temp(path, target):
                with Path(target).open("xb") as output:
                    output.write(Path(path).read_bytes())
            with patch('chart_bindings.os.link',side_effect=leave_temp), patch('chart_bindings.os.unlink',side_effect=deny_temporary):
                result=refresh_pptx(src,out=out,preserve_chart_style=True)
            self.assertEqual(result['status'],'pass');self.assertTrue(out.exists())
            self.assertEqual(result['warnings'][0]['code'],'temporary_cleanup_failed')
            Presentation(out)

    @unittest.skipUnless(os.name == "nt", "Windows-only no-clobber rename")
    def test_windows_link_denial_keeps_existing_output_created_during_commit(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = self.make(tmp)
            original = src.read_bytes()
            out = Path(tmp) / "new.pptx"
            denied = PermissionError("Hard link denied")
            denied.winerror = 5
            def conflict(path, target):
                target.write_bytes(b"concurrent output")
                raise denied
            with patch("chart_bindings.os.link", side_effect=conflict):
                with self.assertRaisesRegex(BindingError, "without overwriting"):
                    refresh_pptx(src, out=out)
            self.assertEqual(out.read_bytes(), b"concurrent output")
            self.assertEqual(src.read_bytes(), original)
            self.assertFalse(list(Path(tmp).glob(".new-*.pptx")))
            with patch("chart_bindings.os.link", side_effect=denied):
                result = refresh_pptx(src, preserve_chart_style=True)
            self.assertEqual(result["warnings"], [])
            Presentation(result["output"])

    def test_point_metadata_and_sparse_values(self):
        with tempfile.TemporaryDirectory() as tmp:
            src=self.make(tmp);p=Presentation(src);c=chart(p)
            point=c._chartSpace.findall('.//'+qn('c:numCache'))[1].find(qn('c:pt'))
            point.set('formatCode','0.0000');p.save(src)
            change_xlsx_only(src,'C2',60)
            out=refresh_pptx(src,preserve_chart_style=True)['output'];c=chart(Presentation(out))
            self.assertEqual(c._chartSpace.findall('.//'+qn('c:numCache'))[1].find(qn('c:pt')).get('formatCode'),'0.0000')
            from chart_bindings import _chart_snapshot,_refresh_cache_preserving_style
            snap=_chart_snapshot(next(sh for sl in Presentation(out).slides for sh in sl.shapes if sh.has_chart))
            snap['series'][1]['values'][1]=None
            _refresh_cache_preserving_style(snap)
            points=snap['shape'].chart._chartSpace.findall('.//'+qn('c:numCache'))[1].findall(qn('c:pt'))
            self.assertEqual([pt.get('idx') for pt in points],['0','2'])
            snap['series'][1]['values'][1]=65
            _refresh_cache_preserving_style(snap)
            points=snap['shape'].chart._chartSpace.findall('.//'+qn('c:numCache'))[1].findall(qn('c:pt'))
            self.assertEqual([pt.get('idx') for pt in points],['0','1','2'])
            self.assertEqual(points[0].get('formatCode'),'0.0000')

    def test_output_created_at_commit_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            src=self.make(tmp);out=Path(tmp)/'out.pptx';original=os.link
            def competing_publish(old,new):
                Path(new).write_bytes(b'other output');return original(old,new)
            with patch('chart_bindings.os.link',side_effect=competing_publish):
                with self.assertRaises(BindingError):refresh_pptx(src,out=out,preserve_chart_style=True)
            self.assertEqual(out.read_bytes(),b'other output')
            self.assertEqual(list(Path(tmp).glob('.out-*.pptx')),[])

if __name__=='__main__':unittest.main()
