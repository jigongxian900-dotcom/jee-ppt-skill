"""Slide Master chart semantic and visual QA. Static checks are advisory; rendered review remains mandatory."""
import argparse, json, math
from pathlib import Path
from collections import defaultdict
from audit_coverage import chart_coverage
SUPPORTED={'line','bar','column','pie','doughnut','area','scatter','table_chart','waterfall','dumbbell','bullet','combo','distribution','bump','gantt','radar','heatmap','funnel','pareto','sankey','treemap','butterfly','gauge','histogram','bubble','matrix2x2','progress','sunburst','stacked','calendar_heat','candlestick','parallel','violin','ridgeline','jitter','stream','pictorial','spectrum','waffle','chord'}
def finite(v):return isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v)
def luminance(hexv):
 s=hexv.lstrip('#'); rgb=[int(s[i:i+2],16)/255 for i in (0,2,4)]; c=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in rgb]; return .2126*c[0]+.7152*c[1]+.0722*c[2]
def contrast(a,b='#FFFFFF'):
 x,y=sorted([luminance(a),luminance(b)],reverse=True);return (x+.05)/(y+.05)
def semantic_checks(spec):
 """Validate declared semantics only; absent contracts preserve legacy status."""
 issues=[];warnings=[]
 if 'semantic_contract' not in spec:return issues,warnings
 contract=spec['semantic_contract']
 if not isinstance(contract,dict):
  return [{'code':'invalid_semantic_contract','severity':'error','message':'semantic_contract must be an object.'}],warnings
 for key in ('denominator_known','whole_defined','components_disjoint','comparison_compatible','multiple_units','normalized'):
  if key in contract and contract[key] is not None and type(contract[key]) is not bool:
   issues.append({'code':'invalid_semantic_boolean','severity':'error','message':f'semantic_contract.{key} must be a boolean or null (unknown).'})
 if 'normalized' in spec and type(spec['normalized']) is not bool:
  issues.append({'code':'invalid_semantic_boolean','severity':'error','message':'normalized must be a boolean.'})
 if 'period_comparison' in contract:
  from period_comparison import check_period_comparison
  issues.extend(check_period_comparison(contract['period_comparison']))
 task=contract.get('task',spec.get('task'));kind=spec.get('kind')
 target=kind in ('progress','gauge') or (kind in ('doughnut','bullet') and task=='target')
 normalized=contract.get('normalized') is True or spec.get('normalized') is True
 composition=(kind in ('pie','doughnut','treemap','waffle','sunburst') and not target) or (kind=='stacked' and task=='part_to_whole') or (kind in ('bar','column','area','stacked') and normalized)
 required=[]
 if composition:required.extend((key,True) for key in ('denominator_known','whole_defined','components_disjoint'))
 if target:required.extend((('comparison_compatible',True),('multiple_units',False)))
 for key,expected in required:
  if key not in contract or contract[key] is None:
   warnings.append({'code':'semantic_unknown','severity':'warning','message':f'{kind}: {key} is unknown; semantics require verification.'})
  elif type(contract[key]) is bool and contract[key] is not expected:
   issues.append({'code':'semantic_incompatible','severity':'error','message':f'{kind} is incompatible with {key}={contract[key]}.'})
 for key in ('denominator_known','whole_defined','components_disjoint','comparison_compatible','multiple_units','normalized'):
  if key in contract and contract[key] is None and key not in {name for name,_ in required}:
   warnings.append({'code':'semantic_unknown','severity':'warning','message':f'{kind}: {key} is unknown; semantics require verification.'})
 return issues,warnings

