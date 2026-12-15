import unittest,tempfile,zipfile,subprocess,sys,io
from unittest.mock import patch
from pathlib import Path
import native_chart_theme as m
P=Path(__file__).parent
def make_fixture(path):
 from pptx import Presentation
 from pptx.chart.data import CategoryChartData
 from pptx.enum.chart import XL_CHART_TYPE
 from pptx.util import Inches
 r=Presentation()
 for kind in (XL_CHART_TYPE.BAR_CLUSTERED,XL_CHART_TYPE.COLUMN_CLUSTERED):
  sl=r.slides.add_slide(r.slide_layouts[6]);data=CategoryChartData();data.categories=['A','B'];data.add_series('Count',[96,72]);sl.shapes.add_chart(kind,Inches(1),Inches(1),Inches(8),Inches(4),data)
 r.save(path)
class ThemeTests(unittest.TestCase):
 def setUp(self):self.t=tempfile.TemporaryDirectory();self.dir=Path(self.t.name);self.out=self.dir/'out.pptx';self.src=self.dir/'source.pptx';make_fixture(self.src)
 def tearDown(self):self.t.cleanup()
 def no_artifact(self):self.assertFalse(self.out.exists());self.assertFalse(list(self.dir.glob('.native-chart-theme-*')))
 def test_success_preserves_every_nonchart_part(self):
  r=m.style_native_charts(self.src,self.out);self.assertEqual(r['charts'],2);self.assertTrue(r['nonchart_parts_byte_identical']);self.assertTrue(r['chart_data_and_workbook_refs_unchanged']);self.assertTrue(r['published'])
 def test_existing_output_refused(self):
  self.out.write_bytes(b'KEEP')
  with self.assertRaises(ValueError):m.style_native_charts(self.src,self.out)
  self.assertEqual(self.out.read_bytes(),b'KEEP')
 def test_source_overwrite_refused(self):
  with self.assertRaises(ValueError):m.style_native_charts(self.src,self.src)
 def test_invalid_style_refused(self):
  for args in [('', 'CCD1D5'),('Microsoft YaHei','bad'),('Microsoft YaHei',None)]:
   with self.assertRaises(ValueError):m.style_native_charts(self.src,self.out,*args)
  self.no_artifact()
 def test_mid_transform_failure_removes_temporary(self):
  original=m._style_chart;count=0
  def fail(raw,*args):
   nonlocal count;count+=1
   if count==2:raise RuntimeError('injected transform failure')
   return original(raw,*args)
  with patch.object(m,'_style_chart',side_effect=fail):
   with self.assertRaisesRegex(RuntimeError,'injected'):m.style_native_charts(self.src,self.out)
  self.no_artifact()
 def test_post_transform_data_corruption_is_rejected(self):
  original=m._style_chart
  def corrupt(raw,*args):
   r=m._parse(original(raw,*args));r.xpath('//c:numRef//c:v',namespaces=m.N)[0].text='999';return m.E.tostring(r)
  with patch.object(m,'_style_chart',side_effect=corrupt):
   with self.assertRaisesRegex(m.ThemeError,'data/reference'):m.style_native_charts(self.src,self.out)
  self.no_artifact()
 def test_verify_error_no_final(self):
  with patch.object(m,'_verify_package',side_effect=m.ThemeError('verify fail')):
   with self.assertRaises(m.ThemeError):m.style_native_charts(self.src,self.out)
  self.no_artifact()
 def test_publication_failure_no_final(self):
  with patch.object(m.os,'link',side_effect=OSError('no hardlinks')):
   with self.assertRaises(OSError):m.style_native_charts(self.src,self.out)
  self.no_artifact()
 @unittest.skipUnless(m.os.name=='nt','Windows no-clobber rename')
 def test_windows_denied_link_publishes_verified_file(self):
  err=PermissionError('no hardlinks');err.winerror=5
  with patch.object(m.os,'link',side_effect=err):r=m.style_native_charts(self.src,self.out)
  self.assertEqual(m.hashlib.sha256(self.out.read_bytes()).hexdigest(),r['output_sha256'])
  self.assertFalse(r['warnings']);self.assertFalse(list(self.dir.glob('.native-chart-theme-*')))
 @unittest.skipUnless(m.os.name=='nt','Windows no-clobber rename')
 def test_windows_rename_preserves_competing_output(self):
  def race(src,dst):
   Path(dst).write_bytes(b'RIVAL');err=PermissionError('denied');err.winerror=5;raise err
  with patch.object(m.os,'link',side_effect=race):
   with self.assertRaises(FileExistsError):m.style_native_charts(self.src,self.out)
  self.assertEqual(self.out.read_bytes(),b'RIVAL')
  self.assertFalse(list(self.dir.glob('.native-chart-theme-*')))
 def test_competing_publisher_not_overwritten(self):
  def race(src,dst):Path(dst).write_bytes(b'OTHER');raise FileExistsError('race')
  with patch.object(m.os,'link',side_effect=race):
   with self.assertRaises(FileExistsError):m.style_native_charts(self.src,self.out)
  self.assertEqual(self.out.read_bytes(),b'OTHER');self.assertFalse(list(self.dir.glob('.native-chart-theme-*')))
 def test_cleanup_after_publication_is_disclosed(self):
  original=Path.unlink
  def fail(p,*a,**kw):
   if p.name.startswith('.native-chart-theme-'):raise OSError('cleanup denied')
   return original(p,*a,**kw)
  with patch.object(Path,'unlink',fail):r=m.style_native_charts(self.src,self.out)
  self.assertTrue(self.out.exists());self.assertEqual(len(r['warnings']),1)
 def test_invalid_zip_no_output(self):
  bad=self.dir/'bad.pptx';bad.write_bytes(b'no zip')
  with self.assertRaises(zipfile.BadZipFile):m.style_native_charts(bad,self.out)
  self.no_artifact()
 def test_no_chart_refused(self):
  bad=self.dir/'nochart.pptx'
  with zipfile.ZipFile(bad,'w') as z:z.writestr('test','x')
  with self.assertRaisesRegex(m.ThemeError,'No supported'):m.style_native_charts(bad,self.out)
  self.no_artifact()
 def test_unsupported_plot_refused(self):
  raw=b'<c:chartSpace xmlns:c="'+m.N['c'].encode()+b'"><c:chart><c:plotArea><c:pieChart/></c:plotArea></c:chart></c:chartSpace>'
  with self.assertRaisesRegex(m.ThemeError,'bar/column'):m._style_chart(raw,'Arial','CCCCCC')
 def test_optimized_python_keeps_data_guard(self):
  code="import sys;import native_chart_theme as m;from unittest.mock import patch;orig=m._style_chart\ndef bad(raw,*args):\n r=m._parse(orig(raw,*args));r.xpath('//c:numRef//c:v',namespaces=m.N)[0].text='999';return m.E.tostring(r)\nwith patch.object(m,'_style_chart',side_effect=bad):\n try:m.style_native_charts(sys.argv[2],sys.argv[3])\n except m.ThemeError:sys.exit(0)\n sys.exit(7)"
  r=subprocess.run([sys.executable,'-O','-c',code,str(P),str(self.src),str(self.out)],capture_output=True,text=True,cwd=P);self.assertEqual(r.returncode,0,r.stderr);self.no_artifact()
if __name__=='__main__':unittest.main()
