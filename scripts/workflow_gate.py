"""Validate Slide Master production gates and stale review/approval bindings."""
from __future__ import annotations
import argparse, hashlib, json, re
from pathlib import Path
from style_selection import check_selection, text_field
SCHEMA='slide-master/project-v1'; PHASES=('content','design','production','review','export'); MODES=('full_deck','standalone_module','inherited_module'); PROFILES={'compact':6,'standard':8,'extended':10,'module':1}; HASH=re.compile(r'^[0-9a-f]{64}$')
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def issue(code,message,scope='project'): return {'code':code,'scope':scope,'message':message}


def check_manuscript_binding(project, live_path=None):
    """Compare the production list to the local workbench's frozen master."""
    from proposal_workbench import frozen, page_version, read
    from workbench_media import ordered_pages

    snapshot = project.get("snapshot")
    errors = []
    if isinstance(snapshot, dict) and "chapters" in snapshot:
        try:
            frozen_pages = ordered_pages(snapshot)
            expected = {page["id"]: page_version(page) for page in frozen_pages}
            if not expected or len(frozen_pages) != len(expected):
                raise ValueError("Frozen page IDs must be present and unique")
            actual = project.get("pages", [])
            if [page["slide_id"] for page in actual] != list(expected):
                errors.append(issue("frozen_page_order_changed", "Production page IDs and order must match the frozen manuscript."))
            for page in actual:
                slide_id = page["slide_id"]
                if slide_id in expected and page.get("content_sha256") != expected[slide_id]:
                    errors.append(issue("frozen_page_content_changed", "Page content fingerprint differs from the frozen manuscript.", slide_id))
        except (AttributeError, KeyError, TypeError, ValueError):
            errors.append(issue("frozen_page_binding_invalid", "The manuscript snapshot and page list need valid chapter and page records."))
    if live_path is not None:
        try:
            live, _ = read(Path(live_path))
            current = frozen(live)
            if (current["project_id"] != project.get("project_id") or current["owner"] != project.get("owner")
                    or current["content"]["sha256"] != (project.get("content") or {}).get("sha256")):
                errors.append(issue("live_manuscript_changed", "Download the current confirmed manuscript before continuing."))
        except (OSError, AttributeError, KeyError, TypeError, ValueError):
            errors.append(issue("live_manuscript_unconfirmed", "Review the current manuscript and confirm changed chapters before continuing."))
    return errors


