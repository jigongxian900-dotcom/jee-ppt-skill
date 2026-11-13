import unittest
from pathlib import Path
from text_layout import measure,wrap,layout,font_file

class FontLayoutTests(unittest.TestCase):
 def setUp(self):
  if not Path('C:/Windows/Fonts/msyh.ttc').is_file():self.skipTest('Windows sample font unavailable')
 def test_proportional_glyph_width_is_measured(self):self.assertGreater(measure('WWWW',30),measure('iiii',30)*2)
 def test_wrapping_preserves_words_numbers_units(self):
  lines=wrap('全年尚余19,279.08万元，需要复核。',255,28)
  self.assertIn('19,279.08万元',' '.join(lines));self.assertEqual(''.join(lines),'全年尚余19,279.08万元，需要复核。')
  self.assertTrue(all(not l.startswith(('，','。')) for l in lines))
 def test_explicit_newline_and_height_failure(self):
  self.assertEqual(wrap('一行\n二行',300,28),['一行','二行'])
  with self.assertRaisesRegex(ValueError,'requires'):layout('一行\n二行',300,30,28)
 def test_unknown_font_is_not_silently_substituted(self):
  with self.assertRaisesRegex(ValueError,'installed font'):font_file('No such font xyz')
 def test_measured_wrap_is_available_through_standard_text_groups(self):
  from design_composition import text_group
  component={'id':'group','box':[20,20,255,200],'wrap':'font','items':[{'id':'first','role':'body','text':'全年尚余19,279.08万元，需要复核。'}]}
  typography={'body':{'size':28,'font':'Microsoft YaHei','color':'#193D43','bold':False,'line_height':1.3}}
  ops,receipt=text_group(component,{},typography,[500,400])
  self.assertIn('\n',ops[0]['text']);self.assertEqual(ops[0]['size'],28);self.assertIn('19,279.08万元',ops[0]['text']);self.assertIn('measured',receipt['width_check'])
if __name__=='__main__':unittest.main(verbosity=2)
