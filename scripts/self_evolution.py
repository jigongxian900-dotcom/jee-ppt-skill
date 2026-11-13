"""Evidence-backed, scoped learning for slide-master; no background worker or code patches.

The registry stores de-identified methods. Local observations contain hashes and
structure only. Evidence consistency is checked; human identity and truth are not
authenticated by this module. Technical, independent review and user acceptance
remain separate records.
"""
from __future__ import annotations
import argparse,copy,hashlib,json,os,re,tempfile
from contextlib import contextmanager
from datetime import datetime,timezone
from pathlib import Path

SCHEMA='slide-master/self-evolution/v1'
DEFAULT_REGISTRY=Path(__file__).resolve().parents[1]/'assets'/'learning'/'registry.json'
STATES={'candidate','validated','adopted','retired'}
class EvolutionError(ValueError):pass

def now():return datetime.now(timezone.utc).isoformat(timespec='seconds')
def digest(value):
 try:return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf8')).hexdigest()
 except (ValueError,TypeError) as e:raise EvolutionError('Registry data must be finite JSON values') from e
def file_hash(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def registry_path(value=None):
 p=Path(value or DEFAULT_REGISTRY).resolve();return p if p.suffix.lower()=='.json' else p/'registry.json'
def _empty():return {'schema':SCHEMA,'revision':0,'updated_at':None,'cases':{},'lessons':{},'event_tail':None}
def _text(v,label):
 if not isinstance(v,str) or not v.strip():raise EvolutionError(label+' requires non-empty text')
 return v

def _atomic(path,value):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 fd,tmp=tempfile.mkstemp(prefix='.'+path.name+'-',suffix='.tmp',dir=path.parent)
 try:
  with os.fdopen(fd,'w',encoding='utf8') as f:json.dump(value,f,ensure_ascii=False,indent=2,allow_nan=False);f.flush();os.fsync(f.fileno())
  os.replace(tmp,path)
 finally:
  if os.path.exists(tmp):os.unlink(tmp)

@contextmanager
def _lock(path):
 lock=path.with_suffix('.lock');path.parent.mkdir(parents=True,exist_ok=True)
 try:fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY)
 except FileExistsError as e:raise EvolutionError('Registry is locked; another update may be running. Inspect the lock before retrying.') from e
 try:
  os.write(fd,str(os.getpid()).encode());os.close(fd);yield
 finally:
  if lock.exists():lock.unlink()

def _events(path):
 logfile=path.parent/'events.jsonl';tail=None;events=[]
 if not logfile.exists():return events
 for no,line in enumerate(logfile.read_text(encoding='utf8').splitlines(),1):
  if not line.strip():raise EvolutionError('Blank or torn event at line '+str(no))
  try:event=json.loads(line)
  except json.JSONDecodeError as e:raise EvolutionError('Torn event log; preserve it for recovery') from e
  supplied=event.get('event_hash');payload={k:v for k,v in event.items() if k!='event_hash'}
  if digest(payload)!=supplied or event.get('previous')!=tail:raise EvolutionError('Event chain mismatch at line '+str(no))
  state=event.get('state',{})
  if state.get('schema')!=SCHEMA or state.get('revision')!=len(events)+1:raise EvolutionError('Invalid event revision')
  tail=supplied;events.append(event)
 return events

def load_registry(value=None):
 path=registry_path(value);events=_events(path)
 if not path.exists():
  if events:raise EvolutionError('Registry cache missing; run recover from the intact event log')
  return _empty()
 try:state=json.loads(path.read_text(encoding='utf8'))
 except (OSError,json.JSONDecodeError) as e:raise EvolutionError('Cannot read registry') from e
 if state.get('schema')!=SCHEMA:raise EvolutionError('Unknown registry schema')
 if state.get('revision')==0:
  if events:raise EvolutionError('Registry cache is behind event log; run recover')
 elif not events or state.get('event_tail')!=events[-1]['event_hash'] or {k:v for k,v in state.items() if k!='event_tail'}!=events[-1]['state']:
  raise EvolutionError('Registry cache differs from event log; run recover')
 return state

