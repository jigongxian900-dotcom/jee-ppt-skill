"""Slide Master: generate and verify a page-aligned speaker manuscript.

The final PPTX notes are the only text source. No rewriting or new facts.
This verifies correspondence, not visual quality or customer acceptance.
"""
import argparse, hashlib, json
from pathlib import Path
from pptx import Presentation
from docx import Document
from docx.shared import Pt
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

def normalized(text):
    return text.replace('\r\n','\n').replace('\r','\n').strip()

def get_notes(pptx):
    prs=Presentation(pptx);rows=[]
    for i,slide in enumerate(prs.slides,1):
        text=normalized(slide.notes_slide.notes_text_frame.text)
        if not text: raise ValueError(f'Page {i} has no speaker notes')
        rows.append({'page':i,'notes':text})
    return rows

def write_script(pptx,output,title):
    rows=get_notes(pptx);doc=Document()
    normal=doc.styles['Normal'];normal.font.name='Microsoft YaHei';normal.font.size=Pt(11)
    normal.element.rPr.rFonts.set(qn('w:eastAsia'),'Microsoft YaHei')
    doc.add_heading(title,0)
    doc.add_paragraph('逐页讲稿 · 与最终 PPT 备注同源')
    for row in rows:
        doc.add_heading(f"第 {row['page']} 页",1)
        doc.add_paragraph(row['notes'])
    Path(output).parent.mkdir(parents=True,exist_ok=True);doc.save(output)
    return verify_script(pptx,output)

def verify_script(pptx,docx,pdf=None):
    expected=get_notes(pptx);doc=Document(docx);actual=[];current=None
    for p in doc.paragraphs:
        if p.style.name=='Heading 1':
            if current is not None:actual.append(current)
            current=[]
        elif current is not None:current.append(p.text)
    if current is not None:actual.append(current)
    actual=[normalized('\n'.join(x)) for x in actual]
    issues=[]
    if len(actual)!=len(expected):issues.append('speaker_section_count_mismatch')
    for i,(e,a) in enumerate(zip(expected,actual),1):
        if e['notes']!=a:issues.append(f'notes_mismatch_page_{i}')
    pdf_pages=None
    if pdf:
        import fitz
        with fitz.open(pdf) as f:pdf_pages=len(f)
        if pdf_pages!=len(expected):issues.append('pdf_page_count_mismatch')
    return {'status':'pass' if not issues else 'fail','pptx_pages':len(expected),'docx_sections':len(actual),'pdf_pages':pdf_pages,'issues':issues,'pptx_sha256':hashlib.sha256(Path(pptx).read_bytes()).hexdigest(),'docx_sha256':hashlib.sha256(Path(docx).read_bytes()).hexdigest(),'verification_scope':'逐页备注文字一致；PDF仅页数，实际视觉需另审','visual_quality':'not_inferred','customer_acceptance':'not_inferred'}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('pptx');p.add_argument('--docx',required=True);p.add_argument('--pdf');p.add_argument('--title',default='逐页讲稿');p.add_argument('--verify-only',action='store_true');p.add_argument('--report');a=p.parse_args()
    if not a.verify_only:write_script(a.pptx,a.docx,a.title)
    result=verify_script(a.pptx,a.docx,a.pdf)
    if a.report:Path(a.report).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps(result,ensure_ascii=False))
    raise SystemExit(0 if result['status']=='pass' else 1)
