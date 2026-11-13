import copy,json,tempfile,unittest
from pathlib import Path
from PIL import Image,ImageDraw
from palette import color_profile,choose
from color_contract import contrast_ratio,hsv,audit_color,analyze_render

def deck(profile='wine',fg='#1A1A1A'):
 p=color_profile(profile)
 return {'schema':'slide-master/v1','title':'color example','size':[1000,600],'sources':{'s':{'state':'synthetic','description':'color test'}},'color_contract':{'profile':profile},'pages':[{'id':'one','title':'example','source_ids':['s'],'background':p['BG'],'components':[{'id':'copy','type':'primitives','ops':[{'id':'body','kind':'text','text':'正文易读','x':50,'y':60,'w':700,'h':100,'size':28,'color':fg,'text_role':'body'}]}]}]}

class ColorContractTests(unittest.TestCase):
 def test_wcag_contrast_and_no_rounding(self):
  self.assertAlmostEqual(contrast_ratio('#000000','#FFFFFF'),21)
  d=deck();d['pages'][0]['background']='#FFFFFF';d['pages'][0]['components'][0]['ops'][0]['color']='#777777';r=audit_color(d)
  self.assertEqual(r['status'],'fail');self.assertLess(r['pages'][0]['text_checks'][0]['minimum_contrast'],4.5)
 def test_three_red_profiles_background_body_and_copy_isolation(self):
  for name,primary,bg in [('crimson','#C1122F','#FDF2F4'),('wine','#6E1C2E','#F5EDEF'),('brick','#A63A2E','#FCF2ED')]:
   p=color_profile(name);self.assertEqual(p['DATA'],primary);self.assertEqual(p['BG'],bg);self.assertLessEqual(hsv(bg)['saturation'],.15);self.assertGreaterEqual(hsv(bg)['value'],.92)
   self.assertEqual(audit_color(deck(name))['status'],'pass');p['RAMP'][0]='#FFFFFF';self.assertNotEqual(color_profile(name)['RAMP'][0],'#FFFFFF')
  self.assertEqual(choose('ordinal')['name'],'porcelain');self.assertEqual(choose('categorical',8)['name'],'mono')
 def test_optional_gold_is_not_body_text(self):
  self.assertEqual(audit_color(deck())['status'],'pass')
  r=audit_color(deck(fg=color_profile('wine')['ACCENT']));self.assertEqual(r['status'],'fail');self.assertTrue(any(f['code']=='low_text_contrast' for f in r['findings']))
 def test_no_contract_does_not_recolor_or_invent_audit(self):
  d=deck();d.pop('color_contract');d['pages'][0]['components'][0]['ops'][0]['color']='rgba(0,0,0,.5)';before=copy.deepcopy(d)
  self.assertEqual(audit_color(d)['status'],'not_requested');self.assertEqual(d,before)
 def test_invalid_hex_and_explicit_background_errors_fail(self):
  d=deck(fg='#NOPE00');self.assertEqual(audit_color(d)['status'],'fail')
  d=deck();d['pages'][0]['components'][0]['ops'][0]['contrast_background']=[];self.assertEqual(audit_color(d)['status'],'fail')
  d=deck();d['color_contract']['body_min_contrast']=1;self.assertEqual(audit_color(d)['status'],'fail')
 def test_dark_rhythm_and_context_are_reviews_not_global_bans(self):
  d=deck();p=color_profile('wine');d['pages'][0].update(background=p['DARK_BG'],color_contract={'mode':'dark','page_role':'cover'});d['pages'][0]['components'][0]['ops'][0]['color']=p['ON_DARK']
  for id in ['two','three']:
   page=copy.deepcopy(deck()['pages'][0]);page['id']=id;d['pages'].append(page)
  self.assertEqual(audit_color(d)['status'],'pass')
  d['pages'][1]=copy.deepcopy(d['pages'][0]);d['pages'][1]['id']='two';d['pages'][1]['color_contract']['page_role']='body';r=audit_color(d)
  self.assertEqual(r['status'],'review');self.assertTrue({'dark_page_role','dark_page_rhythm'}<=set(f['code'] for f in r['findings']))
 def test_red_blue_exception_and_data_colors_remain_valid(self):
  d=deck('red_blue_editorial');d['pages'][0]['components'][0]['ops'] += [
   {'id':'red','kind':'rect','x':50,'y':250,'w':200,'h':200,'color':'#C9141E'},
   {'id':'blue','kind':'rect','x':300,'y':250,'w':200,'h':200,'color':'#0D47A1'}]
  self.assertEqual(audit_color(d)['status'],'pass')
  d['color_contract']['profile']='wine';d['pages'][0]['background']=color_profile('wine')['BG'];self.assertEqual(audit_color(d)['status'],'review')
  for o in d['pages'][0]['components'][0]['ops'][1:]:o['color_role']='data'
  self.assertEqual(audit_color(d)['status'],'pass')
 def test_image_contrast_unknown_and_declared_background_separated(self):
  d=deck(fg='#FFFFFF');d['pages'][0]['components'].insert(0,{'id':'photo','type':'image','path':'not-opened-by-source-audit.png','x':0,'y':0,'w':1000,'h':600})
  r=audit_color(d);self.assertEqual(r['status'],'review');self.assertTrue(any(f['code']=='unverified_image_text_contrast' for f in r['findings']))
  d['pages'][0]['components'][1]['ops'][0]['contrast_background']='#000000';r=audit_color(d);self.assertEqual(r['status'],'pass');self.assertIn('explicit',r['pages'][0]['text_checks'][0]['background_basis'])
 def test_flat_panel_contrast_and_accent_placements(self):
  d=deck(fg='#FFFFFF');d['pages'][0]['components'][0]['ops'].insert(0,{'id':'panel','kind':'rect','x':30,'y':30,'w':800,'h':200,'color':'#6E1C2E'})
  self.assertEqual(audit_color(d)['status'],'pass');d['color_contract']['accent_regions']=[[i*20,300,10,10] for i in range(4)];self.assertEqual(audit_color(d)['status'],'review')
 def test_page_text_background_mapping_supports_expanded_text_groups(self):
  d=deck(fg='#FFFFFF');d['color_contract']['text_backgrounds']={'body':'#6E1C2E'}
  r=audit_color(d);self.assertEqual(r['status'],'pass');self.assertIn('explicit',r['pages'][0]['text_checks'][0]['background_basis'])
 def test_render_estimate_has_coverage_and_never_claims_exact_area(self):
  p=color_profile('wine')
  with tempfile.TemporaryDirectory() as td:
   f=Path(td)/'flat.png';im=Image.new('RGB',(1000,600),p['BG']);dr=ImageDraw.Draw(im);dr.rectangle([0,0,199,599],fill=p['DATA']);dr.rectangle([200,0,319,599],fill=p['ACCENT']);im.save(f)
   r=analyze_render(f,'wine',tolerance=5);self.assertAlmostEqual(r['fractions']['accent'],.12,delta=.01);self.assertGreater(r['classified_coverage'],.99);self.assertEqual(r['status'],'review');self.assertIn('estimate',r['precision'])
 def test_unclassified_image_does_not_get_a_complete_budget(self):
  with tempfile.TemporaryDirectory() as td:
   f=Path(td)/'other.png';Image.new('RGB',(100,100),'#00FF00').save(f);r=analyze_render(f,'wine')
   self.assertEqual(r['status'],'review');self.assertEqual(r['classified_coverage'],0);self.assertTrue(any('coverage' in s for s in r['warnings']))
 def test_opt_in_audit_is_non_mutating_even_when_failing(self):
  d=deck(fg='#A58755');before=copy.deepcopy(d);self.assertEqual(audit_color(d)['status'],'fail');self.assertEqual(d,before)

 def test_custom_semantic_colors_need_no_named_palette(self):
  for bg,fg,data in [('#FFFFFF','#172D28','#176B50'),('#F6F0FF','#302142','#7544C7'),('#101522','#FFFFFF','#27CAD1')]:
   d=deck();d['color_contract']={'colors':{'BG':bg,'TXT':fg,'DATA':data}};d['pages'][0]['background']=bg;d['pages'][0]['components'][0]['ops'][0]['color']=fg
   before=copy.deepcopy(d);r=audit_color(d);self.assertEqual(r['status'],'pass');self.assertEqual(r['pages'][0]['profile'],'custom-semantic');self.assertEqual(d,before)
 def test_custom_palette_does_not_inherit_example_hue_or_dark_ratio_limits(self):
  d=deck();d['color_contract']={'colors':{'BG':'#101522','TXT':'#FFFFFF'},'mode':'dark'};d['pages'][0]['background']='#101522';ops=d['pages'][0]['components'][0]['ops'];ops[0]['color']='#FFFFFF'
  ops.extend({'id':'color-'+str(i),'kind':'rect','x':i*100,'y':300,'w':60,'h':100,'color':c} for i,c in enumerate(['#E81B35','#007BFF','#00A966','#8E3DEF']))
  self.assertEqual(audit_color(d)['status'],'pass')
 def test_custom_palette_still_checks_contrast_and_invalid_contract(self):
  d=deck();d['color_contract']={'colors':{'BG':'#FFFFFF','TXT':'#FFFFFF'}};d['pages'][0]['background']='#FFFFFF';d['pages'][0]['components'][0]['ops'][0]['color']='#FFFFFF';self.assertEqual(audit_color(d)['status'],'fail')
  d['color_contract']={'colors':{'BG':'#FFFFFF'}};self.assertEqual(audit_color(d)['status'],'fail')
  d['color_contract']={'profile':'wine','colors':{'BG':'#FFFFFF','TXT':'#111111'}};self.assertEqual(audit_color(d)['status'],'fail')

if __name__=='__main__':unittest.main()
