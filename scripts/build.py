"""Compile Slide Master source into SVG/HTML and, when requested, native editable PPTX."""
import argparse, hashlib, html, json
from pathlib import Path
from engine import compile_page, VECTOR_CHART_KINDS, resolve_image_paths, path_commands
from native_pptx import build as build_native_pptx

def svg(scene):
    esc=html.escape
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{scene["width"]}" height="{scene["height"]}" viewBox="0 0 {scene["width"]} {scene["height"]}" role="img" aria-label="{esc(scene["title"])}" font-family="Microsoft YaHei,Arial,sans-serif">',f'<rect width="100%" height="100%" fill="{scene["background"]}"/>']
    for o in scene['ops']:
        attr=f'data-object-id="{esc(o["id"])}"';k=o['kind']
        op=f' opacity="{o["opacity"]}"' if o.get('opacity') is not None else ''
        if k=='text':
            out.append(f'<g {attr} data-box="{o["x"]},{o["y"]},{o["w"]},{o["h"]}">')
            for j,line in enumerate(o['text'].split('\n')):
                align=o.get('align','left'); tx=o['x']+o['w']/2 if align=='center' else o['x']+o['w'] if align=='right' else o['x']; anchor='middle' if align=='center' else 'end' if align=='right' else 'start'
                font=esc(o.get('font','Microsoft YaHei,Arial,sans-serif'))
                italic='italic' if o.get('italic') else 'normal'
                out.append(f'<text x="{tx}" y="{o["y"]+o.get("size",18)+j*o.get("size",18)*o.get("line_height",1.4)}" text-anchor="{anchor}" fill="{o["color"]}" font-family="{font}" font-style="{italic}" font-size="{o.get("size",18)}" font-weight="{700 if o.get("bold") else 400}">{esc(line)}</text>')
            out.append('</g>')
        elif k=='image':
            left,top,right,bottom=o.get('crop',[0,0,0,0])
            clipped=any((left,top,right,bottom))
            if clipped:
                # Nested viewport clips the same original-pixel fractions as PPTX srcRect.
                rw,rh=o['w']/(1-left-right),o['h']/(1-top-bottom)
                out.append(f'<svg {attr} x="{o["x"]}" y="{o["y"]}" width="{o["w"]}" height="{o["h"]}" viewBox="0 0 {o["w"]} {o["h"]}" overflow="hidden">')
                ix,iy,iw,ih=-left*rw,-top*rh,rw,rh
            else:ix,iy,iw,ih=o['x'],o['y'],o['w'],o['h']
            image_attr="" if clipped else attr
            out.append(f'<image {image_attr} x="{ix}" y="{iy}" width="{iw}" height="{ih}" href="{esc(o["data_uri"],quote=True)}" preserveAspectRatio="none"><title>{esc(o.get("alt",""))}</title></image>')
            if clipped:out.append('</svg>')
        elif k=='path':
            commands=path_commands(o)
            if commands is not None:
                d=' '.join(c[0]+' '+ ' '.join(str(v) for v in c[1:]) for c in commands).strip()
                out.append(f'<path {attr} d="{d}" fill="{o.get("fill") or "none"}" stroke="{o["color"]}" stroke-width="{o.get("width",2)}"{op}/>')
            else:
                pts=' '.join(f'{x},{y}' for x,y in o['points']);tag='polygon' if o.get('fill') else 'polyline'
                out.append(f'<{tag} {attr} points="{pts}" fill="{o.get("fill") or "none"}" stroke="{o["color"]}" stroke-width="{o.get("width",2)}"{op}/>')
        elif k in ('dot','rect'):
            if k=='dot':geom=f'cx="{o["x"]+o["w"]/2}" cy="{o["y"]+o["h"]/2}" rx="{o["w"]/2}" ry="{o["h"]/2}"';tag='ellipse'
            else:geom=f'x="{o["x"]}" y="{o["y"]}" width="{o["w"]}" height="{o["h"]}"';tag='rect'
            out.append(f'<{tag} {attr} {geom} fill="{o["color"]}"{op}/>')
        else:raise ValueError('Unsupported SVG primitive: '+str(k))
    return ''.join(out)+'</svg>'

def object_id(page,component,obj):
    return 'o-'+hashlib.sha256((page+'|'+component+'|'+obj).encode('utf-8')).hexdigest()[:20]

