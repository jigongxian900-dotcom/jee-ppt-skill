"""Export-route tests; coverage is not a claim of chart semantic/visual quality."""
import copy,json,tempfile,unittest,zipfile
from pathlib import Path
from pptx import Presentation
from pptx.oxml.ns import qn
from engine import VECTOR_CHART_KINDS, component
from native_pptx import build,add_primitive
from build import make_scene_manifest
FIXTURES = json.loads(r'''{"bullet": {"kind": "bullet", "title": "KPI", "axis_max": 100, "data": {"rows": [{"name": "Revenue", "actual": 80, "target": 90, "ranges": [60, 85]}]}}, "bump": {"kind": "bump", "title": "Rank", "data": {"categories": ["M1", "M2", "M3"], "items": [{"name": "A", "ranks": [1, 2, 1]}, {"name": "B", "ranks": [2, 1, 2]}]}}, "calendar_heat": {"kind": "calendar_heat", "title": "C", "data": {"days": [{"week": 0, "day": 0, "value": 3}]}}, "candlestick": {"kind": "candlestick", "title": "K", "data": {"candles": [{"open": 10, "high": 15, "low": 8, "close": 13}]}}, "chord": {"kind": "chord", "title": "C", "data": {"nodes": ["A", "B"], "matrix": [[0, 5], [5, 0]]}}, "combo": {"kind": "combo", "title": "Combo", "data": {"categories": ["Jan", "Feb"], "axes": {"left": {"min": 0, "max": 100, "unit": "RMB"}, "right": {"min": 0, "max": 10, "unit": "%"}}, "series": [{"name": "Revenue", "kind": "bar", "axis": "left", "values": [50, 60]}, {"name": "Rate", "kind": "line", "axis": "right", "values": [5, 7]}]}}, "distribution": {"kind": "distribution", "title": "Distribution", "data": {"stats": [{"name": "A n=40", "whisker_low": 1, "q1": 2, "median": 3, "q3": 4, "whisker_high": 6, "outliers": [8]}]}}, "funnel": {"kind": "funnel", "title": "F", "data": {"stages": [{"name": "A", "value": 100}, {"name": "B", "value": 40}]}}, "gantt": {"kind": "gantt", "title": "Plan", "data": {"columns": ["W1", "W2", "W3"], "tasks": [{"name": "A", "start": 0, "span": 2, "label": "2w"}]}}, "gauge": {"kind": "gauge", "title": "G", "data": {"value": 50, "min": 0, "max": 100}}, "heatmap": {"kind": "heatmap", "title": "H", "data": {"columns": ["C1", "C2"], "rows": [{"name": "R1", "values": [1, 2]}]}}, "histogram": {"kind": "histogram", "title": "H", "data": {"bins": [{"label": "a", "count": 5}, {"label": "b", "count": 9}]}}, "jitter": {"kind": "jitter", "title": "J", "data": {"groups": [{"name": "G", "values": [1, 2]}]}}, "pareto": {"kind": "pareto", "title": "P", "data": {"items": [{"name": "A", "value": 50}, {"name": "B", "value": 30}, {"name": "C", "value": 20}]}}, "pictorial": {"kind": "pictorial", "title": "P", "data": {"items": [{"name": "A", "value": 20}], "unit_value": 5}}, "progress": {"kind": "progress", "title": "P", "data": {"rows": [{"name": "A", "value": 80}]}}, "radar": {"kind": "radar", "title": "R", "data": {"axes": ["A", "B", "C"], "series": [{"name": "S", "values": [3, 4, 5]}]}}, "sankey": {"kind": "sankey", "title": "S", "data": {"nodes": ["A", "B"], "links": [{"source": "A", "target": "B", "value": 10}]}}, "spectrum": {"kind": "spectrum", "title": "S", "data": {"items": [{"name": "X", "value": 50}]}}, "stacked": {"kind": "stacked", "title": "S", "data": {"categories": ["Q1"], "series": [{"name": "S1", "values": [10]}, {"name": "S2", "values": [20]}]}}, "sunburst": {"kind": "sunburst", "title": "S", "data": {"rings": [[{"name": "A", "value": 1}], [{"name": "a", "value": 1}]]}}, "treemap": {"kind": "treemap", "title": "T", "data": {"items": [{"name": "A", "value": 50}, {"name": "B", "value": 30}]}}, "violin": {"kind": "violin", "title": "V", "data": {"groups": [{"name": "G", "samples": [1, 2, 3]}]}}, "waffle": {"kind": "waffle", "title": "W", "data": {"items": [{"name": "A", "value": 60}, {"name": "B", "value": 40}]}}, "waterfall": {"kind": "waterfall", "title": "Bridge", "data": {"start": 100, "changes": [{"name": "Up", "value": 20}, {"name": "Down", "value": -5}], "end": 115}}, "dumbbell": {"kind": "dumbbell", "title": "Synthetic dumbbell", "data": {"categories": ["A", "B"], "series": [{"name": "S1", "values": [1, 2]}, {"name": "S2", "values": [2, 4]}]}}, "butterfly": {"kind": "butterfly", "title": "Synthetic butterfly", "data": {"categories": ["A", "B"], "left": {"name": "L", "values": [10, 20]}, "right": {"name": "R", "values": [15, 18]}}}, "bubble": {"kind": "bubble", "title": "Synthetic bubble", "data": {"points": [{"x": 1, "y": 2, "size": 10}, {"x": 3, "y": 4, "size": 20}]}}, "matrix2x2": {"kind": "matrix2x2", "title": "Synthetic matrix2x2", "data": {"quadrants": ["A", "B", "C", "D"], "items": []}}, "parallel": {"kind": "parallel", "title": "Synthetic parallel", "data": {"axes": ["A", "B", "C"], "items": [{"name": "A", "values": [0.2, 0.4, 0.6]}]}}, "ridgeline": {"kind": "ridgeline", "title": "Synthetic ridgeline", "data": {"groups": [{"name": "A", "samples": [1, 2, 4]}, {"name": "B", "samples": [2, 3, 5]}]}}, "stream": {"kind": "stream", "title": "Synthetic stream", "data": {"categories": ["A", "B"], "series": [{"name": "S1", "values": [10, 20]}, {"name": "S2", "values": [20, 10]}]}}}''')

