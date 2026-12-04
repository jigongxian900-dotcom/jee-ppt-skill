import copy,io,tempfile,unittest,zipfile
from pathlib import Path
from lxml import etree
from openpyxl import load_workbook
from native_pptx import build
from pptx import Presentation
from pptx.oxml.ns import qn

NS={'c':'http://schemas.openxmlformats.org/drawingml/2006/chart','a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
class NativeChartOptionsTests(unittest.TestCase):
    def render(self,kind='column',**options):
        spec={'kind':kind,'data':{'categories':['Jan','Feb'],'series':[{'name':'Target','values':[10,20]},{'name':'Actual','values':[9,None]}]},**options}
        deck={'size':[1600,900],'pages':[{'components':[{'id':'test','type':'chart','at':[0,0],'spec':spec}]}]}
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'chart.pptx';build(deck,p)
            with zipfile.ZipFile(p) as z:
                root=etree.fromstring(z.read('ppt/charts/chart1.xml'));embedded=z.read(next(n for n in z.namelist() if n.startswith('ppt/embeddings/')))
        return root,load_workbook(io.BytesIO(embedded),data_only=False)
    def test_precision_layout_and_workbook(self):
        root,wb=self.render(legend=False,value_min=0,value_max=30,value_major_unit=10,number_format='0.0',data_labels=True,data_label_size=15,data_label_number_format='0.00',data_label_position='outside_end',gap_width=70,overlap=-20,plot_area={'x':.1,'y':.05,'w':.85,'h':.8})
        def val(p):return root.xpath(p,namespaces=NS)
        self.assertFalse(val('//c:legend'));self.assertEqual(val('//c:valAx/c:scaling/c:max/@val'),['30.0']);self.assertEqual(val('//c:valAx/c:majorUnit/@val'),['10.0']);self.assertEqual(val('//c:valAx/c:numFmt/@formatCode'),['0.0'])
        self.assertEqual(val('//c:gapWidth/@val'),['70']);self.assertEqual(val('//c:overlap/@val'),['-20']);self.assertEqual(val('//c:dLbls/c:dLblPos/@val'),['outEnd']);self.assertEqual(val('//c:dLbls/c:numFmt/@formatCode'),['0.00']);self.assertEqual(val('//c:dLbls/c:txPr//a:defRPr/@sz'),['1500'])
        self.assertEqual(val('//c:manualLayout/c:w/@val'),['0.85']);self.assertEqual(len(val('/c:chartSpace/c:spPr/a:noFill')),1);self.assertEqual(len(val('//c:plotArea/c:spPr/a:noFill')),1)
        ws=wb.active;self.assertEqual(ws['B2'].value,10);self.assertEqual(ws['C2'].value,9);self.assertIsNone(ws['C3'].value)
        children=[etree.QName(e).localname for e in root];self.assertLess(children.index('spPr'),children.index('externalData'))
    def test_line_styling_and_axis_precision(self):
        root,_=self.render('line',line_width=2.5,marker_size=0,value_min=.5,value_max=1.5,number_format='0.00')
        self.assertEqual(root.xpath('//c:ser/c:spPr/a:ln/@w',namespaces=NS),['31750','31750']);self.assertEqual(root.xpath('//c:marker/c:symbol/@val',namespaces=NS),['none','none'])

    def test_waterfall_with_labels_disabled_omits_label_groups(self):
        root, _ = self.render('waterfall', native_waterfall=True, data_labels=False,
                              data={'start': 100, 'changes': [{'name': 'Jan', 'value': -15}], 'end': 85})
        self.assertFalse(root.xpath('//c:dLbls', namespaces=NS))
        self.assertEqual(len(root.xpath('//c:barChart/c:ser', namespaces=NS)), 4)
    def test_nested_columns_keep_same_axis_and_workbook(self):
        from engine import _chart_ops

        root, workbook = self.render(gap_width=70, nested_gap_width=230, value_max=30)
        plots = root.xpath('//c:barChart', namespaces=NS)
        self.assertEqual([p.xpath('c:gapWidth/@val', namespaces=NS) for p in plots], [['70'], ['230']])
        self.assertEqual(plots[0].xpath('c:axId/@val', namespaces=NS), plots[1].xpath('c:axId/@val', namespaces=NS))
        self.assertEqual([len(p.xpath('c:ser', namespaces=NS)) for p in plots], [1, 1])
        self.assertEqual(tuple(workbook.active.values)[1:], (('Jan', 10, 9), ('Feb', 20, None)))

        data = {'categories': ['Jan', 'Feb'], 'series': [{'name': 'Target', 'values': [10, 20]},
                                                          {'name': 'Actual', 'values': [9, None]}]}
        ops = {op['id']: op for op in _chart_ops({'kind': 'column', 'nested_gap_width': 230, 'data': data}, [0, 0])}
        rear, front = ops['s0-bar0'], ops['s1-bar0']
        self.assertAlmostEqual(rear['x'] + rear['w'] / 2, front['x'] + front['w'] / 2)
        self.assertLess(front['w'], rear['w'])
        self.assertNotIn('s1-bar1', ops)
        with self.assertRaises(ValueError):
            self.render(gap_width=80, nested_gap_width=60)
    def test_month_label_interval_keeps_every_data_point(self):
        from engine import _chart_ops

        data={'categories':[f'{month}月' for month in range(1, 11)],
              'series':[{'name':'营业额','values':list(range(1, 11))}]}
        spec={'kind':'line','data':data,'category_label_interval':3}
        root, workbook = self.render(**spec)
        self.assertEqual(root.xpath('//c:catAx/c:tickLblSkip/@val',namespaces=NS), ['3'])
        self.assertEqual(workbook.active.max_row, 11)
        ops = _chart_ops(spec,[0,0])
        self.assertEqual([op['text'] for op in ops if op['id'].startswith('cat')],['1月','4月','7月','10月'])
        self.assertEqual(len([op for op in ops if op['id'].startswith('s0-p')]),10)
        with self.assertRaises(ValueError):
            self.render('line',category_label_interval=True)
    def test_invalid_options_fail(self):
        cases=[{'legend':'false'},{'value_min':2,'value_max':1},{'value_major_unit':0},{'gap_width':501},{'overlap':-101},{'marker_size':1},{'data_label_position':'garbage'},{'plot_area':{'x':.8,'y':0,'w':.5,'h':1}},{'plot_area':{'x':0,'y':0,'w':float('nan'),'h':1}}]
        for opts in cases:
            with self.subTest(opts=opts),self.assertRaises(ValueError):self.render(**opts)
        with self.assertRaises(ValueError):self.render(category_label_position='below_zero')
    def test_month_labels_can_stay_below_negative_values(self):
        root,_=self.render(category_label_position='low',value_min=-100,value_max=40)
        self.assertEqual(root.xpath('//c:catAx/c:tickLblPos/@val',namespaces=NS),['low'])
    def test_legacy_defaults_retained(self):
        root,_=self.render();self.assertTrue(root.xpath('//c:legend',namespaces=NS));self.assertEqual(root.xpath('//c:valAx/c:scaling/c:min/@val',namespaces=NS),['0.0'])
    def test_bar_preview_shares_office_orientation_and_preserves_signed_values(self):
        from engine import _chart_ops

        data={'categories':['缺测','持平','下滑','增长'],
              'series':[{'name':'变化','values':[None,0,-10,20]}]}
        spec=dict(kind='bar',width=600,height=280,data=data,value_max=20,
                  value_major_unit=10,data_labels=True,number_format='0')
        root,wb=self.render(**spec)
        self.assertEqual(root.xpath('//c:barDir/@val',namespaces=NS),['bar'])
        self.assertEqual(root.xpath('//c:valAx/c:scaling/c:min/@val',namespaces=NS),['-10.0'])
        self.assertEqual([row[1] for row in wb.active.iter_rows(min_row=2,values_only=True)],[None,0,-10,20])
        ops={op['id']:op for op in _chart_ops(spec,[0,0])}
        positive,negative=ops['s0-bar3'],ops['s0-bar2']
        zero_x=ops['zero-axis']['points'][0][0]
        self.assertLess(positive['y'],negative['y'])
        self.assertAlmostEqual(positive['x'],zero_x)
        self.assertAlmostEqual(negative['x']+negative['w'],zero_x)
        self.assertAlmostEqual(positive['w'],2*negative['w'])
        self.assertNotIn('s0-bar0',ops)
        self.assertNotIn('s0-bar1',ops)
        self.assertEqual(ops['value-0-1']['text'],'0')
        self.assertNotIn('value-0-0',ops)
    def test_percent_stack_preserves_source_units_and_hides_axes(self):
        from engine import _chart_ops
        data=dict(categories=['Use'],series=[dict(name='Cost',values=[20]),dict(name='Net',values=[10])])
        spec=dict(kind='bar',grouping='percent_stacked',width=300,height=60,gap_width=0,data=data)
        bars=_chart_ops(spec,[10,15])
        self.assertEqual([(b['x'],b['w']) for b in bars],[(10,200),(210,100)])
        root,workbook=self.render(**spec)
        self.assertEqual(root.xpath('//c:grouping/@val',namespaces=NS),['percentStacked'])
        self.assertEqual(root.xpath('//c:overlap/@val',namespaces=NS),['100'])
        hidden=root.xpath('//c:catAx/c:delete | //c:valAx/c:delete',namespaces=NS)
        self.assertEqual([node.get('val','1') for node in hidden],['1','1'])
        self.assertFalse(root.xpath('//c:legend',namespaces=NS))
        self.assertEqual([workbook.active[cell].value for cell in ('B2','C2')],[20,10])
        with self.assertRaises(ValueError):self.render(**spec,value_max=100)
    def test_selective_labels_and_workbook_preserved(self):
        root,wb=self.render('line',data_label_points={'Target':['Feb'],'Actual':['Jan']},data_label_size=15)
        series=root.xpath('//c:lineChart/c:ser',namespaces=NS)
        for ser,expected in zip(series,[['1','0'],['0','1']]):
            self.assertEqual([('1' if label.find('{'+NS['c']+'}delete') is not None else '0') for label in ser.xpath('c:dLbls/c:dLbl',namespaces=NS)],expected)
            self.assertEqual(ser.xpath('c:dLbls/c:dLbl/c:showVal/@val',namespaces=NS),['1'])
            self.assertEqual(ser.xpath('c:dLbls/c:dLbl/c:idx/@val',namespaces=NS),['0','1'])
        for ser in series:
            self.assertEqual(ser.xpath('c:dLbls/c:showVal/@val',namespaces=NS),['1'])
            self.assertEqual(ser.xpath('c:dLbls/c:txPr//a:defRPr/@sz',namespaces=NS),['1500'])
        self.assertEqual(wb.active['B3'].value,20)
        self.assertIsNone(wb.active['C3'].value)
        baseline,_=self.render('line')
        self.assertEqual(root.xpath('//c:val/c:numRef/c:numCache//c:v/text()',namespaces=NS),baseline.xpath('//c:val/c:numRef/c:numCache//c:v/text()',namespaces=NS))
    def test_selective_labels_fail_closed(self):
        for mapping in [None,[],{'Unknown':['Jan']},{'Target':['Unknown']},{'Actual':['Feb']},{'Target':'Jan'}]:
            with self.subTest(mapping=mapping),self.assertRaises(ValueError):self.render(data_label_points=mapping)
        with self.assertRaises(ValueError):self.render(data_labels=False,data_label_points={})
        with self.assertRaises(ValueError):self.render('scatter',data_label_points={})
    def test_pie_and_ring_use_explicit_colors(self):
        for kind in ('pie','doughnut'):
            root,wb=self.render(kind,colors=['#123456','#EEEEEE'])
            self.assertEqual(root.xpath('(//c:ser)[1]/c:dPt/c:spPr/a:solidFill/a:srgbClr/@val',namespaces=NS),['123456','EEEEEE'])
            self.assertEqual(wb.active['B2'].value,10)
    def test_doughnut_hole_size_is_retained_in_native_chart(self):
        root,_=self.render('doughnut',hole_size=78)
        self.assertEqual(root.xpath('//c:doughnutChart/c:holeSize/@val',namespaces=NS),['78'])
        for value in (True,9,91,70.5):
            with self.subTest(value=value),self.assertRaises(ValueError):
                self.render('doughnut',hole_size=value)
        with self.assertRaises(ValueError):self.render('pie',hole_size=78)
    def test_no_selective_labels_preserves_legacy_xml(self):
        root,_=self.render(data_labels=True)
        self.assertFalse(root.xpath('//c:ser/c:dLbls',namespaces=NS))
class NativeWaterfallTests(unittest.TestCase):
    def spec(self):
        return {'kind':'waterfall','native_waterfall':True,'data':{'start':120,'changes':[{'name':'Added','value':40},{'name':'Lost','value':-80},{'name':'Restored','value':10}],'end':90},'value_max':200,'value_decimals':1}

    def deck(self,spec):return {'size':[1600,900],'pages':[{'id':'p','components':[{'id':'bridge','type':'chart','at':[0,0],'spec':spec}]}]}

    def test_native_structure_formula_caches_signs_and_default_vector(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'a.pptx';report=build(self.deck(self.spec()),p)
            chart=Presentation(p).slides[0].shapes[0].chart
            self.assertEqual(report['native_waterfalls'][0]['route'],'native-stacked-column')
            self.assertEqual(chart.plots[0]._element.find(qn('c:grouping')).get('val'),'stacked')
            self.assertEqual([list(s.values) for s in chart.series],[[0,120,80,80,0],[0,40,0,10,0],[0,0,80,0,0],[120,0,0,0,90]])
            wf=load_workbook(io.BytesIO(chart.part.chart_workbook.xlsx_part.blob),data_only=False)
            wv=load_workbook(io.BytesIO(chart.part.chart_workbook.xlsx_part.blob),data_only=True)
            self.assertEqual(wf.active['G4'].value,'=G3+F4');self.assertEqual(wv.active['G4'].value,80)
            self.assertEqual(wv.active['F4'].value,-80);self.assertEqual(wv.active['F6'].value,90)
            self.assertEqual(chart.series[1]._element.find(qn('c:dLbls')).find(qn('c:numFmt')).get('formatCode'),'+#,##0.0;-#,##0.0;""')
            self.assertEqual(chart.series[2]._element.find(qn('c:dLbls')).find(qn('c:numFmt')).get('formatCode'),'-#,##0.0;-#,##0.0;""')
            for label in chart.series[3]._element.findall(qn('c:dLbls')+'/'+qn('c:dLbl')):
                self.assertEqual(label.find(qn('c:numFmt')).get('formatCode'),'#,##0.0')
                self.assertEqual(label.find(qn('c:showLegendKey')).get('val'),'0')
                self.assertEqual(label.find(qn('c:showCatName')).get('val'),'0')
                self.assertEqual(label.find(qn('c:showSerName')).get('val'),'0')
                self.assertEqual(label.find(qn('c:showVal')).get('val'),'1')
                self.assertIsNotNone(label.find(qn('c:txPr')))
            colors=chart._chartSpace.findall('.//'+qn('a:defRPr')+'/'+qn('a:solidFill')+'/'+qn('a:srgbClr'))
            self.assertTrue(any(n.get('val')=='233847' for n in colors))
            vector=self.spec();vector.pop('native_waterfall');build(self.deck(vector),p)
            self.assertFalse(any(s.has_chart for s in Presentation(p).slides[0].shapes))

    def test_invalid_source_does_not_write_pptx(self):
        bad=[]
        for field,value in [('start',None),('start',-1),('end',91),('end',None),('changes',[]),('changes',[{'name':'a','value':float('nan')}]),('changes',[{'name':'a','value':-121}])]:
            spec=self.spec();spec['data'][field]=value;bad.append(spec)
        for field,value in [('value_min',10),('value_max',150),('native_waterfall','true'),('data_label_position','outside_end'),('data_label_points',{}),('colors',['#000000'])]:
            spec=self.spec();spec[field]=value;bad.append(spec)
        for spec in bad:
            with self.subTest(spec=spec),tempfile.TemporaryDirectory() as td:
                p=Path(td)/'bad.pptx'
                with self.assertRaises(ValueError):build(self.deck(spec),p)
                self.assertFalse(p.exists())

    def test_zero_start_and_optional_end(self):
        from engine import native_waterfall_data
        s=self.spec();s['data']={'start':0,'changes':[{'name':'up','value':30},{'name':'down','value':-30}]}
        m=native_waterfall_data(s);self.assertEqual(m['cumulative'],[0,30,0,0])

if __name__=='__main__':unittest.main()