def make_scene_manifest(deck,scenes):
    sources={}
    for sid,record in deck['sources'].items():
        payload=json.dumps(record,ensure_ascii=False,sort_keys=True).encode('utf-8')
        sources[sid]={**record,'sha256':hashlib.sha256(payload).hexdigest()}
    pages=[]
    for page,scene in zip(deck['pages'],scenes):
        objects=[]
        for comp in page['components']:
            if comp['type']=='chart':
                chart_kind=comp.get('spec',{}).get('kind')
                if chart_kind in VECTOR_CHART_KINDS and not (chart_kind=='waterfall' and comp['spec'].get('native_waterfall')):
                    from engine import component as compile_component
                    batch,_=compile_component(comp)
                    for op in batch:
                        kind={'text':'text','rect':'shape','dot':'shape','path':'connector'}.get(op.get('kind'),'other')
                        objects.append({'object_id':object_id(page['id'],comp['id'],op['id']),'kind':kind,'data_refs':list(page.get('source_ids',[])),'depends_on':list(page.get('source_ids',[])) if kind=='text' else [],'editability':{'text':kind=='text','geometry':True,'data':False,'source_regenerable':True},'on_change':'review' if kind=='text' else 'rebuild_object'})
                else:
                    is_table=chart_kind=='table_chart'
                    objects.append({'object_id':f"{page['id']}--{comp['id']}",'kind':'table' if is_table else 'native_chart','data_refs':list(page.get('source_ids',[])),'depends_on':list(page.get('source_ids',[])),'editability':{'text':False,'geometry':True,'data':False,'source_regenerable':True},'on_change':'rebuild_object'})
            elif comp['type']=='image':
                fragment=bool(comp.get('native_fragment'))
                objects.append({'object_id':f"{page['id']}--{comp['id']}",'kind':'group' if fragment else 'image','source_ref':page.get('source_ids',[''])[0],'editability':{'text':False,'geometry':True,'data':False,'source_regenerable':fragment},'on_change':'manual_review','asset_role':'source_native_fragment' if fragment else 'illustration','editing_scope':'copied native objects; see native-fragments.json; HTML uses reference preview' if fragment else 'raster asset'})
            else:
                batch=comp.get('ops',[])
                if comp['type']=='kpi':
                    from engine import component
                    batch,_=component(comp)
                for op in batch:
                    kind={'text':'text','rect':'shape','dot':'shape','path':'connector'}.get(op.get('kind'),'other')
                    objects.append({'object_id':object_id(page['id'],comp['id'],op['id']),'kind':kind,'data_refs':list(page.get('source_ids',[])),'depends_on':list(page.get('source_ids',[])) if kind=='text' else [],'editability':{'text':kind=='text','geometry':True,'data':False,'source_regenerable':True},'on_change':'review' if kind=='text' else 'rebuild_object'})
        pages.append({'page_id':page['id'],'role':'decision' if page.get('logic') else 'evidence','primary_task':page.get('primary_task',page['title']),'claim':page['title'],'source_refs':list(page.get('source_ids',[])),'objects':objects})
    return {'schema':'slide-master/scene-v1','deck_id':deck.get('deck_id',deck['title']),'revision':int(deck.get('revision',1)),'sources':sources,'pages':pages}
