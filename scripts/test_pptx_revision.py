"""Isolated regression tests; --fixture-dir writes a runnable two-slide example."""
import argparse
import copy
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
import zipfile
from lxml import etree as ET
from openpyxl import load_workbook
from PIL import Image
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE
from pptx.util import Inches, Pt
from pptx_revision import SCHEMA, NS, RevisionError, revise_pptx, _xml, _bytes, _relationship

def fixture(directory):
    d = Path(directory)
    d.mkdir(parents=True, exist_ok=True)
    for name, color in [('red.png','red'), ('blue.png','blue')]:
        Image.new('RGB', (120,80), color).save(d/name)
    prs = Presentation()
    for page_id in ['review-page','untouched-page']:
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        slide._element.find('p:cSld', NS).set('name', page_id)
        text = slide.shapes.add_textbox(Inches(.5), Inches(.5), Inches(6), Inches(1))
        text.name = 'mixed-title'
        para = text.text_frame.paragraphs[0]
        for content, bold, size in [('Before ',False,18),('mixed',True,22),(' styles after',False,14)]:
            run = para.add_run()
            run.text = content
            run.font.bold = bold
            run.font.size = Pt(size)
        pic = slide.shapes.add_picture(str(d/'red.png'), Inches(.5), Inches(2), Inches(2), Inches(1))
        pic.name = 'picture'
        pic.crop_left = .1
        pic.crop_right = .15
        duplicate = slide.shapes.add_picture(str(d/'red.png'), Inches(3), Inches(2), Inches(2), Inches(1))
        duplicate.name = 'picture-untouched'
    data = CategoryChartData()
    data.categories = ['A','B','C']
    data.add_series('Revenue',[10,20,30])
    data.add_series('Target',[15,25,35])
    chart = prs.slides[0].shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(.5), Inches(3.4), Inches(6), Inches(3), data)
    chart.name = 'native-chart'
    prs.save(d/'input.pptx')
    changes = {'schema':SCHEMA, 'operations':[
        {'op':'replace_text','target':{'page_id':'review-page','shape_name':'mixed-title'},'find':'mixed styles','replacement':'NEW detailed styles','expected_count':1},
        {'op':'replace_image','target':{'page_id':'review-page','shape_name':'picture'},'path':'blue.png'},
        {'op':'set_chart_point','target':{'page_id':'review-page','shape_name':'native-chart'},'series_index':0,'category_index':1,'value':42}
    ]}
    (d/'changes.json').write_text(json.dumps(changes, ensure_ascii=False, indent=2), encoding='utf8')
    return d/'input.pptx', d/'changes.json'

def package(path):
    with zipfile.ZipFile(path) as z:
        return {n:z.read(n) for n in z.namelist()}

class RevisionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.d = Path(self.temp.name)
        self.source, self.changes = fixture(self.d)
        self.out = self.d/'revised.pptx'
        self.before = package(self.source)

    def tearDown(self):
        self.temp.cleanup()

    def run_changes(self, changes=None):
        return revise_pptx(self.source, changes or self.changes, self.out)

    def test_log_scale_refuses_nonpositive_values_before_writing(self):
        part = 'ppt/charts/chart1.xml'
        tree = _xml(self.before[part])
        scale = tree.find('.//c:valAx/c:scaling', NS)
        ET.SubElement(scale,'{'+NS['c']+'}logBase',val='10')
        with zipfile.ZipFile(self.source,'w') as out:
            for key,blob in self.before.items():
                out.writestr(key,_bytes(tree) if key==part else blob)
        plan=json.loads(self.changes.read_text(encoding='utf8'))
        plan['operations']=plan['operations'][-1:]
        for value in [0,-10]:
            plan['operations'][0]['value']=value
            self.changes.write_text(json.dumps(plan),encoding='utf8')
            with self.assertRaisesRegex(RevisionError,'Logarithmic'):
                self.run_changes()
            self.assertFalse(self.out.exists())

    def test_stack_edit_checks_signed_total_not_just_one_value(self):
        part = 'ppt/charts/chart1.xml'
        tree = _xml(self.before[part])
        tree.find('.//c:barChart/c:grouping', NS).set('val','stacked')
        scale = tree.find('.//c:valAx/c:scaling', NS)
        ET.SubElement(scale,'{'+NS['c']+'}max',val='100')
        ET.SubElement(scale,'{'+NS['c']+'}min',val='-100')
        with zipfile.ZipFile(self.source,'w') as out:
            for key,blob in self.before.items():
                out.writestr(key,_bytes(tree) if key==part else blob)
        plan=json.loads(self.changes.read_text(encoding='utf8'))
        plan['operations']=plan['operations'][-1:]
        # Target at B is 25. 90+25 is clipped, 75+25 stays on the upper bound.
        for value in [90,75]:
            plan['operations'][0]['value']=value
            self.changes.write_text(json.dumps(plan),encoding='utf8')
            if value==90:
                with self.assertRaisesRegex(RevisionError,'Stack total'):
                    self.run_changes()
            else:
                self.run_changes()
                self.assertTrue(self.out.exists())

    def test_bound_axis_rejects_only_its_own_overflow(self):
        part = 'ppt/charts/chart1.xml'
        tree = _xml(self.before[part])
        axis = tree.find('.//c:valAx', NS)
        other = copy.deepcopy(axis)
        other.find('c:axId', NS).set('val','987654')
        axis.getparent().append(other)
        for a,upper in [(axis,'1000'),(other,'1')]:
            ET.SubElement(a.find('c:scaling', NS), '{'+NS['c']+'}max', val=upper)
        with zipfile.ZipFile(self.source,'w') as out:
            for key,blob in self.before.items():
                out.writestr(key,_bytes(tree) if key==part else blob)
        plan=json.loads(self.changes.read_text(encoding='utf8'))
        plan['operations']=plan['operations'][-1:]
        for value in [1001,200]:
            plan['operations'][0]['value']=value
            self.changes.write_text(json.dumps(plan),encoding='utf8')
            if value>1000:
                with self.assertRaisesRegex(RevisionError,'exceeds fixed'):
                    self.run_changes()
            else:
                self.run_changes()
                self.assertTrue(self.out.exists())

    def test_mixed_runs_shared_image_workbook_cache_and_other_parts(self):
        receipt = self.run_changes()
        after = package(self.out)
        self.assertEqual(self.before, package(self.source))
        self.assertEqual(self.before['ppt/slides/slide2.xml'], after['ppt/slides/slide2.xml'])
        for part, blob in self.before.items():
            if part not in receipt['changed_parts']:
                self.assertEqual(blob, after[part], part)
        p1, p2 = Presentation(self.out).slides
        shapes = {s.name:s for s in p1.shapes}
        self.assertEqual(shapes['mixed-title'].text, 'Before NEW detailed styles after')
        before_shapes = {s.name:s for s in Presentation(self.source).slides[0].shapes}
        old_runs = before_shapes['mixed-title'].text_frame.paragraphs[0].runs
        runs = shapes['mixed-title'].text_frame.paragraphs[0].runs
        self.assertEqual([r._r.rPr.xml for r in old_runs], [r._r.rPr.xml for r in runs])
        self.assertEqual(runs[0].text, 'Before ')
        self.assertEqual(runs[1].text, 'NEW d')
        self.assertEqual(runs[2].text, 'etailed styles after')
        self.assertEqual(shapes['picture'].image.blob, (self.d/'blue.png').read_bytes())
        self.assertEqual(shapes['picture-untouched'].image.blob, (self.d/'red.png').read_bytes())
        self.assertEqual(next(s for s in p2.shapes if s.name=='picture').image.blob, (self.d/'red.png').read_bytes())
        for attr in ['left','top','width','height','crop_left','crop_right','name']:
            self.assertEqual(getattr(shapes['picture'],attr), getattr(before_shapes['picture'],attr))
        chart_record = receipt['changed_objects'][2]
        chart = _xml(after[chart_record['chart_part']])
        self.assertEqual(chart.xpath('.//c:ser[1]/c:val/c:numRef/c:numCache/c:pt[@idx="1"]/c:v/text()', namespaces=NS), ['42'])
        wb = load_workbook(io.BytesIO(after[chart_record['workbook_part']]), data_only=False)
        self.assertEqual(wb.active['B3'].value,42)
        self.assertEqual(list(shapes['native-chart'].chart.series[0].values), [10.0,42.0,30.0])
        # Embedded workbook is also patched narrowly: its other ZIP payloads stay exact.
        with zipfile.ZipFile(io.BytesIO(self.before[chart_record['workbook_part']])) as old, zipfile.ZipFile(io.BytesIO(after[chart_record['workbook_part']])) as new:
            changed = [n for n in old.namelist() if old.read(n) != new.read(n)]
            self.assertEqual(changed,['xl/worksheets/sheet1.xml'])
        self.assertEqual(receipt['visual_fidelity'],'not_verified')
        self.assertTrue(receipt['requires_explicit_binding_refresh'])
        self.assertTrue(all(x['unchanged'] for x in receipt['unchanged_slide_parts']))

    def test_bad_later_match_is_transactional(self):
        changes = json.loads(self.changes.read_text(encoding='utf8'))
        changes['operations'][1]['path'] = str(self.d/'blue.png')
        changes['operations'].append({'op':'replace_text','target':{'page_id':'review-page','shape_name':'mixed-title'},'find':'absent','replacement':'anything'})
        self.out.write_bytes(b'prior output remains')
        source_blob = self.source.read_bytes()
        with self.assertRaisesRegex(RevisionError,'match count'):
            self.run_changes(changes)
        self.assertEqual(self.out.read_bytes(),b'prior output remains')
        self.assertEqual(self.source.read_bytes(),source_blob)
        self.assertEqual(list(self.d.glob('tmp*.pptx')),[])

    def test_picture_edit_is_bound_to_both_reviewed_assets(self):
        replacement = (self.d/'blue.png').read_bytes()
        original = (self.d/'red.png').read_bytes()
        edit = json.loads(self.changes.read_text(encoding='utf8'))['operations'][1]
        edit['path'] = str(self.d/'blue.png')
        edit['expected_image_sha256'] = hashlib.sha256(original).hexdigest()
        edit['replacement_sha256'] = hashlib.sha256(replacement).hexdigest()
        changes = {'schema':SCHEMA, 'operations':[edit]}
        for field in ('expected_image_sha256','replacement_sha256'):
            with self.subTest(field=field):
                wrong = copy.deepcopy(changes)
                wrong['operations'][0][field] = '0' * 64
                with self.assertRaisesRegex(RevisionError,field):
                    self.run_changes(wrong)
                self.assertFalse(self.out.exists())
        self.run_changes(changes)
        slides = Presentation(self.out).slides
        photo = next(s for s in slides[0].shapes if s.name=='picture')
        self.assertEqual(photo.image.blob,replacement)
        edit_path = self.d/'blue.png'
        edit_path.write_bytes(original)
        prior = self.out.read_bytes()
        with self.assertRaisesRegex(RevisionError,'replacement_sha256'):
            self.run_changes(changes)
        self.assertEqual(self.out.read_bytes(),prior)

    def test_cross_paragraph_and_count_rejected(self):
        prs = Presentation(self.source)
        shape = prs.slides[0].shapes[0]
        shape.text = 'left\nright'
        prs.save(self.source)
        for find, count in [('leftright',1), ('left',2), ('left\nright',1)]:
            changes = {'schema':SCHEMA,'operations':[{'op':'replace_text','target':{'page_id':'review-page','shape_name':'mixed-title'},'find':find,'replacement':'x','expected_count':count}]}
            with self.assertRaises(RevisionError):
                self.run_changes(changes)
            self.assertFalse(self.out.exists())

    def test_multiple_replacements_preserve_unmatched_text(self):
        prs = Presentation(self.source)
        shape = prs.slides[0].shapes[0]
        shape.text = 'old / old / tail'
        prs.save(self.source)
        changes = {'schema':SCHEMA,'operations':[{'op':'replace_text','target':{'page_id':'review-page','shape_name':'mixed-title'},'find':'old','replacement':'much longer','expected_count':2}]}
        self.run_changes(changes)
        self.assertEqual(Presentation(self.out).slides[0].shapes[0].text, 'much longer / much longer / tail')

    def test_formula_input_rejected(self):
        change = json.loads(self.changes.read_text(encoding='utf8'))['operations'][2]
        parts = self.before.copy()
        chart = _xml(parts['ppt/charts/chart1.xml'])
        brid = chart.find('c:externalData',NS).get('{'+NS['r']+'}id')
        _,_,book = _relationship(parts,'ppt/charts/chart1.xml',brid)
        wb = load_workbook(io.BytesIO(parts[book]))
        wb.active['B3'] = '=1+2'
        stream = io.BytesIO()
        wb.save(stream)
        parts[book] = stream.getvalue()
        with zipfile.ZipFile(self.source,'w') as z:
            for n,b in parts.items():z.writestr(n,b)
        with self.assertRaises((RevisionError, ValueError)):
            self.run_changes({'schema':SCHEMA,'operations':[change]})
        self.assertFalse(self.out.exists())

    def test_stable_names_required_and_source_not_overwritten(self):
        changes = {'schema':SCHEMA,'operations':[{'op':'replace_text','target':{'page_id':'missing','shape_name':'mixed-title'},'find':'mixed','replacement':'x'}]}
        with self.assertRaises(RevisionError):self.run_changes(changes)
        with self.assertRaises(RevisionError):revise_pptx(self.source,self.changes,self.source)

    def test_shared_chart_relationship_rejected(self):
        parts = self.before.copy()
        slide = _xml(parts['ppt/slides/slide1.xml'])
        chart = slide.xpath('.//p:graphicFrame',namespaces=NS)[0]
        clone = copy.deepcopy(chart)
        nv = clone.find('p:nvGraphicFramePr/p:cNvPr',NS)
        nv.set('id','100')
        nv.set('name','other-chart')
        chart.getparent().append(clone)
        parts['ppt/slides/slide1.xml'] = _bytes(slide)
        with zipfile.ZipFile(self.source,'w') as z:
            for n,b in parts.items():z.writestr(n,b)
        change = json.loads(self.changes.read_text(encoding='utf8'))['operations'][2]
        with self.assertRaisesRegex(RevisionError,'share chart relationship'):
            self.run_changes({'schema':SCHEMA,'operations':[change]})
        self.assertFalse(self.out.exists())

    def test_template_locator_uses_presentation_order_and_preserves_same_named_sibling(self):
        parts = self.before.copy()
        presentation = _xml(parts['ppt/presentation.xml'])
        order = presentation.find('p:sldIdLst', NS)
        order.insert(0, order[-1])
        parts['ppt/presentation.xml'] = _bytes(presentation)
        second = _xml(parts['ppt/slides/slide2.xml'])
        del second.find('p:cSld', NS).attrib['name']
        identities = second.xpath('./p:cSld/p:spTree/*/*/p:cNvPr', namespaces=NS)
        text_id = identities[0].get('id')
        identities[1].set('name', identities[0].get('name'))
        parts['ppt/slides/slide2.xml'] = _bytes(second)
        with zipfile.ZipFile(self.source, 'w') as archive:
            for name, content in parts.items():
                archive.writestr(name, content)
        digest = hashlib.sha256(self.source.read_bytes()).hexdigest()
        edit = {'op':'replace_text', 'target':{'slide_number':1,'shape_id':text_id},
                'find':'mixed', 'replacement':'revised'}
        instruction = {'schema':SCHEMA, 'source_sha256':digest, 'operations':[edit]}
        self.out.write_bytes(b'prior output')
        for fingerprint in [None, '0'*64]:
            invalid = instruction.copy()
            if fingerprint is None:
                del invalid['source_sha256']
            else:
                invalid['source_sha256'] = fingerprint
            with self.assertRaisesRegex(RevisionError, 'source_sha256'):
                self.run_changes(invalid)
            self.assertEqual(self.out.read_bytes(), b'prior output')
        receipt = self.run_changes(instruction)
        self.assertEqual(receipt['changed_parts'], ['ppt/slides/slide2.xml'])
        self.assertEqual(receipt['changed_objects'][0]['shape_id'], text_id)
        self.assertIn(identities[1].get('id'), [o['shape_id'] for o in receipt['unchanged_objects_on_target_slides']])
        self.assertEqual(Presentation(self.out).slides[0].shapes[0].text, 'Before revised styles after')
        self.assertEqual(hashlib.sha256(self.source.read_bytes()).hexdigest(), digest)

    def test_ambiguous_numeric_id_rejected_before_writing(self):
        parts = self.before.copy()
        first = _xml(parts['ppt/slides/slide1.xml'])
        identities = first.xpath('./p:cSld/p:spTree/*/*/p:cNvPr', namespaces=NS)
        identities[1].set('id', identities[0].get('id'))
        parts['ppt/slides/slide1.xml'] = _bytes(first)
        with zipfile.ZipFile(self.source, 'w') as archive:
            for name, content in parts.items():
                archive.writestr(name, content)
        source = self.source.read_bytes()
        edit = {'op':'replace_text', 'target':{'slide_number':1,'shape_id':identities[0].get('id')},
                'find':'mixed', 'replacement':'revised'}
        with self.assertRaisesRegex(RevisionError, 'exactly once'):
            self.run_changes({'schema':SCHEMA, 'source_sha256':hashlib.sha256(source).hexdigest(), 'operations':[edit]})
        self.assertFalse(self.out.exists())
        self.assertEqual(source, self.source.read_bytes())

    def test_hard_break_is_not_crossed(self):
        prs = Presentation(self.source)
        shape = prs.slides[0].shapes[0]
        shape.text = 'left\vright'
        prs.save(self.source)
        changes = {'schema':SCHEMA,'operations':[{'op':'replace_text','target':{'page_id':'review-page','shape_name':'mixed-title'},'find':'leftright','replacement':'x'}]}
        with self.assertRaisesRegex(RevisionError,'match count'):
            self.run_changes(changes)
        self.assertFalse(self.out.exists())

    def test_nested_group_prefixed_names_resolve_recursively(self):
        prs = Presentation(self.source)
        slide = prs.slides[0]
        title = slide.shapes[0]
        title.name = 'fragment-01::mixed-title'
        group = slide.shapes.add_group_shape([title])
        group.name = 'fragment-01::group'
        outer = slide.shapes.add_group_shape([group])
        outer.name = 'imported-scene'
        prs.save(self.source)
        changes = {'schema':SCHEMA,'operations':[{'op':'replace_text','target':{'page_id':'review-page','shape_name':'fragment-01::mixed-title'},'find':'mixed','replacement':'changed'}]}
        receipt = self.run_changes(changes)
        after_slide = Presentation(self.out).slides[0]
        after_outer = next(s for s in after_slide.shapes if s.name=='imported-scene')
        self.assertEqual(after_outer.shapes[0].shapes[0].text, 'Before changed styles after')
        self.assertEqual(ET.tostring(outer._element.find('p:grpSpPr',NS)), ET.tostring(after_outer._element.find('p:grpSpPr',NS)))
        self.assertTrue(all(x['unchanged'] for x in receipt['unchanged_objects_on_target_slides']))

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--fixture-dir')
    args, remaining = parser.parse_known_args()
    if args.fixture_dir:
        source, changes = fixture(args.fixture_dir)
        out = Path(args.fixture_dir)/'revised.pptx'
        receipt = revise_pptx(source,changes,out)
        (Path(args.fixture_dir)/'receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf8')
        print(json.dumps({'source':str(source),'changes':str(changes),'output':str(out),'receipt':str(Path(args.fixture_dir)/'receipt.json')},ensure_ascii=False))
    else:
        unittest.main(argv=[__file__]+remaining)
