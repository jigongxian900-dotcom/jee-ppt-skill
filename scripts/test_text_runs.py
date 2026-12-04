import copy,json,tempfile,unittest
from pathlib import Path
from text_runs import validated_runs
from native_pptx import build
from build import svg
from engine import compile_page
from layer_contract import audit_layers
from pptx import Presentation
from pptx.dml.color import RGBColor

class RunsTests(unittest.TestCase):
 def fixture(self,p):
  o=dict(id='t',kind='text',text='Revenue 155 improves',x=30,y=35,w=720,h=80,size=36,color='#112233',font='Arial',single_line=True,runs=[dict(text='Revenue '),dict(text='155',color='#C33316',bold=True,italic=True),dict(text=' improves')])
  d=dict(size=[800,450],pages=[dict(id='p',title='Test',background='#FFFFFF',components=[dict(id='c',type='primitives',ops=[o])])],layer_contract=dict(native_text=[dict(page_id='p',object_id='t',text=o['text'])]))
  f=p/'test.pptx';build(d,f);(p/'page-01.svg').write_text(svg(compile_page(d['pages'][0],d['size'])),encoding='utf8')
  return d,f
 def test_dual_roundtrip(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td);d,f=self.fixture(p);r=audit_layers(d,f,p);self.assertEqual(r['status'],'pass',r)
   sh=Presentation(f).slides[0].shapes[0];self.assertEqual(len(sh.text_frame.paragraphs[0].runs),3)
 def test_validation_rejects(self):
  base=dict(text='a',single_line=True,runs=[dict(text='a')])
  bads=[dict(runs=[]),dict(runs=[dict(text='b')]),dict(runs=[dict(text='a',size=44)]),dict(runs=[dict(text='a',bold=1)]),dict(runs=[dict(text='a',color='red')]),dict(single_line=False),dict(text='a\nb',runs=[dict(text='a\nb')]),dict(runs=[dict(text='')]),dict(runs=None)]
  for change in bads:
   with self.subTest(change=change),self.assertRaises(ValueError):validated_runs({**base,**change})
 def test_legacy_optional(self):self.assertIsNone(validated_runs(dict(text='a\nb')))
 def test_ppt_faults(self):
  for fault in ('color','bold','italic','text','count','size','wrap','autofit'):
   with self.subTest(fault=fault),tempfile.TemporaryDirectory() as td:
    p=Path(td);d,f=self.fixture(p);prs=Presentation(f);para=prs.slides[0].shapes[0].text_frame.paragraphs[0];run=para.runs[1]
    if fault=='color':run.font.color.rgb=RGBColor(0,0,0)
    elif fault=='bold':run.font.bold=False
    elif fault=='italic':run.font.italic=False
    elif fault=='text':run.text='150'
    elif fault=='count':para.add_run().text='x'
    elif fault=='size':run.font.size=para.runs[0].font.size+12700
    elif fault=='wrap':prs.slides[0].shapes[0].text_frame.word_wrap=True
    elif fault=='autofit':
     from pptx.enum.text import MSO_AUTO_SIZE
     prs.slides[0].shapes[0].text_frame.auto_size=MSO_AUTO_SIZE.SHAPE_TO_FIT_TEXT
    prs.save(f);self.assertEqual(audit_layers(d,f,p)['status'],'fail')
 def test_svg_faults(self):
  import xml.etree.ElementTree as ET
  for fault in ('color','weight','italic','text','count','offset'):
   with self.subTest(fault=fault),tempfile.TemporaryDirectory() as td:
    p=Path(td);d,f=self.fixture(p);file=p/'page-01.svg';root=ET.fromstring(file.read_text(encoding='utf8'));span=root.find('.//{http://www.w3.org/2000/svg}tspan')
    if fault=='color':span.set('fill','#FF0000')
    elif fault=='weight':span.set('font-weight','700')
    elif fault=='italic':span.set('font-style','italic')
    elif fault=='text':span.text='WRONG'
    elif fault=='count':root.find('.//{http://www.w3.org/2000/svg}text').remove(span)
    else:span.set('dx','20')
    file.write_text(ET.tostring(root,encoding='unicode'),encoding='utf8');self.assertEqual(audit_layers(d,f,p)['status'],'fail')
if __name__=='__main__':unittest.main()
