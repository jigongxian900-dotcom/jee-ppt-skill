import unittest,tempfile,json,copy
from pathlib import Path
from pptx import Presentation
from pptx.oxml.ns import qn
from build import build
class GeneralPipelineTests(unittest.TestCase):
 def source(self):
  return {'schema':'slide-master/v1','title':'transfer','size':[1000,600],'sources':{'e':{'state':'synthetic','description':'制造检验示例','value':24}},'design':{'typography':{'claim':{'font':'Microsoft YaHei','size':40,'color':'#193C42','bold':True,'line_height':1.2}}},'pages':[{'id':'quality','title':'24件待检','source_ids':['e'],'components':[{'id':'title','type':'text_group','box':[50,50,850,180],'items':[{'id':'claim','role':'claim','text':'24件待检\n分两批处理'}]},{'id':'grouping','type':'contour','box':[50,260,800,120],'spec':{'kind':'bracket','role':'group','purpose':'归组批次','color':'#193C42','width':3}}],'content_contract':{'claims':[{'object_id':'claim','evidence_refs':[{'source_id':'e','path':'/value'}]}]}}]}
 def test_full_pipeline_roles_layers_and_real_native_fonts(self):
  d=self.source();before=copy.deepcopy(d)
  with tempfile.TemporaryDirectory() as td:
   p=Path(td);(p/'input.json').write_text(json.dumps(d,ensure_ascii=False),encoding='utf8');build(p/'input.json',p/'out',True)
   self.assertEqual(d,before);r=json.loads((p/'out/copy-review.json').read_text());self.assertEqual(r['status'],'pass')
   sh=Presentation(p/'out/slide-master-samples.pptx').slides[0].shapes[0];run=sh.text_frame.paragraphs[0].runs[0];self.assertEqual(run._r.get_or_add_rPr().find(qn('a:ea')).get('typeface'),'Microsoft YaHei');self.assertAlmostEqual(sh.text_frame.paragraphs[0].line_spacing,1.2)
   text=(p/'out/page-01.svg').read_text();self.assertIn('y="138.0"',text)
 def test_fact_drift_is_blocked_before_export(self):
  d=self.source();d['pages'][0]['components'][0]['items'][0]['text']='25件待检'
  with tempfile.TemporaryDirectory() as td:
   p=Path(td);(p/'input.json').write_text(json.dumps(d,ensure_ascii=False),encoding='utf8')
   with self.assertRaisesRegex(ValueError,'Content contract'):build(p/'input.json',p/'out',True)
   self.assertFalse((p/'out/slide-master-samples.pptx').exists())
 def test_rebuild_legacy_primitives_and_keep_source_metadata(self):
    deck = {
        'schema': 'slide-master/v1',
        'title': 'Legacy report',
        'size': [960, 540],
        'sources': {'locked': {'state': 'actual', 'cutoff': '2026-10-26'}},
        'pages': [{
            'id': 'report',
            'title': 'Legacy report',
            'source_ids': ['locked'],
            'components': [{
                'id': 'composition',
                'type': 'primitives',
                'ops': [
                    {'kind': 'text', 'text': 'Legacy report', 'x': 32, 'y': 32, 'w': 240, 'h': 50, 'color': '#252525'},
                    {'id': 'reference-bar', 'kind': 'rect', 'x': 32, 'y': 120, 'w': 240, 'h': 32, 'color': '#742035'},
                ],
            }],
        }],
    }
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        source = root / 'original.json'
        original = json.dumps(deck).encode()
        source.write_bytes(original)
        output = root / 'out'
        build(source, output, True)
        self.assertEqual(source.read_bytes(), original)
        manifest = json.loads((output / 'scene-v1.json').read_text(encoding='utf8'))
        self.assertEqual(manifest['sources']['locked']['state'], 'unverified')
        self.assertEqual(manifest['sources']['locked']['cutoff'], '2026-10-26')
        self.assertEqual(len(manifest['pages'][0]['objects']), 2)
        presentation = Presentation(output / 'slide-master-samples.pptx')
        self.assertEqual([shape.name for shape in presentation.slides[0].shapes], ['0', 'reference-bar'])
        self.assertEqual(presentation.slides[0].shapes[0].text, 'Legacy report')
if __name__=='__main__':unittest.main()
