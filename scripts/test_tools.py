import copy, json, tempfile, unittest, zipfile
from pathlib import Path
from engine import kpi_status, component, compile_page
from preflight import validate
from pptx import Presentation

class Semantics(unittest.TestCase):
    def test_higher_excess(self):
        r=kpi_status(120,100);self.assertEqual((r['met'],r['attainment'],r['difference']),(True,1.2,20))
    def test_lower_direction(self):self.assertTrue(kpi_status(8,10,'lower')['met'])
    def test_missing_not_zero(self):self.assertIsNone(kpi_status(None,100)['met']);self.assertFalse(kpi_status(0,100)['met'])
    def test_range_boundary(self):self.assertTrue(kpi_status(95,direction='range',interval=[95,105])['met'])
    def test_invalid_values(self):
        with self.assertRaises(ValueError):kpi_status(float('nan'),100)
        with self.assertRaises(ValueError):kpi_status(5,direction='range',interval=[10,2])
    def test_kpi_geometry_changes_with_value(self):
        spec={'id':'k','title':'Revenue','type':'bullet','value':50,'unit':'RMB','target':100,'direction':'higher'}
        a,_=component({'id':'k1','type':'kpi','spec':spec});spec['value']=80;b,_=component({'id':'k1','type':'kpi','spec':spec})
        widths=lambda ops:[o['w'] for o in ops if o['id'].endswith('progress')]
        self.assertNotEqual(widths(a),widths(b))
    def test_svg_chart_defaults_to_no_gridlines(self):
        from engine import component
        spec={'kind':'line','title':'Trend','data':{'categories':['Jan','Feb','Mar'],'series':[{'name':'A','values':[10,12,14]}]}}
        ops,_=component({'id':'chart','type':'chart','spec':spec})
        self.assertFalse(any(o['id'].endswith(tuple(f'grid{i}' for i in range(5))) for o in ops))
    def test_svg_subtle_gridlines_are_explicit_and_limited(self):
        from engine import component
        spec={'kind':'line','gridlines':'subtle','title':'Trend','data':{'categories':['Jan','Feb','Mar'],'series':[{'name':'A','values':[10,12,14]}]}}
        ops,_=component({'id':'chart','type':'chart','spec':spec})
        grids=[o for o in ops if 'grid' in o['id']]
        self.assertEqual(len(grids),3)
    def test_svg_unknown_gridline_style_fails_closed(self):
        from engine import component
        spec={'kind':'line','gridlines':'bold','title':'Trend','data':{'categories':['Jan','Feb','Mar'],'series':[{'name':'A','values':[10,12,14]}]}}
        with self.assertRaises(ValueError):component({'id':'chart','type':'chart','spec':spec})
    def test_unsupported_component_fails_closed(self):
        with self.assertRaises(ValueError):component({'id':'x','type':'external-skill'})

class Contract(unittest.TestCase):
    def base(self):return {'schema':'slide-master/v1','size':[1600,900],'sources':{'s':{'state':'illustrative'}},'pages':[{'id':'p','title':'Title','source_ids':['s'],'components':[{'id':'x','type':'primitives','ops':[{'id':'t','kind':'text','x':0,'y':0,'w':100,'h':20,'text':'test','size':12,'color':'#000000'}]}]}]}
    def test_valid(self):self.assertEqual(validate(self.base())['pages'],1)
    def test_missing_source(self):
        d=self.base();d['pages'][0]['source_ids']=['missing']
        with self.assertRaises(ValueError):validate(d)
    def test_duplicate_page(self):
        d=self.base();d['pages'].append(copy.deepcopy(d['pages'][0]))
        with self.assertRaises(ValueError):validate(d)
    def test_unsupported_type(self):
        d=self.base();d['pages'][0]['components'][0]['type']='other-skill'
        with self.assertRaises(ValueError):validate(d)

    def test_svg_renderer_honours_per_object_font(self):
        from build import svg
        scene={'id':'p','title':'Font test','width':1280,'height':720,'background':'#FFFFFF','ops':[{'id':'t','kind':'text','text':'Editorial title','x':10,'y':10,'w':400,'h':50,'size':30,'color':'#111111','font':'Georgia','italic':True}]}
        rendered=svg(scene)
        self.assertIn('font-family="Georgia"',rendered);self.assertIn('font-style="italic"',rendered)