def build(source,output,export=False):
    source=Path(source);output=Path(output);output.mkdir(parents=True,exist_ok=True);deck=resolve_image_paths(json.loads(source.read_text(encoding='utf-8-sig')),source.resolve().parent)
    from design_composition import expand_design
    deck=expand_design(deck)
    if deck.get('bindings') or deck.get('chart_bindings'):
        from chart_bindings import apply_initial_bindings
        deck=apply_initial_bindings(deck)
    from content_review import audit_copy
    copy_report=audit_copy(deck)
    (output/'copy-review.json').write_text(json.dumps(copy_report,ensure_ascii=False,indent=2),encoding='utf-8')
    if copy_report['status']=='fail':raise ValueError('Content contract failed: '+json.dumps(copy_report['findings'],ensure_ascii=False))
    from color_contract import audit_color
    color_report=audit_color(deck)
    (output/'color-check.json').write_text(json.dumps(color_report,ensure_ascii=False,indent=2),encoding='utf-8')
    if color_report['status']=='fail':raise ValueError('Color contract failed: '+json.dumps(color_report.get('findings',[]),ensure_ascii=False))
    from self_evolution import recommendations, EvolutionError
    try:
        learned=recommendations(tags=deck.get('learning_context',{}).get('tags',[]))
    except (EvolutionError,OSError) as exc:
        learned={'status':'review_required','recommendations':[],'reason':str(exc),'automatic_code_change':False}
    (output/'learning-suggestions.json').write_text(json.dumps(learned,ensure_ascii=False,indent=2),encoding='utf-8')
    from preflight import validate
    validate(deck);scenes=[compile_page(p,deck['size']) for p in deck['pages']]
    from chart_quality import audit as audit_charts
    chart_report=audit_charts(deck)
    (output/'chart-quality.json').write_text(json.dumps(chart_report,ensure_ascii=False,indent=2),encoding='utf-8')
    if chart_report['status']=='fail': raise ValueError('Chart quality preflight failed: '+json.dumps(chart_report['findings'],ensure_ascii=False))
    (output/'source.json').write_text(json.dumps(deck,ensure_ascii=False,indent=2),encoding='utf-8')
    (output/'scenes.json').write_text(json.dumps(scenes,ensure_ascii=False,indent=2),encoding='utf-8')
    manifest=make_scene_manifest(deck,scenes)
    (output/'scene-v1.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    from validate_scene import validate as validate_scene
    scene_errors=validate_scene(manifest)
    if scene_errors: raise ValueError('Scene v1 validation failed: '+'; '.join(scene_errors))
    (output/'scene-check.json').write_text(json.dumps({'schema':'slide-master/scene-validation-v1','status':'pass','errors':[]},ensure_ascii=False,indent=2),encoding='utf-8')
    parts=[];viz_scores=[]
    for i,scene in enumerate(scenes,1):
        drawing=svg(scene);(output/f'page-{i:02}.svg').write_text(drawing,encoding='utf-8');parts.append(f'<section id="page-{i:02}" class="slide">{drawing}</section>')
        try:
            import viz_lint as _vl
            _r=_vl.lint(str(output/f'page-{i:02}.svg'), scope='slide')
            viz_scores.append({'page':f'page-{i:02}', **_r})
        except Exception as _e:
            viz_scores.append({'page':f'page-{i:02}','score':None,'verdict':'error','error':str(_e)})
    (output/'viz-lint.json').write_text(json.dumps({'schema':'slide-master/viz-lint-v1','pages':viz_scores},ensure_ascii=False,indent=2),encoding='utf-8')
    data=json.dumps(deck,ensure_ascii=False).replace('<','\\u003c');nav=''.join(f'<a href="#page-{i:02}">{i:02}</a>' for i in range(1,len(scenes)+1))
    body='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+html.escape(deck['title'])+'</title><style>body{margin:0;background:#eee;font-family:"Microsoft YaHei",sans-serif}nav{padding:16px;display:flex;gap:24px;justify-content:center}main{max-width:'+str(deck['size'][0])+'px;margin:auto}.slide{margin-bottom:24px}.slide svg{display:block;width:100%;height:auto}@media print{nav{display:none}.slide{margin:0;break-after:page}body{background:white}@page{size:landscape;margin:0}}</style><nav>'+nav+'</nav><main>'+''.join(parts)+'</main><script id="source-data" type="application/json">'+data+'</script></html>'
    (output/'index.html').write_text(body,encoding='utf-8')
    pptx_result=build_native_pptx(deck,output/'slide-master-samples.pptx') if export else None
    if export and (deck.get('bindings') or deck.get('chart_bindings')):
        from chart_bindings import attach_bindings
        attach_bindings(output/'slide-master-samples.pptx',deck=deck)
    from layer_contract import audit_layers
    layers=audit_layers(deck,output/'slide-master-samples.pptx' if export else None,svg_dir=output)
    (output/'layer-contract.json').write_text(json.dumps(layers,ensure_ascii=False,indent=2),encoding='utf-8')
    if layers['status']=='fail':raise ValueError('Saved layer contract failed: '+json.dumps(layers['findings'],ensure_ascii=False))
    _scores=[v['score'] for v in viz_scores if isinstance(v.get('score'),int)]
    result={'pages':len(scenes),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'pptx':bool(export),'pptx_result':pptx_result,'route':'slide-master-internal-native-engine' if export else 'slide-master-internal-html-svg','viz_lint_min':min(_scores) if _scores else None,'viz_lint_pages':len(_scores),'acceptance':'not_run; render and validate each requested format separately'}
    (output/'build.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    from self_evolution import observe_build
    observe_build(deck,output)
    return result
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('input');ap.add_argument('--out',required=True);ap.add_argument('--pptx',action='store_true');a=ap.parse_args();print(json.dumps(build(a.input,a.out,a.pptx),ensure_ascii=False))






