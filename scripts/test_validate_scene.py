import copy, json, unittest
from pathlib import Path
from validate_scene import validate
FIXTURE = Path(__file__).resolve().parents[1] / 'examples' / 'scene-v1-example.json'
class SceneValidationTests(unittest.TestCase):
    def setUp(self): self.deck=json.loads(FIXTURE.read_text(encoding='utf-8-sig'))
    def test_valid_fixture(self): self.assertEqual(validate(self.deck), [])
    def test_single_character_source_id_is_valid(self):
        d=copy.deepcopy(self.deck);src=d['sources'].pop('budget-data');d['sources']['s']=src
        for page in d['pages']:
            page['source_refs']=['s' if x=='budget-data' else x for x in page['source_refs']]
            for obj in page['objects']:
                obj['data_refs']=['s' if x=='budget-data' else x for x in obj.get('data_refs',[])]
                obj['depends_on']=['s' if x=='budget-data' else x for x in obj.get('depends_on',[])]
        self.assertEqual(validate(d),[])
    def test_duplicate_page_id(self):
        d=copy.deepcopy(self.deck); d['pages'].append(copy.deepcopy(d['pages'][0])); self.assertTrue(any('duplicate page_id' in x for x in validate(d)))
    def test_duplicate_object_id(self):
        d=copy.deepcopy(self.deck); d['pages'][0]['objects'][1]['object_id']='option-a-cost'; self.assertTrue(any('duplicate object_id' in x for x in validate(d)))
    def test_unknown_source(self):
        d=copy.deepcopy(self.deck); d['pages'][0]['source_refs']=['missing']; self.assertTrue(any('unknown source_ref' in x for x in validate(d)))
    def test_unknown_dependency(self):
        d=copy.deepcopy(self.deck); d['pages'][0]['objects'][0]['depends_on']=['missing']; self.assertTrue(any('unresolved dependency' in x for x in validate(d)))
    def test_dependency_cycle(self):
        d=copy.deepcopy(self.deck); d['pages'][0]['objects'][0]['depends_on']=['decision-claim']; self.assertTrue(any('dependency cycle' in x for x in validate(d)))
    def test_editability_is_explicit(self):
        d=copy.deepcopy(self.deck); d['pages'][0]['objects'][0]['editability'].pop('data'); self.assertTrue(any('four booleans' in x for x in validate(d)))
    def test_captured_signature_requires_render(self):
        d=copy.deepcopy(self.deck); d['signature_move']['proof'][0]['status']='captured'; d['signature_move']['proof'][0].pop('render_ref'); self.assertTrue(any('captured proof requires render_ref' in x for x in validate(d)))
if __name__=='__main__': unittest.main()


