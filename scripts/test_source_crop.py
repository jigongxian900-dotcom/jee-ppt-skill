"""Opt-in original-image crop is shared by SVG and native PowerPoint."""
import json,tempfile,unittest
from pathlib import Path
from xml.etree import ElementTree as ET
from PIL import Image
from pptx import Presentation
from engine import image_op
from build import build

class SourceCropTests(unittest.TestCase):
 def fixture(self,root):
  p=root/'asset.png';Image.new('RGB',(100,100),'white').save(p)
  return dict(id='art',type='image',path=str(p),x=0,y=0,w=1600,h=900,fit='stretch')
 def test_explicit_crop_shared_svg_pptx(self):
  with tempfile.TemporaryDirectory() as td:
   r=Path(td);im=self.fixture(r);im['source_crop']=[0,0,0,.55]
   d={'schema':'slide-master/v1','title':'crop test','size':[1600,900],'sources':{'s':{'state':'synthetic','description':'Original synthetic test fixture'}},'pages':[{'id':'p1','title':'crop','source_ids':['s'],'components':[im]}]}
   p=r/'input.json';p.write_text(json.dumps(d),encoding='utf8');build(p,r/'out',True)
   xml=ET.fromstring((r/'out/page-01.svg').read_text(encoding='utf8'));ns={'s':'http://www.w3.org/2000/svg'};nested=xml.find('s:svg',ns);self.assertIsNotNone(nested);self.assertEqual(nested.get('overflow'),'hidden');self.assertAlmostEqual(float(nested.find('s:image',ns).get('height')),2000)
   pic=Presentation(r/'out/slide-master-samples.pptx').slides[0].shapes[0];self.assertAlmostEqual(pic.crop_bottom,.55);self.assertEqual(pic.image.blob,Path(im['path']).read_bytes())
 def test_no_crop_is_unchanged(self):
  with tempfile.TemporaryDirectory() as td:
   picture=image_op(self.fixture(Path(td)))
   self.assertEqual(picture['crop'],[0,0,0,0])
   self.assertEqual(picture['frame_shape'],'rectangle')
 def test_ellipse_preserves_editable_picture_and_source_crop(self):
  with tempfile.TemporaryDirectory() as td:
   r=Path(td)
   im={**self.fixture(r),'w':260,'h':260,'frame_shape':'ellipse','source_crop':[.2,.1,.2,.3],
       'frame_border':{'color':'#A68158','width':2.5}}
   source={'schema':'slide-master/v1','title':'elliptical detail','size':[1600,900],
           'sources':{'s':{'state':'synthetic','description':'Synthetic verification photo'}},
           'pages':[{'id':'p1','title':'detail','source_ids':['s'],'components':[im]}]}
   p=r/'input.json';p.write_text(json.dumps(source),encoding='utf8')
   build(p,r/'out',True)
   ns={'s':'http://www.w3.org/2000/svg'}
   svg=ET.fromstring((r/'out/page-01.svg').read_text(encoding='utf8'))
   clip=svg.find('.//s:clipPath',ns)
   self.assertEqual(clip.find('s:ellipse',ns).get('rx'),'130.0')
   self.assertEqual(svg.find('.//s:image',ns).get('clip-path'),f'url(#{clip.get("id")})')
   self.assertEqual(svg.find('s:ellipse',ns).get('stroke'),'#A68158')
   pic=Presentation(r/'out/slide-master-samples.pptx').slides[0].shapes[0]
   self.assertEqual(pic._pic.spPr.prstGeom.get('prst'),'ellipse')
   self.assertEqual(str(pic.line.color.rgb),'A68158')
   self.assertAlmostEqual(pic.crop_bottom,.3)
   self.assertEqual(pic.image.blob,Path(im['path']).read_bytes())
 def test_rejects_invalid_and_precision_empty_crop(self):
  with tempfile.TemporaryDirectory() as td:
   im=self.fixture(Path(td))
   for crop in ([0,0,0,1],[.5,0,.5,0],[0,0,0,.9999999],[0,0,0],[False,0,0,0],[0,0,float('inf'),0],[0,0,float('nan'),0]):
    with self.subTest(crop=crop),self.assertRaises(ValueError):image_op({**im,'source_crop':crop})
 def test_no_ambiguous_fit_or_fragment(self):
  with tempfile.TemporaryDirectory() as td:
   im=self.fixture(Path(td))
   for extra in ({'fit':'cover'},{'fit':'contain'},{'native_fragment':{'source_pptx':'unused'}}):
    with self.subTest(extra=extra),self.assertRaisesRegex(ValueError,'source_crop'):image_op({**im,**extra,'source_crop':[0,0,0,.55]})
if __name__=='__main__':unittest.main()

