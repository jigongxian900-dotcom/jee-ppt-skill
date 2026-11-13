import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace

from content_review import audit_copy, resolve_path


def deck(text='抽样20件，发现2件表面缺陷', refs=None):
    return {'schema':'slide-master/v1','size':[1600,900],
            'sources':{'quality':{'sample':20,'defects':2,'rate':.1,'scope':'仅本批抽样，不代表全批合格率。'},
                       'training':{'learners':48,'attendance':.875,'session':'急救培训','scope':'仅本次课程签到，不代表技能合格。'}},
            'pages':[{'id':'inspection','title':'抽样检查','source_ids':['quality'],
                      'components':[{'id':'copy','type':'primitives','ops':[{'id':'claim','kind':'text','text':text}]}],
                      'content_contract':{'claims':[{'object_id':'claim','text':text,
                       'evidence_refs':refs if refs is not None else [{'source_id':'quality','path':'sample'},{'source_id':'quality','path':'defects'}]}]}}]}


class ContentReviewTests(unittest.TestCase):
    def codes(self, report):return {f['code'] for f in report['findings']}

    def test_quality_domain_source_numbers_and_input_untouched(self):
        d=deck();before=copy.deepcopy(d);r=audit_copy(d)
        self.assertEqual(r['status'],'pass');self.assertEqual(r['checks']['numeric_tokens'],2)
        self.assertEqual(r['contract_status'],'checked');self.assertEqual(d,before)

    def test_training_domain_text_group_percentage_scale(self):
        text='48人报名，到课率87.5%'
        d=deck(text,[{'source_id':'training','path':'learners'},{'source_id':'training','path':'attendance','scale':100}])
        p=d['pages'][0];p['id']='workshop';p['components']=[{'id':'teaching-copy','type':'text_group','items':[{'id':'claim','role':'claim','text':text}]}]
        r=audit_copy(d);self.assertEqual(r['status'],'pass')
        self.assertEqual(r['checks']['claims'],1)

    def test_changed_number_fails(self):
        d=deck('抽样20件，发现3件表面缺陷');r=audit_copy(d)
        self.assertEqual(r['status'],'fail');self.assertIn('unsupported_claim_numbers',self.codes(r))
        self.assertIn('3',next(f['tokens'] for f in r['findings'] if f['code']=='unsupported_claim_numbers'))

    def test_claim_text_mutation_fails(self):
        d=deck();d['pages'][0]['components'][0]['ops'][0]['text']='抽样200件，发现2件表面缺陷'
        r=audit_copy(d);self.assertIn('claim_text_changed',self.codes(r))

    def test_broken_source_and_path_fail(self):
        for ref in [{'source_id':'missing','path':'sample'},{'source_id':'quality','path':'not_here'}]:
            with self.subTest(ref=ref):
                self.assertIn('broken_evidence_ref',self.codes(audit_copy(deck(refs=[ref]))))

    def test_quote_is_checked_at_referenced_paragraph(self):
        d=deck('仅本批抽样，不代表全批合格率。',[{'source_id':'quality','path':'scope','quote':'仅本批抽样'}])
        self.assertEqual(audit_copy(d)['status'],'pass')
        d['pages'][0]['content_contract']['claims'][0]['evidence_refs'][0]['quote']='全部合格'
        self.assertIn('quote_not_in_source',self.codes(audit_copy(d)))

    def test_visible_qualification_only_in_notes_fails(self):
        d=deck();p=d['pages'][0];p['notes']='仅本批抽样，不代表全批合格率。'
        p['content_contract']['protected_facts']=[{'text':'仅本批抽样','placement':'visible'}]
        self.assertIn('qualification_only_in_notes',self.codes(audit_copy(d)))
        p['components'][0]['ops'].append({'id':'scope','kind':'text','text':'仅本批抽样，不代表全批合格率。'})
        self.assertEqual(audit_copy(d)['status'],'pass')

    def test_missing_qualification_not_even_in_notes_fails(self):
        d=deck();d['pages'][0]['content_contract']['protected_facts']=[{'text':'仅本批抽样'}]
        self.assertIn('missing_visible_qualification',self.codes(audit_copy(d)))

    def test_uncertainty_and_professional_terms_not_removed_or_flagged(self):
        text='样本仅20件，结果可能受抽样波动影响；不能据此估计过程能力指数。'
        d=deck(text,[{'source_id':'quality','path':'sample'}]);before=copy.deepcopy(d)
        r=audit_copy(d);self.assertEqual(r['status'],'pass');self.assertEqual(d,before)

    def test_causal_claim_still_needs_reasoning_review(self):
        d=deck('缺陷导致2件报废',[{'source_id':'quality','path':'defects'}]);r=audit_copy(d)
        self.assertEqual(r['status'],'review');self.assertIn('reasoning_requires_review',self.codes(r))

    def test_no_contract_does_not_claim_grounding(self):
        d=deck();del d['pages'][0]['content_contract'];r=audit_copy(d)
        self.assertEqual(r['contract_status'],'not_requested');self.assertEqual(r['checks']['claims'],0)
        self.assertEqual(r['status'],'pass')

    def test_low_information_copy_is_located_and_not_rewritten(self):
        for text,code in [('按现有目标难以完成全年目标','circular_target'),('两案规模不同，差额不代表节省','obvious_scope_warning')]:
            d=deck(text);del d['pages'][0]['content_contract'];r=audit_copy(d)
            self.assertEqual(r['status'],'review');f=next(f for f in r['findings'] if f['code']==code)
            self.assertEqual(f['object_id'],'claim');self.assertEqual(d['pages'][0]['components'][0]['ops'][0]['text'],text)

    def test_number_check_opt_out_is_review_not_pass(self):
        d=deck('抽样20件，发现3件表面缺陷');d['pages'][0]['content_contract']['claims'][0]['check_numbers']=False
        self.assertEqual(audit_copy(d)['status'],'review')
        self.assertIn('manual_numeric_review',self.codes(audit_copy(d)))

    def test_json_pointer_dotted_indexes_and_escaping(self):
        src={'a/b':{'~key':[12.345]},'list':[{'count':7}], '':123}
        self.assertEqual(resolve_path(src,'/a~1b/~0key/0'),12.345)
        self.assertEqual(resolve_path(src,'list.0.count'),7)
        self.assertEqual(resolve_path(src,'/'),123)
        with self.assertRaises(ValueError):resolve_path(src,'list.-1.count')
        d=deck('缺陷率10.0%',[{'source_id':'quality','path':'rate','scale':100}])
        self.assertEqual(audit_copy(d)['status'],'pass')

    def bound_deck(self, template='累计{value:.1f}小时'):
        d=deck('累计38.5小时',[])
        d['pages'][0]['components'].append({'id':'time-chart','type':'chart','spec':{'kind':'column','data':{'categories':['接单','处理'],'series':[{'name':'用时','values':[12.5,26]}]}}})
        d['chart_bindings']={'schema':'slide-master/chart-bindings/v1','charts':{'timing':{'page_id':'inspection','chart_component_id':'time-chart'}},'bindings':[{'id':'sum-time','target':{'page_id':'inspection','shape_name':'claim'},'property':'text','template':template,'value':{'op':'sum','chart':'timing','series':'用时'}}]}
        from chart_bindings import apply_initial_bindings
        d=apply_initial_bindings(d)
        d['pages'][0]['content_contract']['claims'][0]['text']=d['pages'][0]['components'][0]['ops'][0]['text']
        return d

    def test_binding_support_is_recomputed_and_matches_visible_text(self):
        d=self.bound_deck();self.assertEqual(audit_copy(d)['status'],'pass')
        d['pages'][0]['components'][1]['spec']['data']['series'][0]['values'][0]=15
        self.assertIn('claim_without_evidence',self.codes(audit_copy(d)))

    def test_template_static_number_is_not_grounded_by_binding(self):
        d=self.bound_deck('2026年累计{value:.1f}小时')
        r=audit_copy(d);self.assertIn('unsupported_claim_numbers',self.codes(r))
        self.assertIn('2026',next(f['tokens'] for f in r['findings'] if f['code']=='unsupported_claim_numbers'))

    def test_literal_or_forged_receipt_is_not_evidence(self):
        d=self.bound_deck();d['chart_bindings']['bindings'][0]['value']=38.5
        self.assertIn('claim_without_evidence',self.codes(audit_copy(d)))
        del d['chart_bindings']
        self.assertIn('claim_without_evidence',self.codes(audit_copy(d)))

    def test_chart_condition_can_support_nonnumeric_claim(self):
        d=self.bound_deck();b=d['chart_bindings']['bindings'][0]
        b.pop('template');b['value']={'op':'if','test':{'op':'gt','args':[{'op':'sum','chart':'timing','series':'用时'},24]},'then':'处理超过一天','else':'处理未超过一天'}
        from chart_bindings import apply_initial_bindings
        d=apply_initial_bindings(d);d['pages'][0]['content_contract']['claims'][0]['text']='处理超过一天'
        self.assertEqual(audit_copy(d)['status'],'pass')

    def test_undeclared_causality_is_review_not_grounded_pass(self):
        d=deck('返工导致交付延迟');del d['pages'][0]['content_contract']
        r=audit_copy(d);self.assertEqual(r['status'],'review');self.assertIn('undeclared_reasoning',self.codes(r))

    def test_malformed_contract_lists_fail_in_report(self):
        d=deck();d['pages'][0]['content_contract']['claims']=None;d['pages'][0]['content_contract']['protected_facts']='scope'
        r=audit_copy(d);self.assertEqual(r['status'],'fail');self.assertIn('invalid_claims',self.codes(r));self.assertIn('invalid_protected_facts',self.codes(r))

    def test_support_objects_are_unique_visible_and_not_the_claim(self):
        d=deck();p=d['pages'][0]
        p['components'][0]['ops'].extend([{'id':'defect-count','kind':'text','text':'缺陷2件'}, {'id':'sample-count','kind':'text','text':'样本20件'}])
        p['content_contract']['claims'][0]['support_objects']=['copy--defect-count','sample-count']
        r=audit_copy(d);self.assertEqual(r['status'],'pass');self.assertEqual(r['checks']['support_objects'],2)
        self.assertTrue(any('不证明' in text for text in r['limitations']))

    def test_support_objects_missing_notes_empty_self_or_ambiguous_fail(self):
        for mode in ['missing','notes_only','empty','self','ambiguous','not_list']:
            with self.subTest(mode=mode):
                d=deck();p=d['pages'][0];claim=p['content_contract']['claims'][0]
                claim['support_objects']=['support']
                if mode=='notes_only':p['notes']='support: 抽样20件，发现2件表面缺陷'
                elif mode=='empty':p['components'][0]['ops'].append({'id':'support','kind':'text','text':'  \n '})
                elif mode=='self':claim['support_objects']=['copy--claim']
                elif mode=='ambiguous':
                    p['components'][0]['ops'].append({'id':'support','kind':'text','text':'样本20件'})
                    p['components'].append({'id':'other','type':'text_group','items':[{'id':'support','role':'body','text':'缺陷2件'}]})
                elif mode=='not_list':claim['support_objects']='support'
                r=audit_copy(d);self.assertEqual(r['status'],'fail')
                self.assertTrue(any(f['code'].startswith(('support_object','invalid_support')) for f in r['findings']))

    def test_cli_exit_status_and_report(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);p=root/'deck.json';out=root/'review.json';p.write_text(json.dumps(deck('抽样20件，发现3件表面缺陷')),encoding='utf8')
            cmd=[sys.executable,str(Path(__file__).with_name('content_review.py')),str(p),'--out',str(out)]
            result=subprocess.run(cmd,capture_output=True,text=True,encoding='utf8');self.assertEqual(result.returncode,1)
            self.assertEqual(json.loads(out.read_text())['status'],'fail')


