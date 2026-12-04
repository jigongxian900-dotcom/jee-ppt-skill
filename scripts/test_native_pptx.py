import json, tempfile, unittest, zipfile
from pathlib import Path
from native_pptx import build
from build import make_scene_manifest
from pptx import Presentation
from pptx.enum.chart import XL_TICK_MARK

class NativePptxTests(unittest.TestCase):
    def deck(self):
        return {'schema':'slide-master/v1','title':'internal engine test','size':[1280,720],'sources':{'s':{'state':'synthetic','description':'test'}},'pages':[{'id':'p1','title':'Native objects','source_ids':['s'],'background':'#FFFFFF','components':[{'id':'body','type':'primitives','ops':[{'id':'title','kind':'text','x':60,'y':40,'w':800,'h':60,'text':'Editable title','size':32,'color':'#292929','bold':True},{'id':'bar','kind':'rect','x':60,'y':130,'w':300,'h':24,'color':'#C8102E'}]},{'id':'kpi','type':'kpi','at':[60,220],'spec':{'id':'revenue','title':'Revenue','value':120,'unit':'RMB','direction':'higher','target':100}},{'id':'trend','type':'chart','at':[500,180],'spec':{'kind':'line','title':'Trend','data':{'categories':['Jan','Feb','Mar'],'series':[{'name':'Revenue','values':[10,12,15]}]}}}]}]}
    def test_build_native_text_shape_kpi_chart(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'test.pptx';r=build(self.deck(),p);self.assertEqual(r['slides'],1);prs=Presentation(p);self.assertEqual(len(prs.slides),1)
            kinds=[s.shape_type for s in prs.slides[0].shapes];self.assertTrue(any(getattr(s,'has_text_frame',False) for s in prs.slides[0].shapes));self.assertTrue(any(getattr(s,'has_chart',False) for s in prs.slides[0].shapes))
            with zipfile.ZipFile(p) as z:self.assertTrue(any(n.startswith('ppt/embeddings/') for n in z.namelist()))
    def test_scene_manifest_never_overclaims_native_chart_data_edit(self):
        d=self.deck();scenes=[]
        from engine import compile_page
        scenes=[compile_page(p,d['size']) for p in d['pages']]
        manifest=make_scene_manifest(d,scenes)
        chart=next(o for o in manifest['pages'][0]['objects'] if o['kind']=='native_chart')
        self.assertFalse(chart['editability']['data'])
        self.assertTrue(chart['editability']['source_regenerable'])
    def test_compact_table_keeps_native_cells_and_preview_values(self):
        from engine import compile_page
        deck = self.deck()
        spec = {
            'kind': 'table_chart', 'presentation': 'compact', 'width': 360, 'height': 84,
            'font_size': 16, 'column_weights': [1, 2], 'signed_column': 'delta',
            'data': {'row_label': '办事处', 'columns': [{'id': 'delta', 'label': '差额'}],
                     'rows': [{'name': '大区', 'total': True, 'values': {'delta': '−41'}}]},
        }
        deck['pages'][0]['components'][-1] = {'id': 'detail', 'type': 'chart', 'at': [400, 190], 'spec': spec}
        scene = compile_page(deck['pages'][0], deck['size'])
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / 'detail.pptx'
            build(deck, p)
            slide = Presentation(p).slides[0]
            table = next(shape.table for shape in slide.shapes if shape.has_table)
            self.assertEqual(table.cell(1, 1).text, '−41')
            self.assertEqual(str(table.cell(1, 1).text_frame.paragraphs[0].runs[0].font.color.rgb), '8F233D')
            self.assertEqual(str(table.cell(0, 0).fill.fore_color.rgb), 'EFE1E4')
            self.assertEqual(table.columns[0].width * 2, table.columns[1].width)
        manifest = make_scene_manifest(deck, [scene])
        detail = next(obj for obj in manifest['pages'][0]['objects'] if obj['kind'] == 'table')
        self.assertTrue(detail['editability']['text'])

        from engine import _chart_ops
        spec.update(header_fill='#D39E1A', text_color='#261E06')
        ops = {op['id']: op for op in _chart_ops(spec, [400, 190])}
        self.assertEqual(ops['fill-0-0']['color'], '#D39E1A')
        self.assertEqual(ops['cell-0-0']['color'], '#261E06')
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / 'custom.pptx'
            build(deck, p)
            slide = Presentation(p).slides[0]
            table = next(shape.table for shape in slide.shapes if shape.has_table)
            self.assertEqual(str(table.cell(0, 0).fill.fore_color.rgb), 'D39E1A')
            self.assertEqual(str(table.cell(0, 0).text_frame.paragraphs[0].runs[0].font.color.rgb), '261E06')
            self.assertEqual(str(table.cell(1, 1).text_frame.paragraphs[0].runs[0].font.color.rgb), '8F233D')
    def test_compact_table_microbars_share_zero_and_clear_the_editable_values(self):
        from engine import compact_table_marks, compact_table_model
        model = compact_table_model({
            'width': 340, 'height': 120, 'font_size': 16, 'column_weights': [1, 2],
            'signed_column': 'gap', 'microbars': True,
            'data': {'columns': [{'id': 'gap'}], 'rows': [
                {'name': 'A', 'values': {'gap': '−45'}, 'marker_color': '#8F233D'},
                {'name': 'B', 'values': {'gap': '+27'}},
                {'name': 'C', 'values': {'gap': 0}},
                {'name': 'D', 'values': {'gap': None}},
            ]},
        })
        marks = {op['id']: op for op in compact_table_marks(model, 20, 60, 'detail')}
        left, right = marks['detail-bar-1'], marks['detail-bar-2']
        self.assertAlmostEqual(left['x'] + left['w'], right['x'])
        self.assertAlmostEqual(right['w']/left['w'], 27/45)
        self.assertGreater(model['bar_pads'][1], model['bar_pads'][2])
        self.assertIn('detail-zero-3', marks)
        self.assertNotIn('detail-zero-4', marks)
        self.assertIn('detail-market-1', marks)
    def test_gridlines_default_off(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'no-grid.pptx';build(self.deck(),p);prs=Presentation(p)
            chart=next(sh.chart for sh in prs.slides[0].shapes if getattr(sh,'has_chart',False))
            self.assertFalse(chart.value_axis.has_major_gridlines)
            self.assertFalse(chart.value_axis.has_minor_gridlines)
            self.assertFalse(chart.category_axis.has_major_gridlines)
            self.assertEqual(chart.value_axis.major_tick_mark,XL_TICK_MARK.NONE)
            self.assertEqual(chart.category_axis.major_tick_mark,XL_TICK_MARK.NONE)
    def test_gridlines_require_explicit_request(self):
        d=self.deck();d['pages'][0]['components'][-1]['spec']['gridlines']='subtle'
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'subtle-grid.pptx';build(d,p);prs=Presentation(p)
            chart=next(sh.chart for sh in prs.slides[0].shapes if getattr(sh,'has_chart',False))
            self.assertTrue(chart.value_axis.has_major_gridlines)
    def test_unknown_gridline_style_fails_closed(self):
        d=self.deck();d['pages'][0]['components'][-1]['spec']['gridlines']='bold'
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(ValueError):build(d,Path(td)/'bad.pptx')
    def test_unknown_native_chart_fails_closed(self):
        d=self.deck();d['pages'][0]['components'][-1]['spec']['kind']='unsupported'
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(ValueError):build(d,Path(td)/'x.pptx')
    def test_per_object_font_family_and_italic_are_preserved(self):
        d=self.deck();op=d['pages'][0]['components'][0]['ops'][0];op['font']='Georgia';op['italic']=True
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'font.pptx';build(d,p);prs=Presentation(p)
            sh=next(x for x in prs.slides[0].shapes if x.name=='title')
            run=sh.text_frame.paragraphs[0].runs[0]
            self.assertEqual(run.font.name,'Georgia');self.assertTrue(run.font.italic)
    def test_dark_chart_axis_and_legend_colours_are_explicit(self):
        d=self.deck();d['pages'][0]['background']='#0C1424';chart=d['pages'][0]['components'][-1]['spec'];chart['label_color']='#DCE6F3';chart['legend_color']='#DCE6F3'
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'dark-chart.pptx';build(d,p);prs=Presentation(p)
            ch=next(sh.chart for sh in prs.slides[0].shapes if getattr(sh,'has_chart',False))
            self.assertEqual(str(ch.value_axis.tick_labels.font.color.rgb),'DCE6F3')
            self.assertEqual(str(ch.category_axis.tick_labels.font.color.rgb),'DCE6F3')
            if ch.has_legend:self.assertEqual(str(ch.legend.font.color.rgb),'DCE6F3')
if __name__=='__main__':unittest.main(verbosity=2)