def validate(project,phase,project_root='.',manuscript=None):
 errors=[]; warnings=[]
 if not isinstance(project,dict) or project.get('schema')!=SCHEMA:return {'schema':'slide-master/workflow-gate-v1','status':'fail','phase':phase,'errors':[issue('schema','Expected '+SCHEMA)],'warnings':[]}
 if phase not in PHASES:return {'schema':'slide-master/workflow-gate-v1','status':'fail','phase':phase,'errors':[issue('phase','Unknown phase')],'warnings':[]}
 mode=project.get('task_mode'); owner=str(project.get('owner','')).strip(); content=project.get('content') or {}; design=project.get('design') or {}; pages=project.get('pages') or []
 if mode not in MODES:errors.append(issue('task_mode','task_mode must be full_deck, standalone_module or inherited_module'))
 if not isinstance(pages,list):errors.append(issue('pages_type','pages must be a list'));pages=[]
 inherited=mode=='inherited_module'
 if phase in ('design','production','review','export') and 'style_selection' in design:
  errors.extend(check_selection(design['style_selection'],project_root,require_choice=True,owner=owner))
 def approved(record,label):
  if not isinstance(record,dict) or record.get('approved') is not True or not owner or record.get('approved_by')!=owner or not record.get('record_id'):errors.append(issue('approval_missing',f'{label} needs explicit approval by the named Owner and a record_id'));return False
  return True
 if phase in PHASES:
  if not inherited:
   if not content.get('freeze_id') or not HASH.fullmatch(str(content.get('sha256',''))):errors.append(issue('content_freeze_missing','A content freeze ID and SHA-256 are required'))
   approved(content,'Content freeze')
   if content.get('approved_sha256')!=content.get('sha256'):errors.append(issue('content_hash_mismatch','Content approval must bind the frozen content SHA-256'))
   if 'presented' in content:
    shown=content['presented']
    locations=shown.get('locations') if isinstance(shown,dict) else None
    if (not isinstance(locations,list) or not locations
        or any(not isinstance(item,str) or not item.strip() for item in locations)):
     errors.append(issue('content_presentation_missing','Record the conversation location of each displayed content block'))
    if not isinstance(shown,dict) or text_field(shown,'sha256')!=content.get('sha256'):
     errors.append(issue('content_presentation_stale','The displayed content version differs from the frozen content'))
   if 'snapshot' in project:
    payload=json.dumps(project['snapshot'],ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8')
    if hashlib.sha256(payload).hexdigest()!=content.get('sha256'):errors.append(issue('content_snapshot_changed','Frozen source snapshot no longer matches its approval'))
   if 'snapshot' in project or manuscript is not None:
    errors.extend(check_manuscript_binding(project,manuscript))
  else:
   if manuscript is not None:errors.append(issue('parent_manuscript_required','Check the live manuscript through the parent project.'))
   parent=project.get('parent') or {}
   if not parent.get('project_id') or not parent.get('content_freeze_id') or not parent.get('design_version'):errors.append(issue('parent_contract_missing','Inherited module must identify parent project, content freeze and design version'))
 if phase in ('design','production','review','export'):
  if not design.get('version') or not design.get('visual_family_id'):errors.append(issue('design_identity_missing','Design version and visual_family_id are required'))
  if not inherited:
   approved(design,'Design system')
   if design.get('approved_version')!=design.get('version'):errors.append(issue('design_version_mismatch','Design approval must bind the current design version'))
   cal=design.get('calibration') or {}; profile=cal.get('profile'); count=cal.get('sample_count'); types=cal.get('sample_types',[]); minimum=PROFILES.get('module' if mode=='standalone_module' else profile)
   if mode=='full_deck' and minimum is None:errors.append(issue('calibration_profile','Full-deck profile must be compact, standard or extended'))
   elif mode=='standalone_module' and profile not in (None,'module'):errors.append(issue('calibration_profile','Standalone module uses the module calibration profile'))
   elif not isinstance(count,int) or count<minimum or len(set(types))<minimum:errors.append(issue('calibration_coverage',f'Calibration requires at least {minimum} distinct representative samples'))
   if mode=='full_deck' and not {'cover','contents','closing'}.issubset(set(types)):errors.append(issue('calibration_roles','Full-deck calibration must include cover, contents and closing page types'))
   if mode=='standalone_module' and not (set(types)&{'representative','body','evidence','process'}):errors.append(issue('calibration_roles','Standalone module needs at least one representative page type'))
   if cal.get('approved') is not True or cal.get('approved_by')!=owner or not cal.get('record_id'):errors.append(issue('calibration_approval','Calibration requires explicit Owner approval and record_id'))
  elif design.get('version')!=(project.get('parent') or {}).get('design_version'):errors.append(issue('inherited_design_drift','Inherited module design version differs from parent'))
 ids=[]
 for p in pages:
  sid=str(p.get('slide_id','')).strip()
  if not sid:errors.append(issue('slide_id_missing','Every page needs a stable slide_id'));continue
  ids.append(sid)
  if phase in ('production','review','export') and not p.get('content_sha256'):errors.append(issue('page_content_hash_missing','Page content needs a hash',sid))
  if phase in ('design','production','review','export'):
   if p.get('design_version')!=design.get('version'):errors.append(issue('page_design_stale','Page design version differs from project',sid))
   if p.get('visual_family_id')!=design.get('visual_family_id'):errors.append(issue('page_family_drift','Page visual family differs from project',sid))
 if len(ids)!=len(set(ids)):errors.append(issue('duplicate_slide_id','slide_id values must be unique'))
 if phase in ('production','review','export') and not pages:errors.append(issue('pages_missing','Production requires a non-empty page list'))
 if phase in ('review','export'):
  base=Path(project_root)
  for p in pages:
   sid=p.get('slide_id','?'); render=p.get('render') or {}; review=p.get('review') or {}
   if not render.get('path') or not HASH.fullmatch(str(render.get('sha256',''))):errors.append(issue('render_missing','A rendered PNG path and SHA-256 are required',sid));continue
   target=(base/render['path']).resolve()
   try:
    target.relative_to(base.resolve())
    actual=sha(target)
   except (OSError,ValueError):actual=None
   if actual!=render.get('sha256'):errors.append(issue('render_stale','Rendered image is missing or hash does not match',sid))
   if review.get('status')!='pass' or not review.get('reviewer') or review.get('reviewer')==owner:errors.append(issue('independent_review_missing','Independent visual review must pass and use a reviewer distinct from Owner/author',sid))
   if review.get('render_sha256')!=render.get('sha256'):errors.append(issue('review_stale','Visual review is not bound to the current render hash',sid))
   if phase=='export':
    appr=p.get('owner_approval') or {}
    if appr.get('approved') is not True or appr.get('approved_by')!=owner or not appr.get('record_id'):errors.append(issue('page_owner_approval_missing','Each page requires explicit Owner approval before export',sid))
    if appr.get('render_sha256')!=render.get('sha256'):errors.append(issue('page_approval_stale','Owner approval is not bound to the current rendered page',sid))
 if phase in ('production','review','export'):
  prod=project.get('production') or {}; pmode=prod.get('mode','sequential')
  if pmode not in ('sequential','parallel_after_gates'):errors.append(issue('production_mode','Unknown production mode'))
  if pmode=='parallel_after_gates':
   plan=prod.get('plan') or {}; limit=prod.get('max_agents',3); planned=plan.get('slide_ids',[]); waves=plan.get('waves',[])
   if not isinstance(limit,int) or limit<1 or limit>6:errors.append(issue('parallel_limit','Parallel max_agents must be between 1 and 6'))
   if set(planned)!=set(ids) or len(planned)!=len(ids):errors.append(issue('parallel_coverage','Parallel plan must cover each slide_id exactly once'))
   seen=[]
   for i,wave in enumerate(waves):
    if not isinstance(wave,list) or len(wave)>limit:errors.append(issue('parallel_wave_limit',f'Wave {i+1} exceeds max_agents'))
    seen.extend(wave if isinstance(wave,list) else [])
   if len(seen)!=len(set(seen)) or set(seen)!=set(ids):errors.append(issue('parallel_wave_coverage','Waves must assign each slide exactly once with no overlap'))
   if project.get('phase_gates_passed') is not True:errors.append(issue('parallel_before_gates','Parallel production cannot start before content/design gates pass'))
 from visual_intake_gate import intake_errors
 errors.extend(intake_errors(project,phase,project_root))
 if project.get('visual_route')=='whole_slide_v1':
  from whole_slide_gate import visual_errors
  errors.extend(visual_errors(project,phase,project_root))
 return {'schema':'slide-master/workflow-gate-v1','status':'fail' if errors else 'pass','phase':phase,'task_mode':mode,'page_count':len(ids),'errors':errors,'warnings':warnings,'limits':['Checks declared approvals and file hashes only.','Does not judge narrative quality, visual taste, factual truth or user satisfaction.','Does not launch agents or perform browser/Office rendering.']}
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('project');ap.add_argument('--phase',choices=(*PHASES,'style-preview','style-choice'),required=True);ap.add_argument('--root');ap.add_argument('--out');ap.add_argument('--manuscript',type=Path,help='Check the current local workbench manuscript against the frozen snapshot.');a=ap.parse_args()
 try:
  manifest=json.loads(Path(a.project).read_text(encoding='utf-8-sig'))
  if a.phase in ('style-preview','style-choice'):
   if a.manuscript:raise ValueError('--manuscript applies to project workflow phases')
   errors=check_selection(manifest,a.root or Path(a.project).parent,require_choice=a.phase=='style-choice')
   result={'schema':'slide-master/workflow-gate-v1','status':'fail' if errors else 'pass','phase':a.phase,'errors':errors,'warnings':[]}
  else:
   result=validate(manifest,a.phase,a.root or '.',a.manuscript)
 except Exception as exc:result={'schema':'slide-master/workflow-gate-v1','status':'fail','phase':a.phase,'errors':[issue('input_invalid',str(exc))],'warnings':[]}
 payload=json.dumps(result,ensure_ascii=False,indent=2);print(payload)
 if a.out:Path(a.out).write_text(payload,encoding='utf-8')
 raise SystemExit(0 if result['status']=='pass' else 2)