def audit(deck):
 findings=[];charts=[]
 for page in deck.get('pages',[]):
  for comp in page.get('components',[]):
   if comp.get('type')!='chart':continue
   spec=comp.get('spec',{});kind=spec.get('kind');data=spec.get('data',{});issues=[];warnings=[]
   semantic_issues,semantic_warnings=semantic_checks(spec)
   issues.extend(semantic_issues);warnings.extend(semantic_warnings)
   if kind in ('line','bar','column','area','scatter','pie','doughnut') and 'size' in spec and ('width' not in spec or 'height' not in spec):
    warnings.append({'code':'native_chart_size_not_applied','severity':'warning','message':'Basic native charts use explicit width/height, not size alone; inspect real Office bounds before acceptance.'})
   if kind not in SUPPORTED:issues.append({'code':'unsupported_chart','severity':'error','message':f'Unsupported chart kind: {kind}'})
   if spec.get('gridlines','none') not in ('none','subtle','major'):issues.append({'code':'invalid_gridlines','severity':'error','message':'gridlines must be none, subtle or major'})
   if spec.get('gridlines','none')=='major':warnings.append({'code':'gridline_overuse_risk','severity':'warning','message':'Major gridlines are explicitly enabled; justify precise reading need.'})
   colors=spec.get('colors',[]); chart_bg=page.get('background','#FFFFFF')
   for c in colors:
    try:
     ratio=contrast(c,chart_bg)
     if ratio<3:warnings.append({'code':'low_series_contrast','severity':'warning','message':f'Series colour {c} has contrast {ratio:.2f}:1 against chart background {chart_bg}.'})
    except Exception:issues.append({'code':'invalid_color','severity':'error','message':f'Invalid color {c}'})
   if kind in ('line','bar','column','area','scatter'):
    cats=data.get('categories',data.get('periods',[]));series=data.get('series',[])
    if not cats or not series:issues.append({'code':'missing_series','severity':'error','message':'categories and series are required'})
    for s in series:
     vals=s.get('values',[])
     if len(vals)!=len(cats):issues.append({'code':'series_length','severity':'error','message':f"Series {s.get('name')} length does not match categories."})
     if any(v is not None and not finite(v) for v in vals):issues.append({'code':'nonfinite_value','severity':'error','message':f"Series {s.get('name')} contains non-finite values."})
     if all(v is None for v in vals):warnings.append({'code':'empty_series','severity':'warning','message':f"Series {s.get('name')} is entirely missing."})
    if kind in ('bar','column') and spec.get('axis_min',0)!=0:warnings.append({'code':'bar_axis_not_zero','severity':'warning','message':'Bar/column axis should normally start at zero.'})
    if len(series)==1 and spec.get('show_legend',False):warnings.append({'code':'redundant_legend','severity':'warning','message':'Single-series chart should not show a redundant legend.'})
   elif kind=='waterfall':
    d=data; changes=d.get('changes',[]);start=d.get('start');end=d.get('end')
    if not finite(start) or not changes or any(not finite(z.get('value')) for z in changes):issues.append({'code':'waterfall_inputs','severity':'error','message':'Start and changes must be finite.'})
    elif end is not None and not math.isclose(start+sum(z['value'] for z in changes),end,rel_tol=1e-9,abs_tol=1e-9):issues.append({'code':'waterfall_reconciliation','severity':'error','message':'Start plus changes does not equal end.'})
   elif kind=='dumbbell':
    series=data.get('series',[]);cats=data.get('categories',[])
    if len(series)!=2 or not cats or any(len(s.get('values',[]))!=len(cats) for s in series):issues.append({'code':'dumbbell_structure','severity':'error','message':'Dumbbell requires two equally sized series and categories.'})
   elif kind=='bullet':
    rows=data.get('rows',[])
    if not rows:issues.append({'code':'bullet_rows','severity':'error','message':'Bullet chart requires rows.'})
    for r in rows:
     if r.get('actual') is None or r.get('target') is None:warnings.append({'code':'bullet_missing_actual_target','severity':'warning','message':f"{r.get('name')} lacks actual or target."})
     ranges=r.get('ranges',[])
     if ranges!=sorted(ranges) or len(ranges)>3:issues.append({'code':'bullet_ranges','severity':'error','message':f"{r.get('name')} ranges must be ascending, max three."})
   elif kind=='combo':
    axes=data.get('axes',{});series=data.get('series',[])
    if not all(side in axes and finite(axes[side].get('min')) and finite(axes[side].get('max')) and axes[side]['max']>axes[side]['min'] for side in ('left','right')):issues.append({'code':'combo_axes','severity':'error','message':'Combo chart requires explicit left/right axis ranges and units.'})
    if not any(s.get('axis')=='left' for s in series) or not any(s.get('axis')=='right' for s in series):issues.append({'code':'combo_axis_mapping','severity':'error','message':'Both axes must be used explicitly.'})
   elif kind=='distribution':
    rows=data.get('stats',[])
    if not rows:issues.append({'code':'distribution_stats','severity':'error','message':'Distribution requires observed summary statistics; do not infer from mean alone.'})
    for r in rows:
     vals=[r.get(k) for k in ('whisker_low','q1','median','q3','whisker_high')]
     if not all(finite(v) for v in vals) or vals!=sorted(vals):issues.append({'code':'distribution_order','severity':'error','message':f"{r.get('name')} must satisfy whisker_low≤q1≤median≤q3≤whisker_high."})
     if any(not finite(v) or vals[0]<=v<=vals[-1] for v in r.get('outliers',[])):issues.append({'code':'distribution_outlier_bounds','severity':'error','message':f"{r.get('name')} outliers must be finite and outside whisker bounds."})
   if not spec.get('title'):warnings.append({'code':'missing_chart_title','severity':'warning','message':'Chart has no conclusion-led title.'})
   # Geometry-aware advisory scan over generated chart labels; visual inspection remains authoritative.
   try:
    from engine import component as compile_component
    ops,_=compile_component(comp); labels=[o for o in ops if o.get('kind')=='text']
    page_w,page_h=deck.get('size',[1280,720])
    for op in labels:
     if op['x']<0 or op['y']<0 or op['x']+op['w']>page_w or op['y']+op['h']>page_h:
      warnings.append({'code':'label_outside_canvas','severity':'warning','message':f"Text object {op['id']} exceeds slide canvas bounds."})
    for i,a in enumerate(labels):
     for b in labels[i+1:]:
      ix=max(0,min(a['x']+a['w'],b['x']+b['w'])-max(a['x'],b['x'])); iy=max(0,min(a['y']+a['h'],b['y']+b['h'])-max(a['y'],b['y']))
      smaller=max(1,min(a['w']*a['h'],b['w']*b['h']))
      if ix>16 and iy>8 and ix*iy/smaller>.35:
       warnings.append({'code':'label_overlap_risk','severity':'warning','message':f"Potential label overlap: {a['id']} and {b['id']}.",'objects':[a['id'],b['id']]})
   except Exception as exc:
    issues.append({'code':'chart_compile_failed','severity':'error','message':str(exc)})
   size=spec.get('size',[1100,470]); ratio=size[0]/size[1] if len(size)==2 and size[1] else 0
   if kind not in ('pie','doughnut') and ratio and not 1.25<=ratio<=3.5:warnings.append({'code':'plot_aspect_ratio','severity':'warning','message':f'Chart frame aspect ratio {ratio:.2f} may be too narrow or too wide.'})
   record={'page_id':page.get('id'),'component_id':comp.get('id'),'kind':kind,'gridlines':spec.get('gridlines','none'),'status':'fail' if issues else 'warn' if warnings else 'pass','issues':issues,'warnings':warnings}
   charts.append(record);findings.extend([{'page_id':page.get('id'),'component_id':comp.get('id'),**x} for x in issues+warnings])
 return {'coverage':chart_coverage(deck),'schema':'slide-master/chart-quality-v1','status':'fail' if any(c['status']=='fail' for c in charts) else 'warn' if any(c['status']=='warn' for c in charts) else 'pass','chart_count':len(charts),'pass_count':sum(c['status']=='pass' for c in charts),'warn_count':sum(c['status']=='warn' for c in charts),'fail_count':sum(c['status']=='fail' for c in charts),'charts':charts,'findings':findings,'limits':['Chart semantics are not verified without an explicit semantic_contract; declared flags are assertions, not independently verified evidence.','Static checks do not measure rendered text overlap, actual legibility, or whether the chosen chart is the best expression.','Series colour contrast is checked against the page background; it does not evaluate all text, gradients, transparency or rendered compositing.','Warnings require human disposition; passing does not replace blind review.']}
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('source');ap.add_argument('--out');a=ap.parse_args();d=json.loads(Path(a.source).read_text(encoding='utf-8-sig'));r=audit(d);payload=json.dumps(r,ensure_ascii=False,indent=2);print(payload)
 if a.out:Path(a.out).write_text(payload,encoding='utf-8')
 raise SystemExit(2 if r['status']=='fail' else 0)






