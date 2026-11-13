"""Regression tests for isolated native fragment import; no Office claims."""
from pathlib import Path
from hashlib import sha256
from io import BytesIO
import argparse
import json
import tempfile
import unittest
import zipfile
from lxml import etree
from PIL import Image
from openpyxl import load_workbook
from pptx import Presentation
from pptx.util import Inches
from pptx.util import Pt
from pptx.dml.color import RGBColor
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from native_fragment import import_fragment, FragmentImportError, EMU


def fixture(path):
    prs = Presentation(); slide = prs.slides.add_slide(prs.slide_layouts[6])
    data = CategoryChartData(); data.categories = ['A','B','C']; data.add_series('Orders',[3,7,11])
    chart = slide.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(1),Inches(1),Inches(3),Inches(2),data)
    chart.name = 'source-chart'
    group = slide.shapes.add_group_shape(); group.name='source-group'
    node = group.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(4),Inches(1),Inches(1),Inches(1)); node.name='vector'
    builder = group.shapes.build_freeform(400,200,scale=EMU)
    builder.add_line_segments([(420,180),(450,200),(420,240)],close=True)
    free = builder.convert_to_shape(); free.name='free'
    # Include a genuine cubic Bezier so transform never approximates control points.
    path_node = free._element.find('.//' + qn('a:path'))
    bez = OxmlElement('a:cubicBezTo')
    for x,y in ((2,3),(4,5),(6,7)):
        pt=OxmlElement('a:pt');pt.set('x',str(x));pt.set('y',str(y));bez.append(pt)
    path_node.append(bez)
    pic = BytesIO(); Image.new('RGB',(20,20),(10,50,100)).save(pic,format='PNG'); pic.seek(0)
    image=slide.shapes.add_picture(pic,Inches(1),Inches(4),Inches(1),Inches(1));image.name='source-picture'
    prs.save(path)


def all_shapes(shapes):
    for shape in shapes:
        yield shape
        if shape.shape_type == 6:
            yield from all_shapes(shape.shapes)


class FragmentTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.path = Path(self.tmp.name)
        self.src=self.path/'source.pptx'; fixture(self.src)
        self.hash=sha256(self.src.read_bytes()).hexdigest()
        self.prs=Presentation();self.slide=self.prs.slides.add_slide(self.prs.slide_layouts[6])

    def tearDown(self): self.tmp.cleanup()

    def spec(self, **kwargs):
        return {'source_pptx':str(self.src),'source_page':1,
                'shape_names':['source-chart','source-group','source-picture'],
                'box':[100,80,800,500],'name_prefix':'one--',**kwargs}

    def test_roundtrip_dependency_isolation_geometry_workbook(self):
        one=import_fragment(self.slide,self.spec())
        two=import_fragment(self.slide,self.spec(name_prefix='two--',box=[10,10,400,250]))
        self.assertEqual(sha256(self.src.read_bytes()).hexdigest(),self.hash)
        self.assertEqual(one['status'],'imported')
        self.assertFalse({d['target'] for d in one['dependencies']} & {d['target'] for d in two['dependencies']})
        out=self.path/'result.pptx';self.prs.save(out); reopened=Presentation(out)
        shapes=list(all_shapes(reopened.slides[0].shapes));charts=[s.chart for s in shapes if s.has_chart]
        self.assertEqual(len(charts),2)
        self.assertTrue(any(r.reltype.endswith('/themeOverride') for r in charts[0].part.rels.values()))
        self.assertEqual(list(charts[0].series[0].values),[3,7,11])
        wb=load_workbook(BytesIO(charts[0].part.chart_workbook.xlsx_part.blob),data_only=True)
        self.assertEqual([wb.active.cell(i,2).value for i in (2,3,4)],[3,7,11])
        pts=lambda el:[(n.get('x'),n.get('y')) for n in el.iter(qn('a:pt'))]
        sourcefree=next(s for s in all_shapes(Presentation(self.src).slides[0].shapes) if s.name=='free')
        targetfree=next(s for s in shapes if s.name=='one--free')
        self.assertEqual(pts(sourcefree._element),pts(targetfree._element))
        self.assertEqual(len(list(targetfree._element.iter(qn('a:cubicBezTo')))),1)
        ids=[n.get('id') for n in reopened.slides[0]._element.iter(qn('p:cNvPr'))]
        self.assertEqual(len(ids),len(set(ids)))
        pictures=[s for s in shapes if s.shape_type==13]
        self.assertEqual(pictures[0].image.blob,pictures[1].image.blob)
        # Change only the first image part and first chart workbook after reopening.
        rp=pictures[0]._element.find('.//' + qn('a:blip')).get(qn('r:embed'))
        first=reopened.slides[0].part.related_part(rp)
        first._blob=b'independently changed image bytes'
        self.assertNotEqual(first.blob,pictures[1].image.blob)
        original_second=charts[1].part.chart_workbook.xlsx_part.blob
        charts[0].part.chart_workbook.xlsx_part._blob=b'isolated workbook mutation'
        self.assertEqual(charts[1].part.chart_workbook.xlsx_part.blob,original_second)
        with zipfile.ZipFile(out) as z:
            for name in z.namelist():
                if name.endswith('.rels'):
                    self.assertFalse(any(r.get('TargetMode')=='External' for r in etree.fromstring(z.read(name))))
        outer=reopened.slides[0].shapes[0]
        sx,sy,sw,sh=one['mapping_bounds_px'];dx,dy,dw,dh=one['destination_bounds_px']
        self.assertAlmostEqual(dw/sw,dh/sh,places=6)
        self.assertEqual(outer.width,round(dw*EMU))

    def test_nested_paths_rejected_atomically(self):
        spec=self.spec();spec.pop('shape_names');spec['shape_paths']=['1/0']
        with self.assertRaisesRegex(FragmentImportError,'nested paths'):
            import_fragment(self.slide,spec)
        self.assertEqual(len(self.slide.shapes),0)

    def test_external_relationship_rejected_atomically(self):
        src=Presentation(self.src)
        src.slides[0].shapes[0].chart.part.relate_to('https://example.invalid/book.xlsx',
            'http://schemas.openxmlformats.org/officeDocument/2006/relationships/package',is_external=True)
        src.save(self.src)
        with self.assertRaisesRegex(FragmentImportError,'External relationship'):
            import_fragment(self.slide,self.spec())
        self.assertEqual(len(self.slide.shapes),0)

    def test_source_box_and_paths(self):
        spec=self.spec();spec.pop('shape_names');spec['source_box']=[0,0,960,720]
        receipt=import_fragment(self.slide,spec)
        self.assertEqual(len(receipt['objects']),3)
        self.assertEqual(receipt['mapping_bounds_px'],[0,0,960,720])
        spec.pop('source_box');spec['shape_paths']=['1'];spec['name_prefix']='only--'
        receipt=import_fragment(self.slide,spec)
        self.assertEqual([x['source_name'] for x in receipt['objects']],['source-group'])

    def test_unknown_relationship_rejected_atomically(self):
        src=Presentation(self.src);chart=src.slides[0].shapes[0].chart.part
        chart.relate_to(chart.chart_workbook.xlsx_part,'https://example.invalid/unsupported')
        src.save(self.src)
        with self.assertRaisesRegex(FragmentImportError,'Unsupported relationship'):
            import_fragment(self.slide,self.spec())
        self.assertEqual(len(self.slide.shapes),0)

    def test_text_override_preserves_curves_colors_and_source(self):
        source=Presentation(self.src);label=source.slides[0].shapes.add_textbox(Inches(2),Inches(3),Inches(2),Inches(.4));label.name='label'
        p=label.text_frame.paragraphs[0]
        for text,color in (('中文',RGBColor(255,0,0)),('ABC',RGBColor(0,128,0))):
            run=p.add_run();run.text=text;run.font.size=Pt(8.5);run.font.bold=True;run.font.color.rgb=color
        source.save(self.src);original_hash=sha256(self.src.read_bytes()).hexdigest()
        values={'font_size_pt':12,'font':'Microsoft YaHei','x':96,'y':288,'w':400,'h':60,'align':'center','vertical_anchor':'center'}
        receipt=import_fragment(self.slide,self.spec(shape_names=['source-chart','source-group','source-picture','label'],mapping_box=[0,0,960,720],text_overrides={'label':values}))
        out=self.path/'overridden.pptx';self.prs.save(out);target=Presentation(out)
        originals=list(all_shapes(Presentation(self.src).slides[0].shapes));copied=list(all_shapes(target.slides[0].shapes))
        oldcurves=[etree.tostring(s._element.find('.//'+qn('a:custGeom')),method='c14n') for s in originals if s._element.tag!=qn('p:grpSp') and s._element.find('.//'+qn('a:custGeom')) is not None]
        newcurves=[etree.tostring(s._element.find('.//'+qn('a:custGeom')),method='c14n') for s in copied if s._element.tag!=qn('p:grpSp') and s._element.find('.//'+qn('a:custGeom')) is not None]
        self.assertEqual(oldcurves,newcurves)
        baseline=Presentation();base_slide=baseline.slides.add_slide(baseline.slide_layouts[6])
        import_fragment(base_slide,self.spec(shape_names=['source-chart','source-group','source-picture','label'],mapping_box=[0,0,960,720]))
        for before,after in zip(base_slide.shapes[0].shapes,target.slides[0].shapes[0].shapes):
            if before.name!='one--label':
                self.assertEqual(etree.tostring(before._element,method='c14n'),etree.tostring(after._element,method='c14n'))
        text=next(s for s in copied if s.name=='one--label');runs=list(text.text_frame.paragraphs[0].runs)
        self.assertEqual([r.font.color.rgb for r in runs],[RGBColor(255,0,0),RGBColor(0,128,0)])
        self.assertTrue(all(r.font.size.pt==12 and r.font.bold for r in runs))
        for props in text._element.findall('.//'+qn('a:rPr'))+text._element.findall('.//'+qn('a:defRPr'))+text._element.findall('.//'+qn('a:endParaRPr')):
            self.assertEqual(props.get('sz'),'1200')
            self.assertEqual(props.find(qn('a:latin')).get('typeface'),'Microsoft YaHei')
            self.assertEqual(props.find(qn('a:ea')).get('typeface'),'Microsoft YaHei')
        self.assertEqual((text.left,text.top,text.width,text.height),tuple(v*EMU for v in (96,288,400,60)))
        self.assertEqual(receipt['mapping_bounds_px'],[0,0,960,720])
        self.assertEqual(receipt['text_overrides_applied'][0]['source_name'],'label')
        self.assertEqual(sha256(self.src.read_bytes()).hexdigest(),original_hash)
        bad_slide=self.prs.slides.add_slide(self.prs.slide_layouts[6])
        with self.assertRaisesRegex(FragmentImportError,'exceeds mapping window'):
            import_fragment(bad_slide,self.spec(shape_names=['label'],text_overrides={'label':{'w':900}}))
        self.assertEqual(len(bad_slide.shapes),0)
        other=self.prs.slides.add_slide(self.prs.slide_layouts[6])
        import_fragment(other,self.spec(shape_names=['label'],text_overrides={'label':{'color':'#112233'}}))
        colors=other.shapes[0]._element.findall('.//'+qn('a:rPr')+'/'+qn('a:solidFill')+'/'+qn('a:srgbClr'))
        self.assertTrue(colors);self.assertTrue(all(c.get('val')=='112233' for c in colors))

    def test_bad_text_override_rejected_before_any_write(self):
        variants=({'missing':{'font_size_pt':12}}, {'vector':{'font_size_pt':12},'missing':{'font_size_pt':12}}, {'source-picture':{'font_size_pt':12}},
                  {'vector':{'font_size_pt':float('nan')}}, {'vector':{'color':'red'}},
                  {'vector':{'x':1}}, {'vector':{'font_size_pt':0}})
        for values in variants:
            with self.subTest(values=values):
                before=etree.tostring(self.slide._element);rels=len(self.slide.part.rels)
                with self.assertRaises(FragmentImportError):import_fragment(self.slide,self.spec(text_overrides=values))
                self.assertEqual(etree.tostring(self.slide._element),before)
                self.assertEqual(len(self.slide.part.rels),rels)


if __name__=='__main__': unittest.main()
