import unittest,tempfile,hashlib,copy
from pathlib import Path
from PIL import Image
from layer_contract import audit_layers
from native_pptx import build
class LayerTests(unittest.TestCase):
 def test_saved_native_and_image_checks(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td);im=p/'hero.png';Image.new('RGB',(20,20),'white').save(im)
   d={'size':[800,450],'pages':[{'id':'launch','title':'x','components':[{'id':'hero','type':'image','path':str(im),'x':400,'y':100,'w':350,'h':300},{'id':'content','type':'primitives','ops':[{'id':'headline','kind':'text','text':'可编辑标题','x':40,'y':40,'w':320,'h':60,'size':30,'color':'#111111'}]}]}],'layer_contract':{'assets':[{'page_id':'launch','object_id':'hero','sha256':hashlib.sha256(im.read_bytes()).hexdigest()}],'native_text':[{'page_id':'launch','object_id':'headline','text':'可编辑标题','safe_box':[30,30,340,100]}],'fixed_objects':[{'page_id':'launch','object_id':'hero','geometry':{'x':400,'y':100,'w':350,'h':300}}]}}
   f=p/'deck.pptx';build(d,f);self.assertEqual(audit_layers(d,f)['status'],'pass')
   bad=copy.deepcopy(d);bad['layer_contract']['assets'][0]['sha256']='0'*64;self.assertEqual(audit_layers(bad,f)['status'],'fail')
   bad=copy.deepcopy(d);bad['layer_contract']['native_text'][0]['safe_box']=[0,0,100,100];self.assertEqual(audit_layers(bad,f)['status'],'fail')
   from pptx import Presentation
   prs=Presentation(f);prs.slides[0].shapes[1].text='被替换';prs.save(f);self.assertEqual(audit_layers(d,f)['status'],'fail')
 def test_no_contract_does_not_claim_saved_audit(self):self.assertEqual(audit_layers({'pages':[]})['status'],'not_requested')

class CrossFormatLayerTests(unittest.TestCase):
 def fixture(self,p,display_effects=False):
  from build import svg
  from engine import compile_page
  ops=[dict(id='title',kind='text',text='先验证场景\n再扩大部署',x=40,y=40,w=520,h=130,size=34,color='#abCdEf',font='Microsoft YaHei',bold=True),
       dict(id='quote',kind='text',text='Evidence before scale.',x=40,y=200,w=520,h=55,size=24,color='#abCdEf',font='Georgia',italic=True),
       dict(id='amount',kind='text',text='¥ 192,000',x=40,y=280,w=520,h=60,size=30,color='#abCdEf',font='Georgia',align='right')]
  if display_effects:
   ops[0]['text_effects']={
    'tracking': -0.8, 'outline': {'width': 1.2, 'color': '#141917'},
    'gradient': ['#6D9C81', '#294F3C'],
   }
  rules=[dict(page_id='pilot',object_id=o['id'],text=o['text'],style={k:o.get(k,default) for k,default in [('font','Microsoft YaHei'),('size',18),('bold',False),('italic',False),('color','#292929'),('line_height',1.4)]}) for o in ops]
  d=dict(size=[800,450],pages=[dict(id='pilot',title='pilot',background='#FFFFFF',components=[dict(id='content',type='primitives',ops=ops)])],layer_contract=dict(native_text=rules))
  f=p/'deck.pptx';build(d,f);(p/'page-01.svg').write_text(svg(compile_page(d['pages'][0],d['size'])),encoding='utf8');return d,f

 def test_locked_copy_and_display_effects_audit_both_formats(self):
  import xml.etree.ElementTree as ET
  from pptx import Presentation
  from pptx.oxml.ns import qn

  with tempfile.TemporaryDirectory() as td:
   p=Path(td)
   deck, pptx=self.fixture(p, display_effects=True)
   checked=audit_layers(deck, pptx, p)
   self.assertEqual(checked['status'], 'pass', checked['findings'])

   prs=Presentation(pptx)
   run=prs.slides[0].shapes[0].text_frame.paragraphs[1].runs[0]
   props=run._r.get_or_add_rPr()
   props.remove(props.find(qn('a:ln')))
   quote=prs.slides[0].shapes[1]
   quote._element.getparent().remove(quote._element)
   prs.save(pptx)

   svg_file=p/'page-01.svg'
   tree=ET.parse(svg_file)
   tree.find('.//{http://www.w3.org/2000/svg}stop').set('stop-color', '#000000')
   tree.write(svg_file, encoding='utf8')
   findings=audit_layers(deck, pptx, p)['findings']
   self.assertIn({'code':'SAVED_NATIVE_TEXT_EFFECTS_CHANGED','detail':'title'}, findings)
   self.assertIn({'code':'SAVED_SVG_TEXT_EFFECTS_CHANGED','detail':'title'}, findings)
   self.assertIn({'code':'NATIVE_TEXT_CHECK_FAILED','detail':'Saved layer object missing or ambiguous: quote'}, findings)
 def test_multilingual_styles_case_insensitive_color_default_lineheight_and_hashes(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td);d,f=self.fixture(p);r=audit_layers(d,f,p)
   self.assertEqual(r['status'],'pass',r['findings']);self.assertTrue(r['svg_artifact_checked']);self.assertIn('page-01.svg',r['artifact_hashes'])
 def test_svg_failure_injections(self):
  import xml.etree.ElementTree as ET
  for fault in ('text','font','italic','baseline','missing'):
   with self.subTest(fault=fault),tempfile.TemporaryDirectory() as td:
    p=Path(td);d,f=self.fixture(p);path=p/'page-01.svg';root=ET.fromstring(path.read_text(encoding='utf8'));groups=[n for n in root if n.tag.endswith('g')];title=list(groups[0]);quote=list(groups[1])[0]
    if fault=='text':title[0].text='改错的内容'
    elif fault=='font':title[0].set('font-family','SimSun')
    elif fault=='italic':quote.set('font-style','normal')
    elif fault=='baseline':title[1].set('y',str(float(title[1].get('y'))+5))
    elif fault=='missing':root.remove(groups[0])
    path.write_text(ET.tostring(root,encoding='unicode'),encoding='utf8')
    self.assertEqual(audit_layers(d,f,p)['status'],'fail')
 def test_east_asian_font_and_saved_box_fail(self):
  from pptx import Presentation
  from pptx.oxml.ns import qn
  for fault in ('ea','box','alignment'):
   with self.subTest(fault=fault),tempfile.TemporaryDirectory() as td:
    p=Path(td);d,f=self.fixture(p);prs=Presentation(f);sh=prs.slides[0].shapes[0]
    if fault=='ea':sh.text_frame.paragraphs[0].runs[0]._r.get_or_add_rPr().find(qn('a:ea')).set('typeface','SimSun')
    elif fault=='box':sh.left+=19050
    else:
     from pptx.enum.text import PP_ALIGN
     prs.slides[0].shapes[2].text_frame.paragraphs[0].alignment=PP_ALIGN.LEFT
    prs.save(f);self.assertEqual(audit_layers(d,f,p)['status'],'fail')

if __name__=='__main__':unittest.main()
