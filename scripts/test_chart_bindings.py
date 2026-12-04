import copy,hashlib,io,json,tempfile,unittest,zipfile
from pathlib import Path
from lxml import etree as E
from openpyxl import load_workbook
from pptx import Presentation
from pptx.oxml.ns import qn
from native_pptx import build
from chart_bindings import (BindingError,BindingReviewRequired,evaluate,apply_initial_bindings,initial_binding_receipt,attach_bindings,refresh_pptx)

S='slide-master/chart-bindings/v1'
def ref(op,chart='sales',series='实际',**kw):return dict(op=op,chart=chart,series=series,**kw)
def diff(a,b):return dict(op='difference',args=[a,b])
def ratio(a,b):return dict(op='ratio',args=[a,b])
def fixture(domain='revenue'):
    revenue=domain=='revenue';page='finance' if revenue else 'support';chart='recurring-revenue' if revenue else 'response-time'
    cats=['小团队','中团队','大客户'] if revenue else ['早班','中班','晚班'];actual=[48,102,190] if revenue else [4,6,8];target=[80,120,200] if revenue else [5,5,5]
    spec={'schema':S,'charts':{'sales':{'page_id':page,'chart_component_id':chart}},'bindings':[
      {'id':'sum','target':{'page_id':page,'shape_name':'summary'},'property':'text','template':'合计 {value:,.1f}','value':ref('sum')},
      {'id':'gap','target':{'page_id':page,'shape_name':'gap'},'property':'text','template':'差额 {value:+.1f}','value':diff(ref('sum',series='目标'),ref('sum'))},
      {'id':'width','target':{'page_id':page,'shape_name':'fill'},'property':'width','value':ratio(ref('sum'),ref('sum',series='目标')),'base_shape':{'page_id':page,'shape_name':'track'},'range':[0,2]},
      {'id':'claim','target':{'page_id':page,'shape_name':'claim'},'property':'text','value':{'op':'if','test':{'op':'gt','args':[ref('sum'),ref('sum',series='目标')]},'then':'高于目标','else':'尚有差额'}}]}
    ops=[{'id':i,'kind':'text','text':'待计算','x':40,'y':20+j*70,'w':550,'h':60,'font':'Aptos Display','size':32,'bold':True,'italic':True,'color':'#153E47'} for j,i in enumerate(['summary','gap','claim'])]+[
       {'id':'track','kind':'rect','x':40,'y':240,'w':500,'h':15,'color':'#DAE2DF'},{'id':'fill','kind':'rect','x':40,'y':240,'w':10,'h':15,'color':'#246D77'}]
    d={'schema':'slide-master/v1','title':domain,'size':[1600,900],'sources':{'s':{'state':'synthetic'}},'bindings':spec,'pages':[{'id':page,'title':domain,'background':'#F8F7F1','source_ids':['s'],'components':[{'id':'copy','type':'primitives','ops':ops},{'id':chart,'type':'chart','at':[600,100],'spec':{'kind':'column' if revenue else 'line','data':{'categories':cats,'series':[{'name':'目标','values':target},{'name':'实际','values':actual}]},'width':900,'height':600,'legend':False,'value_min':0,'value_max':300 if revenue else 20,'colors':['#B8C7C0','#246D77'],'gap_width':55 if revenue else 150,'plot_area':{'x':.1,'y':.1,'w':.8,'h':.75},'number_format':'0.0'}}]}]}
    if not revenue:d['pages'][0]['components'][1]['spec'].pop('gap_width')
    return d,spec

def change_xlsx_only(path,cell,value):
    with zipfile.ZipFile(path) as z:files={n:z.read(n) for n in z.namelist()}
    name=next(n for n in files if n.startswith('ppt/embeddings/'));wb=load_workbook(io.BytesIO(files[name]));wb.active[cell]=value;b=io.BytesIO();wb.save(b);files[name]=b.getvalue()
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
        for n,blob in files.items():z.writestr(n,blob)

def shape(prs,name):return next(s for sl in prs.slides for s in sl.shapes if s.name==name)