def _commit(path,before,state,action,detail):
 state=copy.deepcopy(state);state['revision']=before['revision']+1;state['updated_at']=now();state.pop('event_tail',None)
 # A snapshot is immutable prior knowledge, not an approval or executable patch.
 snap=path.parent/'snapshots'/f"revision-{before['revision']:06d}.json"
 if snap.exists():
  if json.loads(snap.read_text(encoding='utf8'))!=before:raise EvolutionError('Existing snapshot does not match prior state')
 else:_atomic(snap,before)
 event={'schema':SCHEMA,'revision':state['revision'],'at':state['updated_at'],'action':action,'detail':detail,'previous':before.get('event_tail'),'state':state};event['event_hash']=digest(event)
 with (path.parent/'events.jsonl').open('a',encoding='utf8',newline='\n') as f:f.write(json.dumps(event,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n');f.flush();os.fsync(f.fileno())
 state['event_tail']=event['event_hash'];_atomic(path,state);return state

def _mutate(value,action,detail,fn):
 path=registry_path(value)
 with _lock(path):
  before=load_registry(path);state=copy.deepcopy(before);result=fn(state);_commit(path,before,state,action,detail)
 return result

def recover_registry(value=None):
 """Rebuild only the JSON cache from a complete, verified append-only log."""
 path=registry_path(value)
 with _lock(path):
  events=_events(path)
  if not events:raise EvolutionError('No complete events to recover')
  state=copy.deepcopy(events[-1]['state']);state['event_tail']=events[-1]['event_hash'];_atomic(path,state)
 return {'status':'recovered_cache','revision':state['revision']}

def _pointer(value,pointer):
 if pointer in ('',None):return value
 if not isinstance(pointer,str) or not pointer.startswith('/'):raise EvolutionError('Use a JSON pointer starting with /')
 for key in pointer[1:].split('/'):
  key=key.replace('~1','/').replace('~0','~')
  try:value=value[int(key)] if isinstance(value,list) else value[key]
  except (KeyError,IndexError,ValueError,TypeError) as e:raise EvolutionError('Missing JSON pointer: '+pointer) from e
 return value

def _ref(ref,root=None,json_required=False):
 if not isinstance(ref,dict):raise EvolutionError('Evidence requires an object with path')
 p=Path(_text(ref.get('path'),'Evidence path'));p=(Path(root)/p if root and not p.is_absolute() else p).resolve()
 if str(p).startswith(('\\\\','//')):raise EvolutionError('Evidence must be local; network paths are not read')
 if not p.is_file():raise EvolutionError('Evidence file missing: '+str(p))
 h=file_hash(p)
 if ref.get('sha256') and ref['sha256'].lower()!=h:raise EvolutionError('Evidence changed: '+str(p))
 out={**copy.deepcopy(ref),'path':str(p),'sha256':h}
 data=None
 if json_required:
  try:data=json.loads(p.read_text(encoding='utf-8-sig'))
  except (UnicodeError,json.JSONDecodeError) as e:raise EvolutionError('Evidence must be JSON: '+str(p)) from e
 return out,data

def _content(ref):
 out,data=_ref(ref,json_required=True);pointer=out.get('pointer','/sources')
 if not any(pointer==prefix or pointer.startswith(prefix+'/') for prefix in ('/sources','/content','/brief')):raise EvolutionError('Content reference must select sources/content/brief, not a visual variant')
 projection=_pointer(data,pointer);out['pointer']=pointer;out['content_hash']=digest(projection);return out

def _case(record):
 r=copy.deepcopy(record);_text(r.get('id'),'Case id');_text(r.get('scenario'),'Scenario');_text(r.get('observation'),'Observation')
 for key in ('conditions','not_for'):
  if not isinstance(r.get(key),list) or not r[key] or any(not isinstance(x,str) or not x.strip() for x in r[key]):raise EvolutionError(key+' requires a non-empty text list')
 src=r.get('source',{})
 for key in ('kind','locator','license','reuse'):_text(src.get(key),'Source '+key)
 if src['reuse'] not in ('method_only','owned','licensed'):raise EvolutionError('Unknown reuse boundary')
 if src['reuse']=='licensed' and src['license'].lower() in ('unknown','none','unverified'):raise EvolutionError('Licensed reuse needs a verified license')
 r['content_ref']=_content(r.get('content_ref'));r['content_hash']=r['content_ref']['content_hash'];r['tags']=sorted(set(map(str,r.get('tags',[]))))
 ev=r.setdefault('evidence',{})
 if 'render' in ev:
  ev['render'],_=_ref(ev['render'])
  if Path(ev['render']['path']).suffix.lower() not in ('.png','.jpg','.jpeg','.webp'):raise EvolutionError('Render evidence must be an actual image file')
  try:
   from PIL import Image
   with Image.open(ev['render']['path']) as image:image.verify()
  except Exception as e:raise EvolutionError('Render evidence is not a valid image') from e
 for key in ('technical','review'):
  if key in ev:
   ev[key],_=_ref(ev[key],json_required=True)
   if ev[key].get('provenance'):ev[key]['provenance'],_=_ref(ev[key]['provenance'])
 for ref in r.get('feedback',[]):
  if ref.get('kind') not in ('author','independent_agent','human','user'):raise EvolutionError('Unknown feedback kind')
  verified,_=_ref(ref);ref.update(verified)
 r['user_acceptance']='not_authenticated_by_module';r['recorded_at']=now();return r

def add_case(registry,record):
 case=_case(record)
 def fn(state):
  if case['id'] in state['cases']:raise EvolutionError('Case id already exists; create a new revision id instead of rewriting evidence')
  state['cases'][case['id']]=case;return copy.deepcopy(case)
 return _mutate(registry,'add_case',{'id':case['id']},fn)

def propose_lesson(registry,record):
 lesson=copy.deepcopy(record)
 for key in ('id','statement','scope'):_text(lesson.get(key),'Lesson '+key)
 for key in ('conditions','not_for'):
  if not isinstance(lesson.get(key),list) or not lesson[key]:raise EvolutionError('Lesson '+key+' is required')
 if not isinstance(lesson.get('case_ids'),list) or not lesson['case_ids']:raise EvolutionError('Lesson requires case_ids')
 lesson['tags']=sorted(set(map(str,lesson.get('tags',[]))));lesson['status']='candidate';lesson['created_at']=now();lesson['authorization_ref']=None
 def fn(state):
  if lesson['id'] in state['lessons']:raise EvolutionError('Lesson id already exists')
  missing=[x for x in lesson['case_ids'] if x not in state['cases']]
  if missing:raise EvolutionError('Unknown cases: '+', '.join(missing))
  state['lessons'][lesson['id']]=lesson;return copy.deepcopy(lesson)
 return _mutate(registry,'propose',{'id':lesson['id']},fn)

def support_lesson(registry,lesson_id,case_id):
 def fn(state):
  if lesson_id not in state['lessons'] or case_id not in state['cases']:raise EvolutionError('Unknown lesson or case')
  lesson=state['lessons'][lesson_id]
  if lesson['status']=='retired':raise EvolutionError('Retired lessons require a new candidate revision')
  if case_id in lesson['case_ids']:raise EvolutionError('Case is already linked')
  lesson['case_ids'].append(case_id);lesson['status']='candidate';lesson['revalidation_required']=True;return copy.deepcopy(lesson)
 return _mutate(registry,'support',{'lesson_id':lesson_id,'case_id':case_id},fn)

def _case_eligibility(case):
 issues=[];ev=case.get('evidence',{});render_hash=None
 try:
  cr=_content(case['content_ref'])
  if cr['content_hash']!=case['content_hash']:issues.append('semantic content hash changed')
 except (EvolutionError,OSError) as e:issues.append(str(e))
 try:render,_=_ref(ev.get('render'));render_hash=render['sha256']
 except (EvolutionError,OSError) as e:issues.append('render: '+str(e))
 for kind in ('technical','review'):
  try:
   ref,data=_ref(ev.get(kind),json_required=True);check=ref.get('pass_check')
   if not isinstance(check,dict) or 'equals' not in check:raise EvolutionError('Pass check must name a JSON pointer and expected value')
   expected=check['equals']
   if not (expected is True or isinstance(expected,str) and expected in ('pass','passed','ok','success')):raise EvolutionError('Pass check must expect an explicit positive outcome')
   actual=_pointer(data,check.get('pointer'))
   if (expected is True and actual is not True) or (expected is not True and actual!=expected):raise EvolutionError('Pass check did not match actual report')
   bound_hash=_pointer(data,ref.get('artifact_hash_pointer'))
   if not render_hash or not isinstance(bound_hash,str) or bound_hash.lower()!=render_hash:raise EvolutionError('Report is not bound to this rendered image')
   if kind=='review':
    role=_pointer(data,ref.get('reviewer_role_pointer'))
    if role not in ('independent_agent','human'):raise EvolutionError('Author self-review is not independent evidence')
    major=_pointer(data,ref.get('unresolved_major_pointer'))
    if isinstance(major,bool) or not isinstance(major,int) or major!=0:raise EvolutionError('Review has unresolved major issues or missing issue count')
    if ref.get('provenance'):
     _,_= _ref(ref['provenance'])
  except (EvolutionError,OSError,TypeError) as e:issues.append(kind+': '+str(e))
 return {'case_id':case['id'],'eligible':not issues,'issues':issues,'scenario':case['scenario'],'content_hash':case['content_hash'],'render_hash':render_hash,'user_acceptance':'not_authenticated_by_module'}

def _evaluate(state,lesson):
 cases=[_case_eligibility(state['cases'][cid]) for cid in lesson['case_ids'] if cid in state['cases']]
 issues=[]
 if len(cases)!=len(lesson['case_ids']):issues.append('A supporting case is missing')
 if any(not c['eligible'] for c in cases):issues.append('Some cases lack current, passing, independently reviewed evidence')
 valid=[c for c in cases if c['eligible']];contents={c['content_hash'] for c in valid};scenarios={c['scenario'] for c in valid};renders={c['render_hash'] for c in valid}
 if len(contents)<2:issues.append('Need at least two distinct semantic content hashes')
 if len(scenarios)<2:issues.append('Need at least two different scenarios')
 if len(renders)<2:issues.append('Need at least two distinct rendered images')
 return {'lesson_id':lesson['id'],'eligible_for_validation':not issues,'issues':issues,'cases':cases,'distinct_content_count':len(contents),'distinct_scenario_count':len(scenarios),'distinct_render_count':len(renders),'verification_scope':'file/hash consistency and declared report checks; not human identity or universal aesthetics'}

def evaluate_lesson(registry,lesson_id,persist=True):
 def fn(state):
  if lesson_id not in state['lessons']:raise EvolutionError('Unknown lesson')
  lesson=state['lessons'][lesson_id];r=_evaluate(state,lesson)
  if lesson['status']=='retired':r['issues'].append('Lesson is retired');r['eligible_for_validation']=False
  if persist:
   lesson['last_evaluation']=r
   if r['eligible_for_validation'] and lesson['status']=='candidate':lesson['status']='validated'
   elif not r['eligible_for_validation'] and lesson['status']=='validated':lesson['status']='candidate'
  return r
 if persist:return _mutate(registry,'evaluate',{'id':lesson_id},fn)
 return fn(load_registry(registry))

def adopt_lesson(registry,lesson_id,authorization_ref):
 _text(authorization_ref,'Authorization reference')
 def fn(state):
  if lesson_id not in state['lessons']:raise EvolutionError('Unknown lesson')
  lesson=state['lessons'][lesson_id];r=_evaluate(state,lesson)
  if lesson['status']=='retired' or not r['eligible_for_validation']:raise EvolutionError('Lesson is not eligible for adoption: '+json.dumps(r['issues'],ensure_ascii=False))
  lesson['status']='adopted';lesson['authorization_ref']=authorization_ref;lesson['adopted_at']=now();lesson['last_evaluation']=r;return copy.deepcopy(lesson)
 return _mutate(registry,'adopt',{'id':lesson_id,'authorization_ref':authorization_ref},fn)

def retire_lesson(registry,lesson_id,reason):
 _text(reason,'Retirement reason')
 def fn(state):
  if lesson_id not in state['lessons']:raise EvolutionError('Unknown lesson')
  lesson=state['lessons'][lesson_id];lesson['status']='retired';lesson['retired_at']=now();lesson['retired_reason']=reason;return copy.deepcopy(lesson)
 return _mutate(registry,'retire',{'id':lesson_id,'reason':reason},fn)

def rollback_registry(registry,revision,reason):
 _text(reason,'Rollback reason');path=registry_path(registry)
 if not isinstance(revision,int) or isinstance(revision,bool) or revision<0:raise EvolutionError('Rollback revision must be a nonnegative integer')
 def fn(state):
  if revision>=state['revision']:raise EvolutionError('Rollback must target an earlier revision')
  snap=path.parent/'snapshots'/f'revision-{revision:06d}.json'
  if not snap.is_file():raise EvolutionError('Snapshot is unavailable')
  restored=json.loads(snap.read_text(encoding='utf8'))
  if restored.get('schema')!=SCHEMA or restored.get('revision')!=revision:raise EvolutionError('Invalid snapshot')
  # Verify the snapshot against the immutable prior event state.
  expected=_empty() if revision==0 else {**_events(path)[revision-1]['state'],'event_tail':_events(path)[revision-1]['event_hash']}
  if restored!=expected:raise EvolutionError('Snapshot differs from event history')
  state['cases']=copy.deepcopy(restored['cases']);state['lessons']=copy.deepcopy(restored['lessons']);return {'restored_knowledge_revision':revision,'new_revision':state['revision']+1,'reason':reason}
 return _mutate(path,'rollback',{'revision':revision,'reason':reason},fn)

def recommendations(registry=None,tags=None):
 state=load_registry(registry);wanted={str(x).lower() for x in (tags or [])};items=[];withheld=[]
 for lesson in state['lessons'].values():
  if lesson['status']!='adopted':continue
  if wanted and not wanted.intersection(str(x).lower() for x in lesson.get('tags',[])):continue
  r=_evaluate(state,lesson)
  if not r['eligible_for_validation']:withheld.append({'id':lesson['id'],'reason':r['issues']});continue
  items.append({k:copy.deepcopy(lesson[k]) for k in ('id','statement','scope','conditions','not_for','tags','case_ids')})
 return {'schema':SCHEMA,'revision':state['revision'],'recommendations':items,'withheld':withheld,'automatic_code_change':False,'user_acceptance':'not_inferred'}

def observe_build(deck,out_dir):
 """Write a local, content-free observation; never populate the shared registry."""
 out=Path(out_dir);out.mkdir(parents=True,exist_ok=True);context=deck.get('learning_context',{})
 if not isinstance(context,dict):raise EvolutionError('learning_context must be an object')
 if not isinstance(context.get('tags',[]),list) or any(not isinstance(t,str) or not t.strip() for t in context.get('tags',[])):raise EvolutionError('learning_context.tags must be a text list')
 for key in ('task_id','scenario'):
  if context.get(key) is not None:_text(context[key],'learning_context.'+key)
 artifacts={p.name:file_hash(p) for p in out.iterdir() if p.is_file() and (p.suffix.lower() in ('.pptx','.png','.svg') or p.name in ('build.json','copy-review.json','scene-check.json','chart-quality.json','layer-contract.json','gates.json'))}
 counts={}
 for page in deck.get('pages',[]):
  for comp in page.get('components',[]):counts[comp.get('type','unknown')]=counts.get(comp.get('type','unknown'),0)+1
 r={'schema':SCHEMA,'kind':'build_observation','recorded_at':now(),'semantic_sources_hash':digest(deck.get('sources',{})),'page_count':len(deck.get('pages',[])),'component_counts':counts,'task_id':context.get('task_id'),'tags':list(context.get('tags',[])),'scenario':context.get('scenario'),'artifacts':artifacts,'acceptance':{'technical':'read separate reports','independent_review':'not_recorded','user_aesthetic':'not_recorded'},'registry_mutated':False,'business_text_copied':False}
 _atomic(out/'evolution-observation.json',r);return r

def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--registry',default=str(DEFAULT_REGISTRY));sub=ap.add_subparsers(dest='command',required=True)
 for name in ('add-case','propose'):
  p=sub.add_parser(name);p.add_argument('record')
 p=sub.add_parser('support');p.add_argument('lesson_id');p.add_argument('case_id')
 p=sub.add_parser('evaluate');p.add_argument('lesson_id')
 p=sub.add_parser('adopt');p.add_argument('lesson_id');p.add_argument('--authorization-ref',required=True)
 p=sub.add_parser('retire');p.add_argument('lesson_id');p.add_argument('--reason',required=True)
 p=sub.add_parser('rollback');p.add_argument('revision',type=int);p.add_argument('--reason',required=True)
 p=sub.add_parser('retrieve');p.add_argument('--tags',default='')
 p=sub.add_parser('observe');p.add_argument('deck');p.add_argument('--out',required=True)
 sub.add_parser('recover');a=ap.parse_args()
 try:
  if a.command=='add-case':r=add_case(a.registry,json.loads(Path(a.record).read_text(encoding='utf-8-sig')))
  elif a.command=='propose':r=propose_lesson(a.registry,json.loads(Path(a.record).read_text(encoding='utf-8-sig')))
  elif a.command=='support':r=support_lesson(a.registry,a.lesson_id,a.case_id)
  elif a.command=='evaluate':r=evaluate_lesson(a.registry,a.lesson_id)
  elif a.command=='adopt':r=adopt_lesson(a.registry,a.lesson_id,a.authorization_ref)
  elif a.command=='retire':r=retire_lesson(a.registry,a.lesson_id,a.reason)
  elif a.command=='rollback':r=rollback_registry(a.registry,a.revision,a.reason)
  elif a.command=='retrieve':r=recommendations(a.registry,[s for s in a.tags.split(',') if s])
  elif a.command=='observe':r=observe_build(json.loads(Path(a.deck).read_text(encoding='utf-8-sig')),a.out)
  else:r=recover_registry(a.registry)
 except (EvolutionError,OSError,json.JSONDecodeError) as e:print(json.dumps({'status':'fail','error':str(e)},ensure_ascii=False));return 2
 print(json.dumps(r,ensure_ascii=False,indent=2));return 0
if __name__=='__main__':raise SystemExit(main())
