"""Real image-route exports: local fixture bytes, SVG embedding and PPT geometry."""
import base64,json,tempfile,unittest,zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
from PIL import Image
from pptx import Presentation
from build import build
from native_pptx import I
from engine import resolve_image_paths, image_op

def deck(path='asset.png'):
    return {'schema':'slide-master/v1','title':'Synthetic image export','size':[1600,900],
      'sources':{'s':{'state':'synthetic','description':'Original test pixels, not business evidence'}},
      'pages':[{'id':'p1','title':'Synthetic','source_ids':['s'],'components':[
        {'id':'hero','type':'image','path':path,'x':120,'y':80,'w':600,'h':400,'alt':'Original synthetic raster'}]}]}

class ImageExportTests(unittest.TestCase):
    def test_png_and_jpeg_embed_same_bytes_with_exact_geometry(self):
        for ext,fmt in [('png','PNG'),('jpg','JPEG')]:
            with self.subTest(fmt=fmt),tempfile.TemporaryDirectory() as td:
                root=Path(td);asset=root/('asset.'+ext)
                Image.new('RGB',(120,80),(40,80,120)).save(asset,format=fmt)
                inp=root/'input.json';inp.write_text(json.dumps(deck(asset.name)),encoding='utf-8')
                out=root/'output';result=build(inp,out,True)
                self.assertEqual(result['pages'],1)
                svg=ET.fromstring((out/'page-01.svg').read_text(encoding='utf-8'))
                im=svg.find('{http://www.w3.org/2000/svg}image');self.assertIsNotNone(im)
                self.assertEqual(base64.b64decode(im.attrib['href'].split(',',1)[1]),asset.read_bytes())
                self.assertEqual([im.get(x) for x in ['x','y','width','height']],['120','80','600','400'])
                self.assertIn(im.attrib['href'],(out/'index.html').read_text(encoding='utf-8'))
                p=Presentation(out/'slide-master-samples.pptx');picture=p.slides[0].shapes[0]
                self.assertEqual([picture.left,picture.top,picture.width,picture.height],[I(120),I(80),I(600),I(400)])
                self.assertEqual(picture.image.blob,asset.read_bytes())
                manifest=json.loads((out/'scene-v1.json').read_text(encoding='utf-8'))
                obj=manifest['pages'][0]['objects'][0];self.assertEqual(obj['kind'],'image')
                self.assertFalse(obj['editability']['text']);self.assertFalse(obj['editability']['data'])
                asset.unlink()  # Exported SVG/HTML and PPT contain bytes; no file link dependency.
                self.assertEqual(picture.image.blob,base64.b64decode(im.attrib['href'].split(',',1)[1]))

    def test_missing_image_fails_clearly(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);inp=root/'input.json';inp.write_text(json.dumps(deck()),encoding='utf-8')
            with self.assertRaisesRegex(FileNotFoundError,'Image file not found'):build(inp,root/'output',True)

    def test_invalid_geometry_and_non_raster_fail(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);asset=root/'asset.png';asset.write_text('not image')
            inp=root/'input.json';inp.write_text(json.dumps(deck()),encoding='utf-8')
            with self.assertRaisesRegex(ValueError,'Invalid raster image'):build(inp,root/'output',True)
            d=deck();d['pages'][0]['components'][0]['w']=0;inp.write_text(json.dumps(d),encoding='utf-8')
            with self.assertRaisesRegex(ValueError,'positive w/h'):build(inp,root/'output',True)

    def test_remote_and_network_paths_are_not_loaded(self):
        for path in ['https://example.com/a.png','file://server/a.png','//server/a.png','\\\\server\\a.png','data:image/png;base64,AA']:
            with self.subTest(path=path),self.assertRaisesRegex(ValueError,'local file'):
                resolve_image_paths(deck(path),'.')

    def test_fragment_source_uses_deck_directory_and_never_mutates_input(self):
        d=deck();d['pages'][0]['components'][0]['native_fragment']={'source_pptx':'source/chapter.pptx','source_page':1,'shape_paths':['0']}
        with tempfile.TemporaryDirectory() as td:
            got=resolve_image_paths(d,td)
            self.assertEqual(got['pages'][0]['components'][0]['native_fragment']['source_pptx'],str((Path(td)/'source/chapter.pptx').resolve()))
        self.assertEqual(d['pages'][0]['components'][0]['native_fragment']['source_pptx'],'source/chapter.pptx')
        for value in ['https://example.com/source.pptx','//server/source.pptx',None]:
            d['pages'][0]['components'][0]['native_fragment']['source_pptx']=value
            with self.subTest(value=value),self.assertRaises(ValueError):resolve_image_paths(d,'.')

