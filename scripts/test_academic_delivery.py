import tempfile
from pathlib import Path
from pptx import Presentation
from docx import Document
import academic_delivery as a

def run():
 with tempfile.TemporaryDirectory() as tmp:
  d=Path(tmp);p=d/'s.pptx';w=d/'s.docx';prs=Presentation()
  for note in ['第一页：中文与 3.51。\n来源：Table 2','第二页：不重写原稿。']:
   s=prs.slides.add_slide(prs.slide_layouts[6]);s.notes_slide.notes_text_frame.text=note
  prs.save(p);assert a.write_script(p,w,'test')['status']=='pass'
  doc=Document(w);doc.paragraphs[3].text='changed';doc.save(w)
  assert a.verify_script(p,w)['status']=='fail'
  prs.slides[1].notes_slide.notes_text_frame.text='';prs.save(p)
  try:a.get_notes(p)
  except ValueError:pass
  else:raise AssertionError('Empty notes accepted')
 print('PASS: exact notes, drift rejection, empty-notes rejection')
if __name__=='__main__':run()
