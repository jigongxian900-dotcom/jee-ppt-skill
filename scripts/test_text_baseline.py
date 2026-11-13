import unittest
from pptx import Presentation
from native_pptx import add_text
from text_baseline import effective_line_height,is_single_line
class SingleLineBaselineTests(unittest.TestCase):
 def shape(self,**kw):
  p=Presentation();s=p.slides.add_slide(p.slide_layouts[6]);o=dict(id='label',x=88,y=249.69,w=650,h=39.15,size=26.04,color='#173E43',bold=True,text='六仓试点 / 每仓40台');o.update(kw);return add_text(s,o)
 def test_opt_in(self):
  s=self.shape(single_line=True);self.assertEqual(s.text_frame.paragraphs[0].line_spacing,1.0);self.assertFalse(s.text_frame.word_wrap)
 def test_explicit_spacing_preserved(self):
  for h in (1.0,1.16,1.4,1.8):self.assertEqual(self.shape(single_line=True,line_height=h).text_frame.paragraphs[0].line_spacing,h)
 def test_old_single_line_unchanged(self):
  s=self.shape();self.assertEqual(s.text_frame.paragraphs[0].line_spacing,1.4);self.assertTrue(s.text_frame.word_wrap)
 def test_multiline_unchanged(self):
  s=self.shape(text='一\n二');self.assertTrue(s.text_frame.word_wrap);self.assertEqual([p.line_spacing for p in s.text_frame.paragraphs],[1.4,1.4])
 def test_explicit_multiline_unchanged(self):
  s=self.shape(text='一\n二',line_height=1.16);self.assertEqual([p.line_spacing for p in s.text_frame.paragraphs],[1.16,1.16])
 def test_breaks_fail_closed(self):
  for br in ('\n','\r','\v','\u2028','\u2029'):
   with self.assertRaises(ValueError):self.shape(single_line=True,text='一'+br+'二')
 def test_bad_flag_fails(self):
  with self.assertRaises(ValueError):self.shape(single_line='true')
if __name__=='__main__':unittest.main()
