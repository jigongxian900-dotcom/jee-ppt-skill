#!/usr/bin/env python3
"""Validate declared Scene v1 IDs, references and dependency cycles only."""
import argparse, json, re
from pathlib import Path
ID = re.compile(r'^[A-Za-z0-9][A-Za-z0-9._-]{1,63}$')
SOURCE_ID = re.compile(r'^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$')
ROLES = {'cover','narrative','evidence','decision','exercise','reference','closing','navigation'}
KINDS = {'text','shape','table','native_chart','image','svg','group','connector','note','other'}
STATES = {'verified','synthetic','illustrative','estimated','unverified'}
EDIT = {'text','geometry','data','source_regenerable'}
ACTIONS = {'review','rebuild_object','rebuild_page','rebuild_deck','manual_review'}
def validate(d):
    e=[]
    if not isinstance(d,dict): return ['root must be object']
    if d.get('schema')!='slide-master/scene-v1': e.append('invalid schema')
    if not isinstance(d.get('deck_id'),str) or not d['deck_id'].strip(): e.append('deck_id required')
    if type(d.get('revision')) is not int or d['revision']<1: e.append('revision must be integer >= 1')
    src=d.get('sources'); pages=d.get('pages')
    if not isinstance(src,dict): e.append('sources must be object'); src={}
    if not isinstance(pages,list) or not pages: e.append('pages must be non-empty array'); pages=[]
    for sid,s in src.items():
        if not isinstance(sid,str) or not SOURCE_ID.fullmatch(sid): e.append(f'invalid source id {sid!r}')
        if not isinstance(s,dict) or s.get('state') not in STATES or not isinstance(s.get('description'),str) or not s.get('description','').strip(): e.append(f'invalid source record {sid}')
        if isinstance(s,dict) and s.get('sha256') is not None and (not isinstance(s['sha256'],str) or not re.fullmatch(r'[0-9a-fA-F]{64}',s['sha256'])): e.append(f'invalid source hash {sid}')
    pids,oids,edges=set(),set(),{}
    for i,p in enumerate(pages):
        w=f'pages[{i}]'
        if not isinstance(p,dict): e.append(w+' must be object'); continue
        pid=p.get('page_id')
        if not isinstance(pid,str) or not ID.fullmatch(pid): e.append(w+' invalid page_id')
        elif pid in pids: e.append('duplicate page_id '+pid)
        else: pids.add(pid)
        if p.get('role') not in ROLES: e.append(w+' invalid role')
        if not isinstance(p.get('primary_task'),str) or not p['primary_task'].strip(): e.append(w+' primary_task required')
        if not isinstance(p.get('claim'),str): e.append(w+' claim must be string')
        refs=p.get('source_refs')
        if not isinstance(refs,list): e.append(w+' source_refs must be array'); refs=[]
        for ref in refs:
            if ref not in src: e.append(w+' unknown source_ref '+str(ref))
        objs=p.get('objects')
        if not isinstance(objs,list): e.append(w+' objects must be array'); continue
        for j,o in enumerate(objs):
            loc=f'{w}.objects[{j}]'
            if not isinstance(o,dict): e.append(loc+' must be object'); continue
            oid=o.get('object_id')
            if not isinstance(oid,str) or not ID.fullmatch(oid): e.append(loc+' invalid object_id')
            elif oid in oids: e.append('duplicate object_id '+oid)
            else: oids.add(oid)
            if o.get('kind') not in KINDS: e.append(loc+' invalid kind')
            x=o.get('editability')
            if not isinstance(x,dict) or set(x)!=EDIT or any(type(x.get(k)) is not bool for k in EDIT): e.append(loc+' editability must declare four booleans')
            if 'on_change' in o and o['on_change'] not in ACTIONS: e.append(loc+' invalid on_change')
            for field in ('data_refs','depends_on'):
                if not isinstance(o.get(field,[]),list): e.append(loc+' '+field+' must be array')
            for ref in o.get('data_refs',[]):
                if ref not in src: e.append(loc+' unknown data_ref '+str(ref))
            edges[oid]=set(o.get('depends_on',[])) if isinstance(oid,str) and isinstance(o.get('depends_on',[]),list) else set()
    known=set(src)|oids
    for oid,deps in edges.items():
        for dep in deps:
            if dep not in known: e.append(f'object {oid} unresolved dependency {dep}')
            if dep==oid: e.append('self dependency '+oid)
    visiting,visited=set(),set()
    def visit(n):
        if n in visiting: e.append('dependency cycle at '+n); return
        if n in visited: return
        visiting.add(n)
        for x in edges.get(n,[]):
            if x in edges: visit(x)
        visiting.remove(n); visited.add(n)
    for n in edges: visit(n)
    sm=d.get('signature_move')
    if sm is not None:
        if not isinstance(sm,dict) or not isinstance(sm.get('statement'),str) or not sm['statement'].strip(): e.append('signature_move statement required')
        else:
            carried=sm.get('carried_by')
            if not isinstance(carried,list) or not carried: e.append('signature_move carried_by required')
            else:
                for pid in carried:
                    if pid not in pids: e.append('signature_move unknown page '+str(pid))
            for pr in sm.get('proof',[]):
                if not isinstance(pr,dict): e.append('signature proof entry must be object'); continue
                if pr.get('page_id') not in pids: e.append('signature proof unknown page')
                if pr.get('status') not in {'captured','not_run','waived'}: e.append('signature proof invalid status')
                if pr.get('status')=='captured' and not pr.get('render_ref'): e.append('captured proof requires render_ref')
    return e
def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('scene',type=Path); ap.add_argument('--out',type=Path); a=ap.parse_args()
    try:
        errors=validate(json.loads(a.scene.read_text(encoding='utf-8-sig')))
        out={'schema':'slide-master/scene-validation-v1','status':'fail' if errors else 'pass','errors':errors,'boundary':'Declared references only; not source truth, omitted dependencies, rendering or visual quality.'}
        payload=json.dumps(out,ensure_ascii=False,indent=2)+'\n'
        if a.out: a.out.write_text(payload,encoding='utf-8')
        print(payload,end=''); return 2 if errors else 0
    except Exception as ex:
        print(json.dumps({'schema':'slide-master/scene-validation-v1','status':'fail','errors':[str(ex)]},ensure_ascii=False)); return 2
if __name__=='__main__': raise SystemExit(main())

