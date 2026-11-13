import copy
import unittest
from visual_variants import apply_variant, verify_variant, content_projection, digest

class VisualVariantTests(unittest.TestCase):
    def setUp(self):
        self.deck = {'schema':'slide-master/v1','title':'Test','size':[1600,900],
                     'sources':{'demo':{'state':'synthetic','values':[10,20]}},
                     'pages':[{'id':'p1','title':'Same claim','source_ids':['demo'],'background':'@surface',
                        'components':[{'id':'chart','type':'primitives','ops':[
                            {'id':'label','kind':'text','text':'20 yuan','style_role':'body','x':10,'y':10,'w':200,'h':30,'size':20,'color':'@primary'},
                            {'id':'bar','kind':'rect','semantic_role':'quantity','data_ref':'demo.values.1','x':10,'y':60,'w':100,'h':20,'color':'@primary'}]}]}]}
        self.theme = {'id':'red','tokens':{'surface':'#FFFFFF','primary':'#E60012'},'text_roles':{'body':{'font':'Microsoft YaHei'}}}
        self.layout = {'p1':{'chart':{'x':100,'y':150,'sx':2,'sy':1}}}
    def test_semantics_unchanged(self):
        out,r=apply_variant(self.deck,self.theme,self.layout)
        self.assertEqual(content_projection(out),content_projection(self.deck))
        self.assertEqual(r['content_sha256'],r['output_content_sha256'])
    def test_input_not_mutated(self):
        before=digest(self.deck); apply_variant(self.deck,self.theme,self.layout)
        self.assertEqual(before,digest(self.deck))
    def test_geometry_moves_as_one_group(self):
        out,_=apply_variant(self.deck,self.theme,self.layout)
        o=out['pages'][0]['components'][0]['ops'][1]
        self.assertEqual((o['x'],o['y'],o['w'],o['h']),(120,210,200,20))
    def test_second_style_keeps_content(self):
        other=copy.deepcopy(self.theme);other['tokens']['primary']='#8A1832'
        a,_=apply_variant(self.deck,self.theme,self.layout)
        b,_=apply_variant(self.deck,other,{'p1':{'chart':{'x':300,'y':50}}})
        self.assertNotEqual(digest(a),digest(b))
        self.assertEqual(content_projection(a),content_projection(b))
    def test_negative_scale_rejected(self):
        with self.assertRaises(ValueError):apply_variant(self.deck,self.theme,{'p1':{'chart':{'sx':-1}}})
    def test_nonfinite_scale_rejected(self):
        with self.assertRaises(ValueError):apply_variant(self.deck,self.theme,{'p1':{'chart':{'sy':float('nan')}}})
    def test_unknown_component_rejected(self):
        with self.assertRaises(ValueError):apply_variant(self.deck,self.theme,{'p1':{'missing':{}}})
    def test_unknown_token_rejected(self):
        theme=copy.deepcopy(self.theme);del theme['tokens']['primary']
        with self.assertRaises(ValueError):apply_variant(self.deck,theme,self.layout)
    def test_theme_cannot_change_text(self):
        theme=copy.deepcopy(self.theme);theme['text_roles']['body']['text']='fabricated'
        with self.assertRaises(ValueError):apply_variant(self.deck,theme,self.layout)
    def test_layout_cannot_override_marks(self):
        with self.assertRaises(ValueError):apply_variant(self.deck,self.theme,{'p1':{'chart':{'ops':[]}}})
    def test_actual_output_content_tamper_detected(self):
        out,_=apply_variant(self.deck,self.theme,self.layout)
        out['pages'][0]['components'][0]['ops'][0]['text']='200 yuan'
        with self.assertRaises(ValueError):verify_variant(self.deck,out,self.theme,self.layout)
    def test_actual_output_geometry_tamper_detected(self):
        out,_=apply_variant(self.deck,self.theme,self.layout)
        out['pages'][0]['components'][0]['ops'][1]['w']+=1
        with self.assertRaises(ValueError):verify_variant(self.deck,out,self.theme,self.layout)
    def test_omitted_evidence_detected(self):
        out,_=apply_variant(self.deck,self.theme,self.layout)
        out['pages'][0]['components'][0]['ops'].pop()
        with self.assertRaises(ValueError):verify_variant(self.deck,out,self.theme,self.layout)

if __name__=='__main__':unittest.main(verbosity=2)
