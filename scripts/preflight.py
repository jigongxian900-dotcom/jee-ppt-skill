"""Validate Slide Master source contract and its own runtime libraries."""
import argparse, importlib.util, json, math, sys
from pathlib import Path

def validate(deck):
    from design_composition import expand_design
    deck=expand_design(deck)
    if deck.get('schema') not in ('slide-master/v1',):raise ValueError('Expected slide-master/v1')
    size=deck.get('size',[])
    if len(size)!=2 or any(not isinstance(x,(int,float)) or isinstance(x,bool) or not math.isfinite(x) or x<=0 for x in size):raise ValueError('Positive finite width and height required')
    if not deck.get('sources') or not deck.get('pages'):raise ValueError('Source records and pages required')
    ids=[p['id'] for p in deck['pages']]
    if len(set(ids))!=len(ids):raise ValueError('Duplicate page ID')
    for p in deck['pages']:
        if not p.get('title') or not p.get('components'):raise ValueError('Page title and components required')
        if not p.get('source_ids') or any(s not in deck['sources'] for s in p['source_ids']):raise ValueError('Missing source binding')
        for c in p['components']:
            if c.get('type') not in ('primitives','kpi','chart','image'):raise ValueError('Unsupported component type '+str(c.get('type')))
        logic=p.get('logic')
        if logic:
            nodes=logic['nodes']
            if len(set(nodes))!=len(nodes):raise ValueError('Duplicate logic node')
            for edge in logic['edges']:
                if edge['from'] not in nodes or edge['to'] not in nodes or not edge.get('meaning'):raise ValueError('Logic edge endpoint or meaning missing')
    return {'status':'pass','pages':len(ids),'sources':len(deck['sources'])}

def runtime():
    missing=[name for name in ('pptx','PIL') if importlib.util.find_spec(name) is None]
    if missing:return {'status':'unavailable','missing_libraries':missing}
    return {'status':'available','engine':'Slide Master internal compiler + python-pptx','external_ppt_skill_dependencies':0}
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('input',nargs='?');ap.add_argument('--out');a=ap.parse_args();r={'runtime':runtime(),'contract':validate(json.loads(Path(a.input).read_text(encoding='utf-8-sig'))) if a.input else None};s=json.dumps(r,ensure_ascii=False,indent=2)
    if a.out:Path(a.out).write_text(s,encoding='utf-8')
    print(s)
    if r['runtime']['status']!='available':sys.exit(2)