class NativeWaterfallBindingTests(unittest.TestCase):
    def fixture(self):
        d,s=fixture();c=d['pages'][0]['components'][1]
        c['spec']={'kind':'waterfall','native_waterfall':True,'width':900,'height':600,'value_max':200,'data':{'start':120,'changes':[{'name':'up','value':40},{'name':'down','value':-80},{'name':'recover','value':10}],'end':90,'start_label':'start','end_label':'end'}}
        net=diff(ref('value',series='total',category='end'),ref('value',series='total',category='start'))
        s['bindings']=[{'id':'net','target':{'page_id':'finance','shape_name':'summary'},'property':'text','template':'Net {value:+.1f}','value':net},
                       {'id':'direction','target':{'page_id':'finance','shape_name':'claim'},'property':'text','value':{'op':'if','test':{'op':'gt','args':[net,0]},'then':'Up','else':'Down'}}]
        return d,s

    def modify(self,path,changes):
        """Modify exact workbook XML cells while preserving unrelated caches.

        Test fixtures emulate Excel caches; actual Office acceptance is separate.
        """
        p=Presentation(path);c=shape(p,'recurring-revenue').chart;blob=c.part.chart_workbook.xlsx_part.blob
        with zipfile.ZipFile(io.BytesIO(blob)) as z:parts={n:z.read(n) for n in z.namelist()}
        ns={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'};root=E.fromstring(parts['xl/worksheets/sheet1.xml'])
        for address,value in changes.items():
            cell=root.find(f'.//s:c[@r="{address}"]',ns);v=cell.find('s:v',ns)
            if value is None:
                if v is not None:cell.remove(v)
            else:
                if v is None:v=E.SubElement(cell,'{'+ns['s']+'}v')
                v.text=str(value)
        parts['xl/worksheets/sheet1.xml']=E.tostring(root);out=io.BytesIO()
        with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
            for n,b in parts.items():z.writestr(n,b)
        c.part.chart_workbook.update_from_xlsx_blob(out.getvalue());p.save(path)

    def test_generated_formula_sources_refresh_and_sign_flip(self):
        from native_pptx import waterfall_workbook
        from engine import native_waterfall_data
        with tempfile.TemporaryDirectory() as td:
            d,s=self.fixture();p=Path(td)/'source.pptx';out=Path(td)/'new.pptx'
            bound=apply_initial_bindings(d);self.assertEqual(bound['pages'][0]['components'][0]['ops'][0]['text'],'Net -30.0')
            build(bound,p);attach_bindings(p,s,d)
            # Flip the negative contribution positive; the old declared end is
            # deliberately not reused as an edit-time assertion.
            changed=copy.deepcopy(d['pages'][0]['components'][1]['spec']);changed['data']['changes'][1]['value']=20;changed['data'].pop('end')
            prs=Presentation(p);chart=shape(prs,'recurring-revenue').chart;chart.part.chart_workbook.update_from_xlsx_blob(waterfall_workbook(native_waterfall_data(changed)));prs.save(p)
            before=p.read_bytes();receipt=refresh_pptx(p,out=out);prs=Presentation(out)
            self.assertEqual(p.read_bytes(),before);self.assertEqual(receipt['charts_refreshed'],1)
            self.assertEqual(shape(prs,'summary').text,'Net +70.0');self.assertEqual(shape(prs,'claim').text,'Up')
            chart=shape(prs,'recurring-revenue').chart;self.assertEqual(chart.series[1].values[2],20);self.assertEqual(chart.series[2].values[2],0);self.assertEqual(chart.series[3].values[-1],190)
            self.assertEqual(load_workbook(io.BytesIO(chart.part.chart_workbook.xlsx_part.blob)).active['G4'].value,'=G3+F4')

    def test_edit_time_fail_closed_including_stale_and_missing_cache(self):
        cases=[{'F3':None},{'C3':None},{'F3':50},{'F3':-121},{'F3':90}, {'G4':999},{'F6':999}]
        for changes in cases:
            with self.subTest(changes=changes),tempfile.TemporaryDirectory() as td:
                d,s=self.fixture();p=Path(td)/'source.pptx';out=Path(td)/'new.pptx';build(apply_initial_bindings(d),p);attach_bindings(p,s,d)
                self.modify(p,changes);before=p.read_bytes()
                with self.assertRaises(BindingReviewRequired):refresh_pptx(p,out=out)
                self.assertFalse(out.exists());self.assertEqual(p.read_bytes(),before)

    def test_stacked_cumulative_overflow_and_auto_contract_without_bindings(self):
        with tempfile.TemporaryDirectory() as td:
            d,s=self.fixture();d.pop('bindings');p=Path(td)/'source.pptx';out=Path(td)/'new.pptx';build(d,p)
            self.assertEqual(refresh_pptx(p,out=out)['charts_refreshed'],1)
            # Every helper is <=150, but the stacked top reaches 160.
            prs=Presentation(p);shape(prs,'recurring-revenue').chart.value_axis.maximum_scale=150;prs.save(p)
            blocked=Path(td)/'blocked.pptx'
            with self.assertRaises(BindingReviewRequired):refresh_pptx(p,out=blocked)
            self.assertFalse(blocked.exists())

    def test_point_fill_rejects_every_native_waterfall_series_and_category(self):
        with tempfile.TemporaryDirectory() as td:
            d,s=self.fixture();p=Path(td)/'source.pptx';out=Path(td)/'blocked.pptx'
            build(apply_initial_bindings(d),p);attach_bindings(p,s,d);before=p.read_bytes()
            for series in ('base','increase','decrease','total'):
                for category in ('start','up','down','recover','end'):
                    with self.subTest(series=series,category=category):
                        forbidden=copy.deepcopy(s)
                        forbidden['bindings'].append({'id':'forbidden-fill','property':'chart_point_fill','target':{'chart':'sales','series':series,'category':category},'value':'#FF0000'})
                        with self.assertRaises(BindingError):apply_initial_bindings(d,forbidden)
                        with self.assertRaisesRegex(BindingError,'semantic series'):refresh_pptx(p,forbidden,out)
                        self.assertFalse(out.exists());self.assertEqual(p.read_bytes(),before)
            attach_bindings(p,forbidden,d);before=p.read_bytes();out.write_bytes(b'preserve-existing-output')
            with self.assertRaisesRegex(BindingError,'Output already exists'):refresh_pptx(p,out=out)
            self.assertEqual(p.read_bytes(),before);self.assertEqual(out.read_bytes(),b'preserve-existing-output')

class ChartBindingsTests(unittest.TestCase):
    def test_initial_receipt_is_recomputed_and_source_unchanged(self):
        d,s=fixture();before=copy.deepcopy(d);out=apply_initial_bindings(d);self.assertEqual(d,before)
        self.assertEqual(out['pages'][0]['components'][0]['ops'][0]['text'],'合计 340.0')
        self.assertEqual(out['pages'][0]['components'][0]['ops'][-1]['w'],425)
        out['chart_binding_receipt']=[{'value':'forged'}]
        self.assertNotEqual(initial_binding_receipt(out),out['chart_binding_receipt'])
    def test_forged_receipt_without_binding_spec_is_not_evidence(self):
        d,_=fixture();d.pop('bindings');d['chart_binding_receipt']=[{'value':'forged'}]
        self.assertEqual(initial_binding_receipt(d),[])

    def test_two_businesses_refresh_from_xlsx_not_stale_cache(self):
        for domain,new_value,expected in [('revenue',200,350),('support',10,20)]:
            with self.subTest(domain=domain),tempfile.TemporaryDirectory() as td:
                d,s=fixture(domain);src=Path(td)/'source.pptx';out=Path(td)/'out.pptx';bound=apply_initial_bindings(d);build(bound,src);attach_bindings(src,s,d)
                change_xlsx_only(src,'C4',new_value)
                # Intentional stale chart cache still shows the original final value.
                self.assertNotEqual(shape(Presentation(src),s['charts']['sales']['chart_component_id']).chart.series[1].values[-1],new_value)
                oldchart=shape(Presentation(src),s['charts']['sales']['chart_component_id']).chart
                oldlayout=oldchart._chartSpace.find('.//'+qn('c:manualLayout')).xml
                oldstyles=[ser._element.find(qn('c:spPr')).xml for ser in oldchart.series]
                h=hashlib.sha256(src.read_bytes()).hexdigest();report=refresh_pptx(src,out=out);self.assertEqual(report['charts_refreshed'],1);self.assertEqual(hashlib.sha256(src.read_bytes()).hexdigest(),h)
                p=Presentation(out);self.assertEqual(shape(p,'summary').text,f'合计 {expected:.1f}')
                self.assertEqual(shape(p,s['charts']['sales']['chart_component_id']).chart.series[1].values[-1],new_value)
                run=shape(p,'summary').text_frame.paragraphs[0].runs[0];self.assertEqual(run.font.name,'Aptos Display');self.assertTrue(run.font.bold);self.assertTrue(run.font.italic);self.assertEqual(str(run.font.color.rgb),'153E47')
                chart=shape(p,s['charts']['sales']['chart_component_id']).chart
                self.assertFalse(chart.has_legend);self.assertEqual(chart.value_axis.maximum_scale,300 if domain=='revenue' else 20)
                self.assertEqual(chart._chartSpace.find('.//'+qn('c:manualLayout')).xml,oldlayout)
                self.assertEqual([ser._element.find(qn('c:spPr')).xml for ser in chart.series],oldstyles)
                wb=load_workbook(io.BytesIO(chart.part.chart_workbook.xlsx_part.blob),data_only=True);self.assertEqual(wb.active['C4'].value,new_value)
                self.assertEqual(shape(p,'claim').text,'高于目标' if domain=='support' else '尚有差额')
    def test_missing_zero_and_unsupported_ops_are_explicit(self):
        c={'c':{'categories':['a','b'],'series':[{'name':'v','values':[0,None]}]}}
        self.assertEqual(evaluate(ref('value','c','v',category='a'),c),0)
        with self.assertRaises(BindingReviewRequired):evaluate(ref('sum','c','v'),c)
        self.assertEqual(evaluate(ref('sum','c','v',missing='skip'),c),0)
        with self.assertRaises(BindingReviewRequired):evaluate(ratio(1,0),c)
        with self.assertRaises(BindingError):evaluate({'op':'exec','args':[1,2]},c)
        with self.assertRaises(BindingError):evaluate(ref('value','c','v',category='missing'),c)
    def test_template_suffix_and_multiple_fields(self):
        d,s=fixture();s['bindings'][0]['template']='累计{value:.1f}万元'
        out=apply_initial_bindings(d,s);self.assertEqual(out['pages'][0]['components'][0]['ops'][0]['text'],'累计340.0万元')
        s['bindings'][0].pop('value');s['bindings'][0]['fields']={'a':ref('sum'),'b':ref('sum',series='目标')};s['bindings'][0]['template']='实际{a:.1f} / 目标{b:.1f} 万元'
        out=apply_initial_bindings(d,s);self.assertEqual(out['pages'][0]['components'][0]['ops'][0]['text'],'实际340.0 / 目标400.0 万元')

    def test_safe_format_and_width_guard(self):
        d,s=fixture();s['bindings'][0]['template']='{value.__class__}'
        with self.assertRaises(BindingError):apply_initial_bindings(d,s)
        d,s=fixture();s['bindings'][2]['value']=4
        with self.assertRaises(BindingReviewRequired):apply_initial_bindings(d,s)
    def test_cell_expression_uses_embedded_cell(self):
        with tempfile.TemporaryDirectory() as td:
            d,s=fixture();s['bindings'][0]['value']={'op':'cell','chart':'sales','cell':'C4'}
            p=Path(td)/'a.pptx';build(d,p);attach_bindings(p,s,d);change_xlsx_only(p,'C4',200)
            out=Path(td)/'b.pptx';refresh_pptx(p,out=out);self.assertEqual(shape(Presentation(out),'summary').text,'合计 200.0')
            with self.assertRaises(BindingError):apply_initial_bindings(d,s)
    def test_axis_overflow_and_formula_cache_require_review_before_write(self):
        for val in [1000,'=1+2']:
            with self.subTest(value=val),tempfile.TemporaryDirectory() as td:
                d,s=fixture();p=Path(td)/'a.pptx';out=Path(td)/'b.pptx';build(d,p);attach_bindings(p,s,d);change_xlsx_only(p,'C4',val)
                with self.assertRaises(BindingReviewRequired):refresh_pptx(p,out=out)
                self.assertFalse(out.exists())
    def test_multiple_charts_and_page_identity_survive_reorder(self):
        with tempfile.TemporaryDirectory() as td:
            d,s=fixture();other,os=fixture('support');d['pages']+=other['pages'];s['charts']['service']={'page_id':'support','chart_component_id':'response-time'}
            s['bindings'].append({'id':'service','target':{'page_id':'support','shape_name':'summary'},'property':'text','template':'响应 {value:.1f}','value':ref('last','service')})
            p=Path(td)/'a.pptx';build(d,p);attach_bindings(p,s,d);prs=Presentation(p);ids=prs.slides._sldIdLst;ids.insert(0,ids[-1]);prs.save(p)
            out=Path(td)/'b.pptx';refresh_pptx(p,out=out);prs=Presentation(out);self.assertEqual(prs.slides[0].shapes[0].text,'响应 8.0');self.assertEqual(prs.slides[1].shapes[0].text,'合计 340.0')
    def test_mixed_character_styles_do_not_silently_flatten(self):
        with tempfile.TemporaryDirectory() as td:
            d,s=fixture();p=Path(td)/'a.pptx';build(d,p);attach_bindings(p,s,d);prs=Presentation(p);r=shape(prs,'summary').text_frame.paragraphs[0].add_run();r.text='extra';r.font.bold=False;prs.save(p)
            with self.assertRaises(BindingReviewRequired):refresh_pptx(p,out=Path(td)/'b.pptx')
    def test_inplace_is_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            d,s=fixture();p=Path(td)/'a.pptx';build(d,p)
            with self.assertRaises(BindingError):refresh_pptx(p,s,p)


    def color_fixture(self):
        d,s=fixture();v=ref('value',category='大客户')
        b={'id':'color','property':'chart_point_fill','target':{'chart':'sales','series':'实际','category':'大客户'},'value':{'op':'if','test':{'op':'ge','args':[v,200]},'then':'#228844','else':'#AA3344'}}
        s['bindings'].append(b)
        return d,s,b

    def test_point_fill_source_and_workbook_boundary(self):
        for value,color in [(199,'AA3344'),(200,'228844'),(201,'228844')]:
            with self.subTest(value=value),tempfile.TemporaryDirectory() as td:
                d,s,b=self.color_fixture();original=copy.deepcopy(d)
                d['pages'][0]['components'][1]['spec']['point_colors']={'实际':{'小团队':'#123456'}}
                bound=apply_initial_bindings(d)
                self.assertEqual(bound['pages'][0]['components'][1]['spec']['point_colors']['实际']['大客户'],'#AA3344')
                self.assertNotIn('大客户',d['pages'][0]['components'][1]['spec']['point_colors']['实际'])
                src=Path(td)/'a.pptx';out=Path(td)/'b.pptx';build(bound,src);attach_bindings(src,s,d)
                change_xlsx_only(src,'C4',value);before=src.read_bytes();report=refresh_pptx(src,out=out)
                entry=next(x for x in report['changes'] if x['property']=='chart_point_fill')
                self.assertEqual(entry['before'],{'type':'solidFill','color_type':'srgbClr','color':'AA3344'})
                self.assertLess(len(json.dumps(entry)),500)
                self.assertEqual(src.read_bytes(),before)
                chart=shape(Presentation(out),'recurring-revenue').chart
                self.assertEqual(str(chart.series[1].points[2].format.fill.fore_color.rgb),color)
                self.assertEqual(str(chart.series[1].points[0].format.fill.fore_color.rgb),'123456')
                self.assertEqual(list(chart.series[1].values),[48,102,value])
                self.assertEqual(list(chart.series[0].values),[80,120,200])

    def test_point_fill_rejects_invalid_source(self):
        for case in ('color','series','category','duplicate_series','duplicate_category','missing','kind'):
            with self.subTest(case=case):
                d,s,b=self.color_fixture();spec=d['pages'][0]['components'][1]['spec']
                if case=='color':b['value']='red'
                if case=='series':b['target']['series']='absent'
                if case=='category':b['target']['category']='absent'
                if case=='duplicate_series':spec['data']['series'][0]['name']='实际'
                if case=='duplicate_category':spec['data']['categories'][0]='大客户'
                if case=='missing':spec['data']['series'][1]['values'][2]=None
                if case=='kind':spec['kind']='line'
                before=copy.deepcopy(d)
                with self.assertRaises(BindingError):apply_initial_bindings(d)
                self.assertEqual(d,before)

    def test_point_fill_refresh_failure_does_not_write(self):
        for case in ('color','missing','series','kind'):
            with self.subTest(case=case),tempfile.TemporaryDirectory() as td:
                d,s,b=self.color_fixture();src=Path(td)/'a.pptx';out=Path(td)/'b.pptx'
                if case=='kind':
                    cs=d['pages'][0]['components'][1]['spec'];cs['kind']='line';cs.pop('gap_width')
                build(d,src)
                if case=='color':b['value']='#NOPE00'
                if case=='series':b['target']['series']='absent'
                if case=='missing':change_xlsx_only(src,'C4',None)
                before=src.read_bytes();out.write_bytes(b'keep-existing')
                with self.assertRaises(BindingError):refresh_pptx(src,s,out)
                self.assertEqual(src.read_bytes(),before);self.assertEqual(out.read_bytes(),b'keep-existing')


class SafeRefreshTests(unittest.TestCase):
    def make(self,td):
        d,s=fixture();d['pages'].append({'id':'untouched','title':'other','background':'#FFFFFF','notes':'保留原备注','components':[]})
        s['bindings'].append({'id':'notes','property':'notes','target':{'page_id':'finance'},'template':'核查合计 {value:.1f}；单位保持','value':ref('sum')})
        p=Path(td)/'source.pptx';build(apply_initial_bindings(d),p);attach_bindings(p,s,d)
        change_xlsx_only(p,'C2',60)
        return p,s
    def test_real_edit_notes_copy_and_hashes(self):
        with tempfile.TemporaryDirectory() as td:
            p,s=self.make(td);raw=p.read_bytes();h=hashlib.sha256(raw).hexdigest()
            r=refresh_pptx(p,expected_source_sha256=h);out=Path(r['output']);prs=Presentation(out)
            self.assertEqual(shape(prs,'summary').text,'合计 352.0')
            self.assertIn('352.0',prs.slides[0].notes_slide.notes_text_frame.text)
            self.assertEqual(prs.slides[1].notes_slide.notes_text_frame.text,'保留原备注')
            self.assertEqual(shape(prs,'recurring-revenue').chart.series[1].values[0],60)
            self.assertEqual(p.read_bytes(),raw);self.assertEqual(r['source_sha256'],h)
            self.assertEqual(r['output_sha256'],hashlib.sha256(out.read_bytes()).hexdigest())
            self.assertTrue(r['requires_visual_review'])
    def test_stale_existing_and_review_reject(self):
        with tempfile.TemporaryDirectory() as td:
            p,s=self.make(td);out=Path(td)/'out.pptx';raw=p.read_bytes()
            with self.assertRaisesRegex(BindingError,'SHA256'):refresh_pptx(p,out=out,expected_source_sha256='0'*64)
            self.assertFalse(out.exists())
            out.write_bytes(b'keep')
            with self.assertRaisesRegex(BindingError,'exists'):refresh_pptx(p,out=out)
            self.assertEqual(out.read_bytes(),b'keep');out.unlink()
            s['review_checks']=[{'test':{'op':'gt','args':[ref('sum'),350]},'reason':'超过明确复核阈值'}]
            with self.assertRaisesRegex(BindingReviewRequired,'复核阈值'):refresh_pptx(p,s,out)
            self.assertFalse(out.exists());self.assertEqual(p.read_bytes(),raw)
    def test_notes_unknown_and_review_nonboolean_reject(self):
        with tempfile.TemporaryDirectory() as td:
            p,s=self.make(td);out=Path(td)/'out.pptx'
            s['bindings'][-1]['target']['page_id']='unknown'
            with self.assertRaisesRegex(BindingError,'exactly once'):refresh_pptx(p,s,out)
            s['bindings'].pop();s['review_checks']=[{'test':1,'reason':'numeric not predicate'}]
            with self.assertRaisesRegex(BindingError,'boolean'):refresh_pptx(p,s,out)
            self.assertFalse(out.exists())
    def test_commit_failure_cleans_temporary(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as td:
            p,s=self.make(td);raw=p.read_bytes();out=Path(td)/'out.pptx'
            with patch('chart_bindings.os.link',side_effect=OSError('injected')):
                with self.assertRaises(BindingError):refresh_pptx(p,out=out)
            self.assertFalse(out.exists());self.assertEqual(p.read_bytes(),raw)
            self.assertEqual(list(Path(td).glob('.out-*.pptx')),[])
    def test_source_changed_before_commit_rejects(self):
        from unittest.mock import patch
        import chart_bindings
        with tempfile.TemporaryDirectory() as td:
            p,s=self.make(td);out=Path(td)/'out.pptx';original=chart_bindings.Presentation
            def open_and_change(arg):
                result=original(arg)
                if isinstance(arg,str):p.write_bytes(p.read_bytes()+b'changed')
                return result
            with patch('chart_bindings.Presentation',side_effect=open_and_change):
                with self.assertRaisesRegex(BindingError,'unexpectedly changed'):refresh_pptx(p,out=out)
            self.assertFalse(out.exists());self.assertEqual(list(Path(td).glob('.out-*.pptx')),[])

if __name__=='__main__':unittest.main()
