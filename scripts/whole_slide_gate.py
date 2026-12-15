"""Visual receipt for the Jee first-draft route. Validates artifacts, not taste."""
from pathlib import Path
import hashlib, json, re
from PIL import Image

ROUTE = 'whole_slide_v1'
DIGEST = re.compile(r'^[a-f0-9]{64}$')
FIELDS = ('focal_point','alignment','layers','lettering')
ROLES = {'cover','contents','closing','dense-high'}
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def visual_errors(project, phase, base):
    if project.get('visual_route') != ROUTE or phase not in ('design','production','review','export'):
        return []
    base=Path(base).resolve()
    errors=[]
    def fail(code, page='project'):
        errors.append({'code':code,'scope':page,'message':code.replace('_',' ')})
    pages={p.get('slide_id'):p for p in project.get('pages',[]) if isinstance(p,dict)}
    cal=(project.get('design') or {}).get('calibration') or {}
    roles=cal.get('samples_by_role')
    required=ROLES if project.get('task_mode')=='full_deck' else {'representative'}
    inherited=project.get('task_mode')=='inherited_module'
    if inherited:
        required=set()
    if not isinstance(roles,dict):
        roles={}
    if not required <= roles.keys():
        fail('missing_calibration_artifacts')
    densities={}
    for page,p in pages.items():
        c=p.get('composition')
        if not isinstance(c,dict) or any(not isinstance(c.get(f),str) or not c[f].strip() for f in FIELDS):
            fail('incomplete_page_composition',page)
        d=p.get('density')
        if isinstance(d,int) and not isinstance(d,bool) and 1<=d<=5:
            densities[page]=d
        else:
            fail('missing_page_density',page)
        if p.get('page_role')=='data' and not DIGEST.fullmatch(str(p.get('evidence_sha256',''))):
            fail('missing_data_evidence',page)
    if 'dense-high' in required and densities and densities.get(roles.get('dense-high'))!=max(densities.values()):
        fail('calibration_not_highest_density', roles.get('dense-high') or 'project')
    for role,page in roles.items():
        if not isinstance(page,str) or page not in pages:
            fail('calibration_unknown_page', role)
    if not inherited and project.get('task_mode')=='full_deck':
        stated=set(cal.get('sample_types',[]))
        if stated != set(roles) or len(set(roles.values()))!=len(roles):
            fail('calibration_roles_need_distinct_pages')
    to_check=({page for page in roles.values() if isinstance(page,str)} if phase in ('design','production') else set(pages))
    seen={}
    for page in sorted(to_check & pages.keys()):
        p=pages[page]; r=p.get('selected_visual')
        if not isinstance(r,dict) or r.get('kind')!='whole_slide' or not isinstance(r.get('path'),str):
            fail('selected_whole_slide_missing',page); continue
        target=(base/r['path']).resolve()
        if not target.is_relative_to(base):
            fail('selected_visual_outside_project',page); continue
        try:
            h=sha(target)
            with Image.open(target) as image:
                if image.format!='PNG' or image.width<1200 or abs(image.width/image.height-16/9)>.02:
                    raise ValueError('expected one presentation image')
                image.verify()
        except (OSError,ValueError):
            fail('selected_visual_invalid_or_missing',page); continue
        if h in seen:
            fail('same_visual_for_distinct_pages',page)
        seen[h]=page
        if p.get('page_role')=='data':
            from verify_plot_measurements import verify
            plot=r.get('plot_check') or {}
            try:
                if plot.get('image_sha256')!=h or plot.get('evidence_sha256')!=p.get('evidence_sha256'):
                    raise ValueError('Plot checks must match the selected render and evidence.')
                if p.get('axis_min_expected') is not None and plot.get('axis_min_observed')!=p['axis_min_expected']:
                    raise ValueError('Unexpected baseline')
                if verify(target,plot.get('samples'))['status']!='pass':
                    raise ValueError('Plot measurement outside tolerance')
            except (OSError,TypeError,ValueError,OverflowError):
                fail('data_plot_not_verified',page)
        approved=r.get('approved') or {}
        if (r.get('sha256')!=h or approved.get('image_sha256')!=h
            or approved.get('content_sha256')!=p.get('content_sha256')
            or approved.get('evidence_sha256')!=p.get('evidence_sha256')
            or approved.get('design_version')!=p.get('design_version')
            or approved.get('by')!=project.get('owner') or not approved.get('record_id')):
            fail('selected_visual_needs_review',page)
    from first_draft_review import review_errors
    errors.extend(review_errors(project, phase, base, to_check))
    from image_first_gate import generation_errors
    errors.extend(generation_errors(project, base, to_check))
    return errors

def validate_production_source(source, manifest, root=None):
    from workflow_gate import validate
    manifest=Path(manifest).resolve()
    project=json.loads(manifest.read_text(encoding='utf-8-sig'))
    if project.get('visual_route')!=ROUTE:
        raise ValueError('The whole-slide production manifest must declare whole_slide_v1.')
    result=validate(project,'production',root or manifest.parent)
    if result['status']!='pass':
        raise ValueError('Whole-slide production blocked: '+json.dumps(result['errors'],ensure_ascii=False))
    source=Path(source)
    if project.get('production_source_sha256')!=sha(source):
        raise ValueError('Production source changed since registration.')
    data=json.loads(source.read_text(encoding='utf-8-sig'))
    if [p.get('id') for p in data.get('pages',[])] != [p.get('slide_id') for p in project.get('pages',[])]:
        raise ValueError('Production page order differs from approved manuscript.')
    if data.get("first_draft_standard") == "render_review_v1" and not project.get("visual_intake"):
        raise ValueError("A new formal render_review_v1 source requires its visual intake manifest.")
    from image_first_gate import requires_formal_route,validate_native_handoff
    if project.get("image_first_policy") or requires_formal_route(data):
        validate_native_handoff(project, root or manifest.parent)
        from reconstruction_evidence import verify_project_lock
        verify_project_lock(project, root or manifest.parent, data)
        # The initial production review only covers calibration pages; an
        # editable conversion is allowed only after every selected image was reviewed.
        all_visual_errors = visual_errors(project,"review",root or manifest.parent)
        if all_visual_errors:
            raise ValueError("Editable reconstruction blocked by incomplete visual review: "+
                             json.dumps(all_visual_errors,ensure_ascii=False))
    from source_plot_proof import verify_proofs
    verify_proofs(data,project,Path(root or manifest.parent).resolve())
    return project
