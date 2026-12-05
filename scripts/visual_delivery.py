"""Bind review to the current generation and actual artifact bytes; not a taste judge."""
import argparse,hashlib,json
from pathlib import Path

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def inspect(root,evidence=None):
 if not evidence:return {'status':'draft_unreviewed','errors':['Actual-image review is missing.'],'aesthetic_acceptance':'not_inferred'}
 root=Path(root);errors=[]
 try:
  e=json.loads(Path(evidence).read_text(encoding='utf-8-sig'))
  prod=json.loads((root/'production.json').read_text(encoding='utf-8-sig'))
  manifest=json.loads((root/'office-render.json').read_text(encoding='utf-8-sig'))
  if not isinstance(e,dict) or not isinstance(prod,dict) or not isinstance(manifest,dict):raise ValueError('Records must be objects.')
  if prod.get('art_direction',{}).get('status')=='fail':errors.append('Declared art-direction decisions were not preserved.')
  if prod.get('final_layer_audit',{}).get('status')=='fail':errors.append('Declared layer decisions were not preserved in the final PPTX.')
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
 except (OSError,ValueError,TypeError,AttributeError,KeyError) as exc:errors.append('Invalid or missing review artifact: '+str(exc))
 return {'status':'blocked' if errors else 'review_evidence_bound','errors':errors,'aesthetic_acceptance':'not_inferred','limits':['Checks current-generation artifact identity and review coverage, not truthful observations, taste, factual accuracy, or user acceptance.']}
def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='Existing production directory.')
    parser.add_argument('--evidence', type=Path, help='Review observations bound to the actual renders.')
    parser.add_argument('--final', action='store_true',
                        help='Require reviewed renders for the current PPTX. Exit 3 if review has not run.')
    args = parser.parse_args(argv)
    result = inspect(args.output, args.evidence)
    (args.output / 'visual-delivery.json').write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding='utf8'
    )
    print(json.dumps(result, ensure_ascii=False))
    if result['status'] == 'blocked':
        return 2
    if args.final and result['status'] == 'draft_unreviewed':
        return 3
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
