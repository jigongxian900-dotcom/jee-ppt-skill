"""Bind review to the current generation and actual artifact bytes; not a taste judge."""
import argparse,hashlib,json
from pathlib import Path
from zipfile import BadZipFile

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def inspect(root,evidence=None,*,current_source=None,current_workflow=None):
 if (Path(root)/"production.json").is_file():
  try:
   production = json.loads((Path(root)/"production.json").read_text(encoding="utf-8-sig"))
   if production.get("engineering_only") is True:
    return {"status":"engineering_preview_only","errors":["Not a generated visual first draft or approved deliverable."],"aesthetic_acceptance":"not_inferred"}
  except (ValueError, OSError, AttributeError):
   pass
 if not evidence:return {'status':'draft_unreviewed','errors':['Actual-image review is missing.'],'aesthetic_acceptance':'not_inferred'}
 root=Path(root);errors=[];reconstruction=None
 try:
  e=json.loads(Path(evidence).read_text(encoding='utf-8-sig'))
  prod=json.loads((root/'production.json').read_text(encoding='utf-8-sig'))
  manifest=json.loads((root/'office-render.json').read_text(encoding='utf-8-sig'))
  if not isinstance(e,dict) or not isinstance(prod,dict) or not isinstance(manifest,dict):raise ValueError('Records must be objects.')
  if prod.get('art_direction',{}).get('status')=='fail':errors.append('Declared art-direction decisions were not preserved.')
  if prod.get('final_layer_audit',{}).get('status')=='fail':errors.append('Declared layer decisions were not preserved in the final PPTX.')
  if prod.get('stale_inputs') is True:
   errors.append('Inputs changed during production; this output is historical.')
  formal=prod.get('workflow_manifest_sha256')
  if formal and (current_source is None or current_workflow is None):
   errors.append('Formal delivery requires the current project source and workflow manifest.')
  if current_source is not None and sha(current_source)!=prod.get('source_sha256'):
   errors.append('The live source changed; output is not the current revision.')
  if current_workflow is not None and sha(current_workflow)!=formal:
   errors.append('The live workflow changed; output is not the current revision.')
  n=manifest.get('page_count')
  if not isinstance(n,int) or isinstance(n,bool) or n<1:raise ValueError('Actual render must contain positive page count.')
  if prod.get('office',{}).get('status')!='rendered_saved_reopened' or manifest.get('status')!='rendered_saved_reopened':errors.append('Current generation has not been rendered and reopened.')
  for key in ('generation_id','source_sha256'):
   if not prod.get(key) or e.get(key)!=prod[key] or manifest.get(key)!=prod[key]:errors.append('Missing or stale '+key)
  current=sha(root/'office-final.pptx')
  if e.get('pptx_sha256')!=current or prod.get('final_pptx_sha256')!=current or manifest.get('pptx_sha256')!=current:errors.append('PPTX is not current-generation reviewed output.')
  rows=e.get('pages')
  if not isinstance(rows,list) or any(not isinstance(r,dict) for r in rows):raise ValueError('pages must be an array of objects.')
  if any(not isinstance(r.get('index'),int) or isinstance(r.get('index'),bool) for r in rows):raise ValueError('Page indices must be integers.')
  if sorted(r['index'] for r in rows)!=list(range(1,n+1)):errors.append('Review must cover each page exactly once.')
  for r in rows:
   i=r['index'];p=root/f'office-{i}.png'
   if not p.is_file() or r.get('render_sha256')!=sha(p) or manifest.get('render_hashes',{}).get(str(i))!=sha(p):errors.append(f'Page {i}: stale or missing image.')
   for k in ('first_read','supporting_evidence','reference_fit','visual_hierarchy','legibility_and_collisions','revision_decision'):
    if not isinstance(r.get(k),str) or not r[k].strip():errors.append(f'Page {i}: {k} observation missing.')
   if r.get('unresolved_defects')!=[]:errors.append(f'Page {i}: unresolved defects or missing defect list.')
  if not isinstance(e.get('reviewer'),str) or not e['reviewer'].strip():errors.append('Reviewer identity missing.')
  if formal and current_workflow and not errors:
   raw=Path(current_workflow).read_text(encoding='utf-8-sig')
   # Older deliveries can carry an opaque workbench revision instead of a JSON project.
   project=json.loads(raw) if raw.lstrip().startswith('{') else {}
   if project.get('image_first_policy') or project.get('reconstruction_lock'):
    from first_draft_review import _artifact
    from reconstruction_evidence import experiment,verify_project_lock,load
    from image_first_gate import validate_native_handoff
    base=Path(current_workflow).resolve().parent
    validate_native_handoff(project,base)
    verify_project_lock(project,base,load(Path(current_source)))
    check,_=_artifact(base,e.get('reconstruction_check'))
    reconstruction=experiment(check,formal={
      'lock':project['reconstruction_lock']['sha256'],'pptx':current,
      'renders':[manifest['render_hashes'][str(i)] for i in range(1,n+1)]})
    if reconstruction['aesthetic']['target_met'] is False:
     errors.append('Separate aesthetic target unmet on one or more pages.')
 except (OSError,ValueError,TypeError,AttributeError,KeyError,IndexError,BadZipFile) as exc:errors.append('Invalid or missing review artifact: '+str(exc))
 return {'status':'blocked' if errors else 'review_evidence_bound','errors':errors,'reconstruction':reconstruction,'aesthetic_acceptance':'not_inferred','limits':['Checks current-generation artifact identity and review coverage, not truthful observations, taste, factual accuracy, or user acceptance.']}
def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='Existing production directory.')
    parser.add_argument('--evidence', type=Path, help='Review observations bound to the actual renders.')
    parser.add_argument('--final', action='store_true',
                        help='Require reviewed renders for the current PPTX. Exit 3 if review has not run.')
    parser.add_argument('--current-source',type=Path,help='Current authoritative project source, not a cached copy in the export.')
    parser.add_argument('--current-workflow',type=Path,help='Current workflow manifest for formal delivery.')
    args = parser.parse_args(argv)
    result = inspect(args.output, args.evidence,current_source=args.current_source,current_workflow=args.current_workflow)
    (args.output / 'visual-delivery.json').write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding='utf8'
    )
    print(json.dumps(result, ensure_ascii=False))
    if result['status'] == 'blocked':
        return 2
    if args.final and result['status'] in ('draft_unreviewed', 'engineering_preview_only'):
        return 3
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