class AnalysisTests(unittest.TestCase):
    def fixture(self, analysis, text='数值关系检查'):
        d=deck(text,[]);d['sources']['stats']={'a':24.35,'b':24.57,'n':635,'d':4633}
        d['pages'][0]['content_contract']['claims'][0]['analysis']=[analysis]
        return d
    def ref(self, path, **extra):return {'source_id':'stats','path':path,**extra}
    def compare(self, relation='gt'):
        return {'op':'compare','relation':relation,'left':self.ref('a'),'right':self.ref('b')}
    def ratio(self, value=13.7):
        return {'op':'ratio','numerator':self.ref('n',scope='same population and period'),
                'denominator':self.ref('d',scope='same population and period'),
                'value':value,'scale':100,'decimals':1,'tolerance':0}
    def status(self,d,wanted):
        r=audit_copy(d);self.assertEqual(r['status'],wanted,r);return r
    def test_reversed_comparison_detected_without_nlp(self):
        d=self.fixture(self.compare(),'24.35高于24.57');r=self.status(d,'fail')
        self.assertEqual(r['analysis_results'][0]['status'],'fail')
        self.assertEqual(r['analysis_results'][0]['code'],'analysis_compare')
        d['pages'][0]['content_contract']['claims'][0]['check_numbers']=False
        self.status(d,'fail')
    def test_all_comparisons_and_decimal_exactness(self):
        for op,wanted in [('gt','fail'),('lt','pass'),('eq','fail'),('gte','fail'),('lte','pass')]:
            with self.subTest(op=op):self.status(self.fixture(self.compare(op)),wanted)
        for op in ['eq','gte','lte']:
            a=self.compare(op);a['right']=self.ref('a');self.status(self.fixture(a),'pass')
    def test_ratio_detects_158_and_supports_computed_137(self):
        r=self.status(self.fixture(self.ratio(15.8),'比例15.8%'),'fail')
        self.assertEqual(r['analysis_results'][0]['displayed'],'13.7')
        r=self.status(self.fixture(self.ratio(),'比例13.7%'),'pass')
        self.assertEqual(r['analysis_results'][0]['status'],'pass')
    def test_scope_unknown_or_different_is_review_not_assertion(self):
        for mode in ['missing','different','blank']:
            a=self.ratio(15.8)
            if mode=='missing':del a['denominator']['scope']
            else:a['denominator']['scope']='other' if mode=='different' else ' '
            r=self.status(self.fixture(a,'比例15.8%'),'review')
            self.assertEqual(r['analysis_results'][0]['status'],'review')
            self.assertIn('analysis_numeric_review',{f['code'] for f in r['findings']})
    def test_compare_optional_scopes_are_checked(self):
        for scope in [None,'','other']:
            a=self.compare();a['left']['scope']='annual';a['right']['scope']=scope
            self.status(self.fixture(a),'review')
        a=self.compare();a['left']['scope']='annual';a['right']['scope']='annual'
        self.status(self.fixture(a),'fail')
    def test_explicit_unknown_scope_sentinels_review_in_both_operations(self):
        for scope in ['unknown',' UNKNOWN ','Unconfirmed','未知',' 待核 ']:
            with self.subTest(scope=scope):
                ratio=self.ratio(15.8)
                for key in ['numerator','denominator']:ratio[key]['scope']=scope
                r=self.status(self.fixture(ratio,'比例15.8%'),'review')
                self.assertEqual(r['analysis_results'][0]['code'],'analysis_scope_review')
                compare=self.compare()
                for key in ['left','right']:compare[key]['scope']=scope
                r=self.status(self.fixture(compare),'review')
                self.assertEqual(r['analysis_results'][0]['code'],'analysis_scope_review')
        a=self.ratio();a['numerator']['scope']=' Annual ';a['denominator']['scope']='annual'
        self.status(self.fixture(a),'pass')
        a=self.compare();a['left']['scope']='not unknown population';a['right']['scope']='not unknown population'
        self.status(self.fixture(a),'fail')  # No natural-language sentinel guessing.

    def test_explicit_parameters_and_types_fail_closed(self):
        for key in ['scale','decimals','tolerance','value']:
            a=self.ratio();del a[key];self.status(self.fixture(a),'fail')
        for key,values in [('scale',[0,-1,True,float('inf'),[],{}]),('decimals',[-1,13,True,1.1]),
                           ('tolerance',[-1,True,float('nan'),float('inf'),[]]),('value',[True,float('nan'),[],{},'13.7'])]:
            for value in values:
                with self.subTest(key=key,value=value):
                    a=self.ratio();a[key]=value;self.status(self.fixture(a),'fail')
    def test_invalid_source_scalar_reference_and_zero_denominator(self):
        for val in [True,None,float('nan'),float('inf'),[],[635],{},'635']:
            d=self.fixture(self.ratio());d['sources']['stats']['n']=val;self.status(d,'fail')
        d=self.fixture(self.ratio());d['sources']['stats']['d']=0;self.status(d,'fail')
        for ref in [None,[],{'source_id':'missing','path':'a'},self.ref('bad'),{'source_id':'stats'},self.ref('a.b')]:
            a=self.compare();a['left']=ref;self.status(self.fixture(a),'fail')
    def test_unknown_operations_and_analysis_containers_fail(self):
        for a in [None,[],{}, {'op':'eval'}, {'op':'compare','relation':'ne'}]:self.status(self.fixture(a),'fail')
        d=self.fixture(self.ratio());d['pages'][0]['content_contract']['claims'][0]['analysis']={};self.status(d,'fail')
    def test_claim_must_be_unique_visible_and_match_declared_text(self):
        for mode in ['hidden','ambiguous','changed','missing']:
            d=self.fixture(self.ratio());p=d['pages'][0]
            if mode=='hidden':p['components'][0]['ops'][0]['opacity']=0
            elif mode=='ambiguous':p['components'][0]['ops'].append(copy.deepcopy(p['components'][0]['ops'][0]))
            elif mode=='changed':p['components'][0]['ops'][0]['text']='changed'
            else:p['components'][0]['ops']=[]
            r=self.status(d,'fail');self.assertEqual(r['analysis_results'],[])
    def test_tolerance_decimal_rounding_and_precision(self):
        a=self.ratio(13.8);a['tolerance']=.1
        r=self.status(self.fixture(a),'review');self.assertEqual(r['analysis_results'][0]['status'],'review')
        a['tolerance']=.09;self.status(self.fixture(a),'fail')
        a=self.ratio(2.68);a['scale']=1;a['decimals']=2
        d=self.fixture(a,'比例2.68');d['sources']['stats'].update(n=2.675,d=1);self.status(d,'pass')
        a=self.ratio(13.71);self.status(self.fixture(a),'fail')
    def test_tolerance_nearby_display_is_review_not_verified_or_unsupported(self):
        for value,tolerance,wanted in [(33.4,.1,'review'),(33.4,0,'fail'),(33.3,.1,'pass')]:
            with self.subTest(value=value,tolerance=tolerance):
                a=self.ratio(value);a['tolerance']=tolerance
                d=self.fixture(a,'比例'+str(value)+'%');d['sources']['stats'].update(n=1,d=3)
                r=self.status(d,wanted);self.assertEqual(r['analysis_results'][0]['status'],wanted)
                if wanted=='review':
                    codes={f['code'] for f in r['findings']}
                    self.assertIn('analysis_tolerance_review',codes)
                    self.assertIn('analysis_numeric_review',codes)
                    self.assertNotIn('unsupported_claim_numbers',codes)

    def test_semantics_are_not_inferred_and_input_unchanged(self):
        d=self.fixture(self.compare('lt'),'这句话并未表达比较关系');before=copy.deepcopy(d)
        r=self.status(d,'pass');self.assertEqual(d,before)
        self.assertTrue(any('未自动绑定文案语义' in x for x in r['limitations']))
    def test_unrelated_numbers_not_excused_by_scope_review(self):
        a=self.ratio(15.8);a['denominator'].pop('scope')
        r=self.status(self.fixture(a,'比例15.8%，新增999项'),'fail')
        self.assertIn('999',next(f['tokens'] for f in r['findings'] if f['code']=='unsupported_claim_numbers'))

if __name__=='__main__':unittest.main()
