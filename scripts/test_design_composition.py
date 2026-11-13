"""Role/contour expansion, geometry constraints and actual native-vector output."""
import copy
import json
import tempfile
import unittest
from pathlib import Path

from design_composition import expand_design, style_chart_ops, CONTOUR_ROLES


def sample(size=(1600,900)):
    return {'schema':'slide-master/v1','title':'Design grammar','size':list(size),
      'design':{'typography':{
          'claim':{'font':'Microsoft YaHei','size':64,'color':'#173E46','bold':True,'line_height':1.1},
          'body':{'font':'Aptos','size':28,'color':'#506A6D','line_height':1.4}}},
      'sources':{'s':{'state':'synthetic','description':'Synthetic composition test'}},
      'pages':[{'id':'p1','title':'Design roles','source_ids':['s'],
        'regions':{'copy':[80,80,900,600]},'components':[
        {'id':'text','type':'text_group','region':'copy','items':[
          {'id':'claim','role':'claim','text':'从信息关系\n安排阅读顺序','gap_after':24},
          {'id':'body','role':'body','text':'Numbers keep their scale.\nShapes keep their meaning.','style':{'color':'#246D77'}}]}]}]}


class DesignCompositionTests(unittest.TestCase):
    def test_roles_gaps_page_override_and_local_priority(self):
        deck=sample();deck['pages'][0]['design']={'typography':{'claim':{'size':60,'font':'STZhongsong'},'body':{'color':'#999999'}}}
        out=expand_design(deck);ops=out['pages'][0]['components'][0]['ops']
        self.assertEqual((ops[0]['size'],ops[0]['font'],ops[0]['bold']),(60,'STZhongsong',True))
        self.assertEqual(ops[1]['color'],'#246D77')
        self.assertEqual(ops[1]['y'],80+2*60*1.1+24)
        self.assertEqual(ops[0]['text_role'],'claim')
        self.assertEqual(out['design_expansion']['components'][0]['items'][1]['role'],'body')

    def test_no_mutation_and_idempotent_existing_deck(self):
        deck=sample();before=copy.deepcopy(deck);out=expand_design(deck)
        self.assertEqual(deck,before);self.assertEqual(expand_design(out),out)
        existing=sample();existing['pages'][0]['components']=[{'id':'old','type':'primitives','ops':[]}]
        self.assertEqual(expand_design(existing),existing)

    def test_explicit_text_overflow_fails_and_never_rewrites(self):
        for mutation,message in [
          (lambda d:d['pages'][0]['regions'].update(copy=[80,80,200,600]),'width'),
          (lambda d:d['pages'][0]['regions'].update(copy=[80,80,900,150]),'height'),
          (lambda d:d['pages'][0]['components'][0]['items'][0].update(gap_before=500),'height'),
        ]:
            d=sample();mutation(d);before=copy.deepcopy(d)
            with self.subTest(message=message),self.assertRaisesRegex(ValueError,message):expand_design(d)
            self.assertEqual(d,before)

    def test_nonstandard_canvas_and_role_change(self):
        d=sample((960,540));d['pages'][0]['regions']['copy']=[35,35,890,480]
        d['design']['typography']['claim'].update(size=46,font='Georgia',line_height=1.2)
        d['design']['typography']['body'].update(size=22,font='Arial')
        out=expand_design(d);ops=out['pages'][0]['components'][0]['ops']
        self.assertEqual((ops[0]['x'],ops[0]['font'],ops[1]['size']),(35,'Georgia',22))
        self.assertLessEqual(ops[-1]['y']+ops[-1]['h'],515)

    def test_all_contours_true_paths_and_in_region(self):
        d=sample();d['pages'][0]['components']=[]
        for i,kind in enumerate(CONTOUR_ROLES):
            role='sequence' if kind=='chevron' else 'emphasize' if kind=='ribbon' else 'group'
            spec={'kind':kind,'role':role,'purpose':'Group this comparison without encoding magnitude','color':'#246D77','width':2,'side':'right'}
            if kind=='chevron':spec['relationship']='Read step A, then step B; no causal claim'
            d['pages'][0]['components'].append({'id':kind,'type':'contour','box':[80+i*200,200,150,250],'spec':spec})
        out=expand_design(d)
        from engine import path_commands
        for comp,receipt in zip(out['pages'][0]['components'],out['design_expansion']['components']):
            op=comp['ops'][0];path_commands(op);x,y,w,h=receipt['box']
            for cmd in op['commands']:
                for j in range(1,len(cmd),2):
                    self.assertTrue(x<=cmd[j]<=x+w)
                    self.assertTrue(y<=cmd[j+1]<=y+h)
            self.assertFalse(receipt['quantity_encoding'])
        self.assertIn('C',[c[0] for c in out['pages'][0]['components'][0]['ops'][0]['commands']])
        self.assertIn('C',[c[0] for c in out['pages'][0]['components'][3]['ops'][0]['commands']])

    def test_semantics_bounds_and_invalid_values_fail(self):
        cases=[
          ({'kind':'chevron','role':'sequence','purpose':'Go next','color':'#246D77'},'relationship'),
          ({'kind':'brace','role':'sequence','purpose':'Bad','color':'#246D77'},'role'),
          ({'kind':'brace','role':'group','purpose':'Bad fill','color':'#246D77','fill':'#FFFFFF'},'unfilled'),
          ({'kind':'curved_panel','role':'group','purpose':'Group','color':'#246D77','bend':.8},'between'),
          ({'kind':'ribbon','role':'emphasize','color':'#246D77'},'purpose'),
        ]
        for spec,error in cases:
            d=sample();d['pages'][0]['components']=[{'id':'shape','type':'contour','box':[80,80,400,400],'spec':spec}]
            with self.subTest(spec=spec),self.assertRaisesRegex(ValueError,error):expand_design(d)
        d=sample();d['pages'][0]['regions']['copy']=[1000,80,900,600]
        with self.assertRaisesRegex(ValueError,'bounds'):expand_design(d)
        d=sample();d['design']['typography']['claim']['size']=float('nan')
        with self.assertRaisesRegex(ValueError,'finite'):expand_design(d)
        d=sample();d['pages'][0]['components'][0]['items'][0]['style']={'siz':20}
        with self.assertRaisesRegex(ValueError,'Unknown typography'):expand_design(d)

    def test_actual_native_export_and_svg_share_curve_geometry(self):
        from native_pptx import build
        from engine import compile_page
        from build import svg
        from pptx import Presentation
        from pptx.oxml.ns import qn
        d=sample();d['pages'][0]['components'].insert(0,{'id':'panel','type':'contour','box':[1040,80,400,700],
          'spec':{'kind':'curved_panel','role':'group','purpose':'Separate illustration region','color':'#E8BB64','width':0}})
        out=expand_design(d)
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'test.pptx';build(out,p);prs=Presentation(p)
            self.assertIsNotNone(prs.slides[0].shapes[0]._element.find('.//'+qn('a:cubicBezTo')))
            self.assertEqual(prs.slides[0].shapes[1].text,'从信息关系\n安排阅读顺序')
            self.assertIn('C ',svg(compile_page(out['pages'][0],out['size'])))
            prs.save(Path(td)/'reopen.pptx')
            self.assertEqual(len(Presentation(Path(td)/'reopen.pptx').slides[0].shapes),3)

    def test_multiple_contours_have_stable_unique_native_names(self):
        from native_pptx import build
        from pptx import Presentation
        d=sample();d['pages'][0]['components']=[
            {'id':name,'type':'contour','box':[x,80,250,300],'spec':{'kind':'bracket','role':'group','purpose':'Distinct group','color':'#246D77'}}
            for name,x in [('first-group',80),('second-group',500)]]
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'unique.pptx';build(d,p)
            self.assertEqual([s.name for s in Presentation(p).slides[0].shapes],['first-group-path','second-group-path'])

    def test_chart_typography_changes_only_semantic_text_style(self):
        from engine import _chart_ops
        spec={'kind':'waterfall','title':'Revenue bridge','size':[1100,470],
              'data':{'start':100,'changes':[{'name':'Expansion','value':20}], 'end':120}}
        ops=_chart_ops(spec,[30,40]);before=copy.deepcopy(ops)
        spec['typography']={'title':{'size':38,'font':'Georgia','bold':True},
                            'axis':{'size':21,'color':'#333333'},
                            'value':{'size':29,'bold':True},'label':{'size':23}}
        out=style_chart_ops(ops,spec)
        self.assertEqual(ops,before)
        styles={'title':38,'axis':21,'value':29,'label':23}
        found=set()
        for a,b in zip(before,out):
            if a['kind']!='text':self.assertEqual(a,b);continue
            self.assertEqual((a['x'],a['y'],a['w'],a['text']),(b['x'],b['y'],b['w'],b['text']))
            role=b.get('text_role')
            if role in styles:
                found.add(role);self.assertEqual(b['size'],styles[role]);self.assertGreaterEqual(b['h'],b['size']*1.4)
        self.assertEqual(found,set(styles))

    def test_chart_typography_stacked_ids_explicit_roles_and_legacy_exact(self):
        def text(i,**extra):return {'id':i,'kind':'text','text':'A\nB','x':10,'y':20,'w':90,'h':25,'size':12,'color':'#333333',**extra}
        ops=[text('seglab-0'),text('tot-0'),text('cat-0'),text('legend-0'),
             text('value-1',text_role='label'),text('chart-title',text_role='custom')]
        untouched=style_chart_ops(ops,{})
        self.assertEqual(untouched,ops);self.assertIsNot(untouched,ops)
        out=style_chart_ops(ops,{'typography':{'value':{'size':24},'label':{'size':22},'custom':{'font':'Georgia'}}})
        self.assertEqual([x['size'] for x in out],[24,24,22,22,22,12])
        self.assertEqual(out[-1]['font'],'Georgia');self.assertGreaterEqual(out[-1]['h'],12*1.4*2)
        self.assertEqual(out[0]['text_role'],'value')
        with self.assertRaisesRegex(ValueError,'Unknown chart typography'):
            style_chart_ops(ops,{'typography':{'value':{'fontsize':20}}})


if __name__=='__main__':unittest.main()
