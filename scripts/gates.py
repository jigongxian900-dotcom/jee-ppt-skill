"""Slide Master internal artifact gates. These checks do not replace rendering or Office review."""
import argparse, hashlib, json, math, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
from engine import compile_page, kpi_status, path_commands
from preflight import validate

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def check(directory):
    d=Path(directory);source=json.loads((d/'source.json').read_text(encoding='utf-8-sig'));scenes=json.loads((d/'scenes.json').read_text(encoding='utf-8-sig'));validate(source);issues=[];evidence=[]
    if len(source['pages'])!=len(scenes):issues.append('page count mismatch')
    for page,scene in zip(source['pages'],scenes):
        fresh=compile_page(page,source['size'])
        if fresh!=scene:issues.append('scene differs from source recompilation: '+page['id'])
        ids=[o['id'] for o in scene['ops']]
        if len(set(ids))!=len(ids):issues.append('duplicate rendered ID: '+page['id'])
        for op in scene['ops']:
            if op['kind']=='path':
                commands=path_commands(op)
                pts=[(c[j],c[j+1]) for c in commands for j in range(1,len(c),2)] if commands is not None else op['points']
                coords=[v for p in pts for v in p]
            else:
                coords=[op['x'],op['y'],op['w'],op['h']]
                pts=[[op['x'],op['y']],[op['x']+op['w'],op['y']+op['h']]]
            if not all(isinstance(v,(int,float)) and math.isfinite(v) for v in coords):issues.append('nonfinite geometry: '+op['id'])
            if any(x<-.01 or y<-.01 or x>scene['width']+.01 or y>scene['height']+.01 for x,y in pts):issues.append('outside canvas: '+op['id'])
        for e in page.get('evidence',[]):
            if e.get('kind')=='kpi':
                r=kpi_status(e.get('actual'),e.get('target'),e.get('direction','higher'))
                if r['met']!=e.get('expected_met'):issues.append('KPI direction mismatch')
                if 'expected_attainment' in e and (r['attainment'] is None or not math.isclose(r['attainment'],e['expected_attainment'])):issues.append('KPI calculation mismatch')
                evidence.append(r)
    ppt=d/'slide-master-samples.pptx';counts=[]
    if ppt.exists():
        with zipfile.ZipFile(ppt) as z:
            names=sorted(n for n in z.namelist() if n.startswith('ppt/slides/slide') and n.endswith('.xml'));ns={'p':'http://schemas.openxmlformats.org/presentationml/2006/main'}
            for n in names:
                tree=ET.fromstring(z.read(n));counts.append({'slide':n,'shapes':len(tree.findall('.//p:sp',ns)),'pictures':len(tree.findall('.//p:pic',ns)),'graphic_frames':len(tree.findall('.//p:graphicFrame',ns))})
            if len(names)!=len(scenes):issues.append('PPTX slide count mismatch')
    result={'passed':not issues,'issues':issues,'data_evidence':evidence,'ppt_objects':counts,'visual_acceptance':'separate rendered image review','office_edit_acceptance':'separate actual Office edit/save/reopen check','hashes':{p.name:sha(p) for p in (d/'source.json',d/'scenes.json',d/'index.html',ppt) if p.exists()}}
    (d/'gates.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');return result
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('directory');a=ap.parse_args();r=check(a.directory);print(json.dumps(r,ensure_ascii=False));raise SystemExit(0 if r['passed'] else 1)