def vector_deck():
    return {'schema':'slide-master/v1','title':'Synthetic vector export tests','size':[1600,900],
      'sources':{'synthetic':{'state':'synthetic','description':'Export route test; not business data'}},
      'pages':[{'id':kind,'title':'Synthetic '+kind,'source_ids':['synthetic'],
        'components':[{'id':kind+'-chart','type':'chart','spec':copy.deepcopy(spec)}]} for kind,spec in FIXTURES.items()]}

class VectorExportTests(unittest.TestCase):
    def test_all_vector_kinds_export_to_shapes_and_truthful_manifest(self):
        self.assertEqual(set(FIXTURES),set(VECTOR_CHART_KINDS))
        deck=vector_deck()
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'vectors.pptx';build(deck,p);prs=Presentation(p)
            self.assertEqual(len(prs.slides),len(VECTOR_CHART_KINDS))
            for slide in prs.slides:
                self.assertGreater(len(slide.shapes),0)
                self.assertFalse(any(s.has_chart for s in slide.shapes))
            with zipfile.ZipFile(p) as z:
                self.assertFalse(any(n.startswith('ppt/charts/') for n in z.namelist()))
            # This function pairs pages with scenes, even though only source specs are used.
            manifest=make_scene_manifest(deck,[{} for _ in deck['pages']])
            self.assertEqual(len(manifest['pages']),len(VECTOR_CHART_KINDS))
            for page in manifest['pages']:
                self.assertTrue(page['objects'])
                self.assertFalse(any(o['kind']=='native_chart' for o in page['objects']))
                self.assertTrue(all(not o['editability']['data'] for o in page['objects']))

    def test_bubble_area_is_proportional_and_zero_has_no_area(self):
        spec={'kind':'bubble','data':{'points':[{'x':0,'y':0,'size':0},{'x':1,'y':1,'size':1},{'x':2,'y':2,'size':4}]}}
        ops,_=component({'id':'b','type':'chart','spec':spec})
        dots=[o for o in ops if o['kind']=='dot']
        self.assertEqual(len(dots),2)
        self.assertAlmostEqual(dots[1]['w']/dots[0]['w'],2)
        for invalid in [-1,float('nan'),float('inf')]:
            spec['data']['points'][0]['size']=invalid
            with self.assertRaises(ValueError):component({'id':'b','type':'chart','spec':spec})

    def test_paths_are_continuous_filled_and_no_theme_shadow(self):
        prs=Presentation();slide=prs.slides.add_slide(prs.slide_layouts[6])
        op={'id':'polygon','kind':'path','points':[[10,10],[50,20],[30,40]],'fill':'#D71921','color':'#222222','width':3,'opacity':.5}
        sh=add_primitive(slide,op)
        self.assertEqual(len(slide.shapes),1)
        self.assertIsNotNone(sh._element.find('.//'+qn('a:close')))
        self.assertIsNotNone(sh._element.find('.//'+qn('a:solidFill')))
        self.assertIsNotNone(sh._element.find('.//'+qn('a:effectLst')))
        self.assertTrue(all(e.get('idx')=='0' for e in sh._element.findall('.//'+qn('a:effectRef'))))
        self.assertEqual(sh._element.find('.//'+qn('a:alpha')).get('val'),'50000')
        op.update(id='line',fill=None)
        sh2=add_primitive(slide,op)
        self.assertIsNone(sh2._element.find('.//'+qn('a:close')))
        self.assertEqual(len(slide.shapes),2)

if __name__=='__main__':unittest.main()
