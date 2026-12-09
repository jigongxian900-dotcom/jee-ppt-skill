import json,tempfile,unittest
from pathlib import Path
from PIL import Image
from compile_slide_prompt import compile_prompt
from test_compile_slide_prompt import CompileSlidePromptTest
from test_workflow_gate import WorkflowGateTests
from workflow_gate import validate
from whole_slide_gate import sha,validate_production_source
from produce import produce
D='deadbeef'*8
class WholeSlideCandidateTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        w=WorkflowGateTests().base()
        self.w=w
        w['visual_route']='whole_slide_v1'
        w['pages']=[]
        roles=w['design']['calibration']['sample_types']
        w['design']['calibration']['samples_by_role']={role:f'P{i+1}' for i,role in enumerate(roles)}
        for i,role in enumerate(roles):
            page=f'P{i+1}'
            f=self.root/f'{page}.png'
            Image.new('RGB',(1600,900),(i*30,10,9)).save(f)
            h=sha(f)
            w['pages'].append(dict(slide_id=page,content_sha256=D,design_version='d1',visual_family_id='family-a',
                density=5 if role=='dense-high' else 2,page_role='data' if role=='dense-high' else 'story',
                evidence_sha256=D if role=='dense-high' else None,
                composition=dict.fromkeys(['focal_point','alignment','layers','lettering'],'specific decision'),
                selected_visual=dict(kind='whole_slide',path=f.name,sha256=h,approved=dict(by='Owner',
                    record_id=f'test-{page}',image_sha256=h,content_sha256=D,design_version='d1',
                    evidence_sha256=D if role=='dense-high' else None))))
        self.dense=next(p for p in w['pages'] if p['density']==5)
        self.dense['axis_min_expected']=0
        selected=self.dense['selected_visual']
        selected['plot_check']={'image_sha256':selected['sha256'],'evidence_sha256':D,'axis_min_observed':0,'samples':[
            {'mark':'positive','value':25,'reference_value':100,'measured':50,'reference_measured':200},
            {'mark':'negative','value':-50,'reference_value':100,'measured':-100,'reference_measured':200}]}
    def test_truncated_y_axis_blocks_approved_visual(self):
        self.dense['selected_visual']['plot_check']['axis_min_observed']=30000
        self.assertIn('data_plot_not_verified',[e['code'] for e in self.errors()])
    def test_wrong_pillar_proportion_blocks_approved_visual(self):
        self.dense['selected_visual']['plot_check']['samples'][0]['measured']=64
        self.assertIn('data_plot_not_verified',[e['code'] for e in self.errors()])

    def errors(self): return validate(self.w,'production',self.root)['errors']
    def test_bound_receipts_pass(self): self.assertFalse(self.errors())
    def test_six_roles_still_fail_without_real_dense_image(self):
        (self.root/self.dense['selected_visual']['path']).unlink()
        self.assertEqual([(e['code'],e['scope']) for e in self.errors()],[('selected_visual_invalid_or_missing',self.dense['slide_id'])])
    def test_same_file_name_new_pixels_only_invalidates_that_page(self):
        Image.new('RGB',(1600,900),(1,2,3)).save(self.root/self.dense['selected_visual']['path'])
        self.assertEqual([(e['code'],e['scope']) for e in self.errors()],[('data_plot_not_verified',self.dense['slide_id']),('selected_visual_needs_review',self.dense['slide_id'])])
    def test_dense_label_cannot_replace_highest_pressure(self):
        self.dense['density']=3
        self.w['pages'][0]['density']=5
        self.assertIn('calibration_not_highest_density',[e['code'] for e in self.errors()])
    def test_data_change_invalidates_selected_visual_receipt(self):
        self.dense['evidence_sha256']='a'*64
        self.assertIn('selected_visual_needs_review',[e['code'] for e in self.errors()])
    def test_producer_refuses_unregistered_route_before_output(self):
        src=self.root/'source.json'; src.write_text(json.dumps({'visual_route':'whole_slide_v1'}))
        out=self.root/'out'
        with self.assertRaisesRegex(ValueError,'registered manifest'): produce(src,out)
        self.assertFalse(out.exists())
    def test_unchanged_compiler_can_be_used_for_legacy_brief(self):
        t=CompileSlidePromptTest(); t.setUp(); self.assertTrue(compile_prompt(t.brief))
        t.brief['visual_route']='whole_slide_v1'
        with self.assertRaisesRegex(ValueError,'visual_composition'): compile_prompt(t.brief)
    def test_source_binding_detects_same_name_different_data(self):
        src=self.root/'source.json'; src.write_text(json.dumps({'pages':[{'id':p['slide_id']} for p in self.w['pages']]}))
        self.w['production_source_sha256']=sha(src)
        man=self.root/'project.json';man.write_text(json.dumps(self.w))
        self.assertTrue(validate_production_source(src,man))
        src.write_text(src.read_text()+' ')
        with self.assertRaisesRegex(ValueError,'source changed'): validate_production_source(src,man)
    def test_valid_hash_non_image_cannot_be_approved(self):
        f=self.root/self.dense['selected_visual']['path'];f.write_bytes(b'wrong format')
        self.dense['selected_visual']['sha256']=sha(f)
        self.dense['selected_visual']['approved']['image_sha256']=sha(f)
        self.assertIn('selected_visual_invalid_or_missing',[e['code'] for e in self.errors()])
