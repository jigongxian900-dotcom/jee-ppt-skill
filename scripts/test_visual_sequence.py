import unittest
from jee_visual_preflight import check_signatures, inspect, sequence_clause
from test_jee_visual_preflight import fake


def briefs():
    all = []
    for i, family in enumerate(('hero_statement','detail_read','decision_surface'), 1):
        b, r = fake()
        b.update(id=f'p{i}', takeaway=f'claim{i}', visual_route='whole_slide_v1',
                 style='统一场景', visual_composition={'focal_point':f'mark{i}', 'alignment':'留齐线', 'layers':'主体再标签', 'lettering':'紧凑正体'})
        c = b['jee_visual_preflight']
        c['visual_signature'] = {'id':'marker','invariant':'图内半环与同一条读数轴',
            'appearance':f'半环位置{i}', 'visual_job':f'证据{i}', 'layout_family':family}
        c['camera'] += str(i)
        all.append((b,r))
    return all


class ActualSequenceContract(unittest.TestCase):
    def test_visible_relation_reaches_signed_prompt_only(self):
        from jee_visual_preflight import clause
        page = briefs()[0][0]
        self.assertIn('遮住结论仍能读出关系', clause(page))
        del page['jee_visual_preflight']['visual_signature']
        self.assertNotIn('遮住结论仍能读出关系', clause(page))

    def test_detects_same_layout_even_with_different_camera_and_boxes(self):
        pairs = briefs()
        b = [p[0] for p in pairs]
        self.assertTrue(check_signatures(b))
        self.assertIn('连续构图', sequence_clause(b,b[1]))
        b[1]['jee_visual_preflight']['regions'][0]['box'] = [.11,.5,.3,.3]
        b[1]['jee_visual_preflight']['visual_signature']['layout_family'] = 'hero_statement'
        with self.assertRaisesRegex(ValueError,'reused the same layout family'):
            check_signatures(b)

    def test_one_missing_or_changed_invariant_fails(self):
        b=[p[0] for p in briefs()]
        b[-1]['jee_visual_preflight']['visual_signature']['invariant']='只有颜色相同'
        with self.assertRaisesRegex(ValueError,'changed its locked'):
            check_signatures(b)
        del b[-1]['jee_visual_preflight']['visual_signature']
        with self.assertRaisesRegex(ValueError,'complete series'):
            check_signatures(b)

    def test_matched_comparison_permitted_not_repeated_hero(self):
        b=[p[0] for p in briefs()]
        for q in b[:2]:
            v=q['jee_visual_preflight']['visual_signature'];v['layout_family']='comparison_grid'
            v['comparison_repeat']={'group':'两个可比期','shared_feature':'表的列与区域相同且共尺'}
        self.assertTrue(check_signatures(b))
        b[1]['jee_visual_preflight']['visual_signature']['comparison_repeat']['shared_feature']='仅颜色'
        with self.assertRaisesRegex(ValueError,'comparison justification'):
            check_signatures(b)

    def test_prompt_and_observed_anchor(self):
        from compile_slide_prompt import compile_prompt
        b,r=briefs()[0]
        b.update(scene='培训的两期记录',reading='先时间，再结论', on_slide=['先核实到期时点'])
        self.assertIn('图内半环与同一条读数轴', compile_prompt(b))
        with self.assertRaisesRegex(ValueError,'observed invariant'):
            inspect(b,r)
        r['jee_visual_regions']['visual_signature']={'id':'marker','layout_family':'hero_statement',
            'observed_feature':'主轴左端保留半环','observed_reading':'先主体，再主张',
            'anchor_box':[.1,.12,.2,.22]}
        inspect(b,r)