class SvgNumberFormats(unittest.TestCase):
    def ops(self,**opts):
        spec={'kind':'line','value_min':1.9,'value_max':2.4,'number_format':'0.00','data':{'categories':['Jan','Feb'],'series':[{'name':'A','values':[2.01,2.11]}]},**opts}
        return component({'id':'chart','type':'chart','spec':spec})[0]
    def labels(self,**opts):return [o['text'] for o in self.ops(**opts) if '-tick' in o['id']]
    def test_fractional_axis_honors_precision(self):
        self.assertEqual(self.labels(),['2.40','2.28','2.15','2.03','1.90'])
    def test_major_unit_has_distinct_decimals(self):
        self.assertEqual(self.labels(value_major_unit=.1),['1.90','2.00','2.10','2.20','2.30','2.40'])
    def test_percent_axis_scales_and_suffixes(self):
        self.assertEqual(self.labels(number_format='0.0%',value_major_unit=.1),['190.0%','200.0%','210.0%','220.0%','230.0%','240.0%'])
    def test_unformatted_fractional_axis_is_not_rounded_to_integer(self):
        self.assertEqual(self.labels(number_format=None),['2.4','2.275','2.15','2.025','1.9'])
    def test_hidden_distinct_values_fail_closed(self):
        with self.assertRaisesRegex(ValueError,'hides distinct'):self.ops(number_format='0')
    def test_unsupported_excel_format_fail_closed(self):
        with self.assertRaisesRegex(ValueError,'unsupported number_format'):self.ops(number_format='0.00E+00')
    def test_invalid_major_units_fail_closed(self):
        for v in [0,-1,float('nan'),.00001]:
            with self.subTest(v=v),self.assertRaises(ValueError):self.ops(value_major_unit=v)
    def test_bar_labels_honor_separate_precision(self):
        ops=self.ops(kind='column',value_min=0,value_max=3,number_format='0.0',data_labels=True,data_label_number_format='0.00')
        self.assertEqual([o['text'] for o in ops if '-s0-label' in o['id']],['2.01','2.11'])

    def test_decimal_halves_match_business_display(self):
        data={'categories':['A','B','C','D'],'series':[{'name':'A','values':[2.675,1.005,-1.005,-.00001]}]}
        ops=self.ops(kind='column',value_min=-2,value_max=3,number_format='0.00',data_labels=True,data_label_number_format='0.00',data=data)
        self.assertEqual([o['text'] for o in ops if '-s0-label' in o['id']],['2.68','1.01','-1.01','0.00'])
    def test_percentage_rounds_in_decimal_space(self):
        data={'categories':['A','B'],'series':[{'name':'A','values':[.02675,-.02675]}]}
        ops=self.ops(kind='column',value_min=-.05,value_max=.05,number_format='0.0%',data_labels=True,data_label_number_format='0.00%',data=data)
        self.assertEqual([o['text'] for o in ops if '-s0-label' in o['id']],['2.68%','-2.68%'])
    def test_subtle_guides_span_explicit_tick_sequence(self):
        ops=self.ops(value_min=0,value_max=6,value_major_unit=1,number_format='0',gridlines='subtle')
        self.assertEqual([o['id'] for o in ops if '-grid' in o['id']],['chart--grid0','chart--grid3','chart--grid6'])

    def test_axis_halfpoints_survive_tick_arithmetic(self):
        data={'categories':['A','B'],'series':[{'name':'A','values':[0,.1]}]}
        self.assertEqual(self.labels(value_min=0,value_max=.1,number_format='0.00',data=data),['0.10','0.08','0.05','0.03','0.00'])
        self.assertEqual(self.labels(value_min=0,value_max=.3,number_format='0.00',data=data),['0.30','0.23','0.15','0.08','0.00'])

if __name__=='__main__':unittest.main(verbosity=2)