class ImageFramingTests(unittest.TestCase):
    def test_cover_and_contain_match_svg_and_native_geometry(self):
        # Wide and tall assets, off-center framing, and unchanged original bytes.
        for dims,fit,focal,box,crop in [
            ((200,100),'cover',[.75,.5],(120,80,100,100),(.5,0,0,0)),
            ((200,100),'cover',[0,.5],(120,80,100,100),(0,0,.5,0)),
            ((100,200),'cover',[.5,1],(120,80,100,100),(0,.5,0,0)),
            ((100,200),'cover',[.5,0],(120,80,100,100),(0,0,0,.5)),
            ((200,100),'cover',None,(120,80,100,100),(.25,0,.25,0)),
            ((200,100),'contain',None,(120,105,100,50),(0,0,0,0)),
            ((100,200),'contain',None,(145,80,50,100),(0,0,0,0)),
            ((100,100),'cover',None,(120,80,100,100),(0,0,0,0)),
            ((200,100),'stretch',None,(120,80,100,100),(0,0,0,0)),
        ]:
            with self.subTest(dims=dims,fit=fit,focal=focal),tempfile.TemporaryDirectory() as td:
                root=Path(td);asset=root/'asset.png';Image.new('RGB',dims,(40,80,120)).save(asset)
                d=deck();comp=d['pages'][0]['components'][0];comp.update(w=100,h=100,fit=fit)
                if focal is not None:comp['focal_point']=focal
                inp=root/'input.json';inp.write_text(json.dumps(d),encoding='utf-8');out=root/'output';build(inp,out,True)
                op=image_op({**comp,'path':str(asset)})
                self.assertEqual(tuple(op[k] for k in ('x','y','w','h')),box)
                for actual,expected in zip(op['crop'],crop):self.assertAlmostEqual(actual,expected)
                svg=ET.fromstring((out/'page-01.svg').read_text(encoding='utf-8'))
                ns='{http://www.w3.org/2000/svg}';im=svg.find('.//'+ns+'image');viewport=svg.find(ns+'svg')
                pic=Presentation(out/'slide-master-samples.pptx').slides[0].shapes[0]
                self.assertEqual([pic.left,pic.top,pic.width,pic.height],[I(v) for v in box])
                for actual,expected in zip([pic.crop_left,pic.crop_top,pic.crop_right,pic.crop_bottom],crop):self.assertAlmostEqual(actual,expected,places=5)
                self.assertEqual(pic.image.blob,asset.read_bytes())
                self.assertEqual(base64.b64decode(im.get('href').split(',',1)[1]),asset.read_bytes())
                if any(crop):
                    self.assertIsNotNone(viewport);self.assertEqual(viewport.get('overflow'),'hidden')
                    self.assertEqual(tuple(float(viewport.get(k)) for k in ('x','y','width','height')),box)
                    rw,rh=float(im.get('width')),float(im.get('height'))
                    self.assertAlmostEqual(-float(im.get('x'))/rw,pic.crop_left,places=5)
                    self.assertAlmostEqual(-float(im.get('y'))/rh,pic.crop_top,places=5)
                    self.assertAlmostEqual(1-box[2]/rw-pic.crop_left,pic.crop_right,places=5)
                    self.assertAlmostEqual(1-box[3]/rh-pic.crop_top,pic.crop_bottom,places=5)
                else:
                    self.assertIsNone(viewport)
                    self.assertEqual(tuple(float(im.get(k)) for k in ('x','y','width','height')),box)

    def test_cover_extreme_ratios_fail_before_export(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);asset=root/'asset.png';Image.new('RGB',(200,100)).save(asset)
            for w,h in [(1e-20,100),(100,1e-20),(1e-4,100),(100,1e-4),(1e-320,100),(100,1e308)]:
                for focal in [[.5,.5],[0,0],[1,1]]:
                    d=deck(str(asset));d['pages'][0]['components'][0].update(w=w,h=h,fit='cover',focal_point=focal)
                    inp=root/'input.json';inp.write_text(json.dumps(d),encoding='utf-8')
                    with self.subTest(w=w,h=h,focal=focal),self.assertRaisesRegex(ValueError,'image cover'):
                        build(inp,root/'output',True)

    def test_framing_validation_and_fragment_contract(self):
        with tempfile.TemporaryDirectory() as td:
            asset=Path(td)/'asset.png';Image.new('RGB',(200,100)).save(asset)
            comp={**deck()['pages'][0]['components'][0],'path':str(asset)}
            bad=[{'fit':'bad'},{'fit':None},{'focal_point':[.5,.5]},
                 {'fit':'contain','focal_point':[.5,.5]},
                 *[{'fit':'cover','focal_point':v} for v in [None,[],[.5],[0,1,2],[-.1,.5],[1.1,.5],[float('nan'),.5],[True,.5],['.5',.5]]],
                 {'fit':'cover','native_fragment':{'source_pptx':'unused'}},
                 {'fit':'contain','native_fragment':{'source_pptx':'unused'}}]
            for opts in bad:
                with self.subTest(opts=opts),self.assertRaises(ValueError):image_op({**comp,**opts})
            old=image_op(comp);explicit=image_op({**comp,'fit':'stretch'})
            self.assertEqual(old,explicit)
            self.assertEqual(image_op({**comp,'native_fragment':{'source_pptx':'unused'}}),old)

if __name__=='__main__':unittest.main()
