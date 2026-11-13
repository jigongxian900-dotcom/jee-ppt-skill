import json,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from build import build
from self_evolution import EvolutionError

def deck():
 return {'schema':'slide-master/v1','title':'fixture','size':[1600,900],'sources':{'s':{'state':'synthetic','description':'fixture','secret':'PRIVATE_BODY_SHOULD_NOT_ENTER_OBSERVATION'}},'pages':[{'id':'page-one','title':'hello','source_ids':['s'],'components':[{'id':'t','type':'primitives','ops':[{'id':'t','kind':'text','text':'Hello','x':80,'y':80,'w':1000,'h':100,'size':40,'color':'#1A1A1A'}]}]}]}
class BuildLearningTests(unittest.TestCase):
 def run_build(self,td,d):
  p=Path(td)/'in.json';p.write_text(json.dumps(d),encoding='utf8');out=Path(td)/'out';build(p,out);return out
 def test_emits_suggestions_and_content_free_observation(self):
  with tempfile.TemporaryDirectory() as td,patch('self_evolution.recommendations',return_value={'status':'ok','recommendations':[]}):
   out=self.run_build(td,deck());self.assertTrue((out/'learning-suggestions.json').is_file());obs=(out/'evolution-observation.json').read_text(encoding='utf8');self.assertNotIn('PRIVATE_BODY_SHOULD_NOT_ENTER_OBSERVATION',obs);self.assertNotIn('Hello',obs)
 def test_unavailable_learning_is_explicit_and_does_not_corrupt_build(self):
  with tempfile.TemporaryDirectory() as td,patch('self_evolution.recommendations',side_effect=EvolutionError('event chain damaged')):
   out=self.run_build(td,deck());r=json.loads((out/'learning-suggestions.json').read_text(encoding='utf8'));self.assertEqual(r['status'],'review_required');self.assertEqual(r['recommendations'],[]);self.assertTrue((out/'index.html').is_file())
 def test_color_failure_stops_build(self):
  d=deck();d['color_contract']={'profile':'wine'};d['pages'][0]['background']='#F5EDEF';d['pages'][0]['components'][0]['ops'][0]['color']='#F5EDEF'
  with tempfile.TemporaryDirectory() as td:
   with self.assertRaisesRegex(ValueError,'Color contract failed'):self.run_build(td,d)
if __name__=='__main__':unittest.main(verbosity=2)
