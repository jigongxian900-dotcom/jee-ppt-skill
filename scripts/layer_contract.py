"""Verify declared fixed image/text layers from the saved artifact, not intent alone."""
import hashlib,json,math
import xml.etree.ElementTree as ET
from pathlib import Path
from text_baseline import effective_line_height
from text_runs import validated_runs, validated_text_effects

SVG = '{http://www.w3.org/2000/svg}'


def native_effects_match(run, effects):
    from pptx.oxml.ns import qn
    props = run._r.get_or_add_rPr()
    if int(props.get('spc', '0')) != round(effects.get('tracking', 0) * 75):
        return False
    outline = effects.get('outline')
    if outline:
        stroke = props.find(qn('a:ln'))
        color = props.find('/'.join(map(qn, ('a:ln', 'a:solidFill', 'a:srgbClr'))))
        if stroke is None or int(stroke.get('w', '0')) != round(outline['width'] * 9525):
            return False
        if color is None or color.get('val', '').upper() != outline['color'][1:].upper():
            return False
    if 'gradient' in effects:
        gradient = props.find(qn('a:gradFill'))
        if gradient is None:
            return False
        line = gradient.find(qn('a:lin'))
        stops = gradient.findall(qn('a:gsLst') + '/' + qn('a:gs'))
        observed = [(s.get('pos'), c.get('val', '').upper()) for s in stops for c in s.findall(qn('a:srgbClr'))]
        expected = list(zip(('0', '100000'), (color[1:].upper() for color in effects['gradient'])))
        if line is None or line.get('ang') != '5400000' or observed != expected:
            return False
    return True


def svg_effects_match(node, root, effects):
    tracking = effects.get('tracking', 0)
    if node.get('letter-spacing', '0px') != (f'{tracking}px' if tracking else '0px'):
        return False
    outline = effects.get('outline')
    if outline:
        if node.get('stroke', '').upper() != outline['color'].upper():
            return False
        if node.get('stroke-width') != str(outline['width']) or node.get('paint-order') != 'stroke fill':
            return False
    if 'gradient' in effects:
        fill = node.get('fill', '')
        if not fill.startswith('url(#') or not fill.endswith(')'):
            return False
        gradients = [g for g in root.iter(SVG+'linearGradient') if g.get('id') == fill[5:-1]]
        if len(gradients) != 1:
            return False
        gradient = gradients[0]
        if [gradient.get(k) for k in ('x1', 'x2', 'y1', 'y2')] != ['0%', '0%', '0%', '100%']:
            return False
        observed = [(s.get('offset'), s.get('stop-color', '').upper()) for s in gradient.findall(SVG+'stop')]
        return observed == list(zip(('0%', '100%'), map(str.upper, effects['gradient'])))
    return True


def audit_layers(deck,pptx=None,svg_dir=None):
    rules=deck.get('layer_contract')
    report={'status':'not_requested' if not rules else 'pass','checks':[],'findings':[],'visual_review':'separate actual render review'}
    if not rules:return report
    report['declaration_only']='Font declarations and object geometry; not installed-font or rendered-glyph equivalence'
    report['artifact_hashes']={'deck_sha256':hashlib.sha256(json.dumps(deck,sort_keys=True,ensure_ascii=False).encode('utf8')).hexdigest()}
    if pptx:report['artifact_hashes']['pptx_sha256']=hashlib.sha256(Path(pptx).read_bytes()).hexdigest()
    svg_roots={}
    if svg_dir:
        for i,page in enumerate(deck['pages'],1):
            path=Path(svg_dir)/f'page-{i:02}.svg'
            svg_roots[page['id']]=ET.fromstring(path.read_text(encoding='utf8'))
            report['artifact_hashes'][path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
    pages={p['id']:p for p in deck['pages']}
    saved={}
    if pptx:
        from pptx import Presentation
        prs=Presentation(pptx)
        if len(prs.slides)!=len(deck['pages']):raise ValueError('Saved page count differs from deck')
        saved={p['id']:sl for p,sl in zip(deck['pages'],prs.slides)}
    def fail(code,detail):report['findings'].append({'code':code,'detail':detail});report['status']='fail'
    def find(page_id,object_id):
        p=pages.get(page_id)
        if not p:raise ValueError('Unknown layer page: '+page_id)
        hits=[]
        for c in p['components']:
            if c['id']==object_id:hits.append(c)
            if c['type']=='primitives':hits.extend(o for o in c['ops'] if o['id']==object_id)
        if len(hits)!=1:raise ValueError('Layer object must resolve once: '+object_id)
        return hits[0]
    def saved_shape(pid,oid):
        hits=[s for s in saved[pid].shapes if s.name==oid]
        if len(hits)!=1:raise ValueError('Saved layer object missing or ambiguous: '+oid)
        return hits[0]
    def svg_text(pid,oid):
        ids=[]
        for c in pages[pid]['components']:
            if c.get('type')=='primitives':
                ids += [c['id']+'--'+o['id'] for o in c['ops'] if o['id']==oid]
        if len(ids)!=1:raise ValueError('SVG text source identity missing or ambiguous: '+oid)
        hits=[n for n in svg_roots[pid].iter() if n.get('data-object-id')==ids[0]]
        if len(hits)!=1:raise ValueError('Saved SVG text missing or ambiguous: '+oid)
        return hits[0]
    for r in rules.get('assets',[]):
        try:
            obj=find(r['page_id'],r['object_id']);path=Path(obj['path']);actual=hashlib.sha256(path.read_bytes()).hexdigest()
            if actual!=r['sha256']:fail('ASSET_FINGERPRINT_CHANGED',r['object_id'])
            if saved:
                sh=saved_shape(r['page_id'],r['object_id']);blob=sh.image.blob
                if hashlib.sha256(blob).hexdigest()!=actual:fail('SAVED_IMAGE_DIFFERS',r['object_id'])
            report['checks'].append({'object':r['object_id'],'asset_sha256':actual})
        except (ValueError,KeyError,OSError) as exc:fail('ASSET_CHECK_FAILED',str(exc))
    for r in rules.get('fixed_objects',[]):
        try:
            obj=find(r['page_id'],r['object_id'])
            for k,v in r.get('geometry',{}).items():
                if k not in ('x','y','w','h'):raise ValueError('Unsupported fixed geometry key')
                if not math.isclose(obj[k],v,abs_tol=.01):fail('FIXED_GEOMETRY_CHANGED',r['object_id']+':'+k)
            if saved:
                sh=saved_shape(r['page_id'],r['object_id']);geom={'x':sh.left/9525,'y':sh.top/9525,'w':sh.width/9525,'h':sh.height/9525}
                for k,v in r.get('geometry',{}).items():
                    if not math.isclose(geom[k],v,abs_tol=.03):fail('SAVED_GEOMETRY_CHANGED',r['object_id']+':'+k)
            report['checks'].append({'object':r['object_id'],'fixed_geometry':'checked'})
        except (ValueError,KeyError) as exc:fail('FIXED_OBJECT_CHECK_FAILED',str(exc))
    for r in rules.get('native_text',[]):
        try:
            obj=find(r['page_id'],r['object_id'])
            if obj.get('kind')!='text' or obj.get('text')!=r['text']:
                fail('NATIVE_TEXT_SOURCE_CHANGED',r['object_id'])
                continue
            specs=validated_runs(obj)
            effects=validated_text_effects(obj)
            if saved:
                sh=saved_shape(r['page_id'],r['object_id'])
                if not sh.has_text_frame or sh.text!=r['text']:
                    fail('SAVED_NATIVE_TEXT_MISSING',r['object_id'])
                    if not sh.has_text_frame:
                        continue
                if specs is not None:
                    from pptx.enum.text import MSO_AUTO_SIZE
                    if sh.text_frame.word_wrap is not False or sh.text_frame.auto_size!=MSO_AUTO_SIZE.NONE:
                        fail('SAVED_NATIVE_RUN_LAYOUT_CHANGED',r['object_id'])
                if specs is not None and (len(sh.text_frame.paragraphs)!=1 or len(sh.text_frame.paragraphs[0].runs)!=len(specs)):
                    fail('SAVED_NATIVE_RUN_COUNT_CHANGED',r['object_id'])
                for para in sh.text_frame.paragraphs:
                    for ri,run in enumerate(para.runs):
                        if effects and not native_effects_match(run,effects):
                            fail('SAVED_NATIVE_TEXT_EFFECTS_CHANGED',r['object_id'])
                        for key,expected in {**{'font':obj.get('font','Microsoft YaHei'),'size':obj.get('size',18),'bold':bool(obj.get('bold',False)),'italic':bool(obj.get('italic',False)),'color':obj.get('color','#292929'),'line_height':effective_line_height(obj)},**r.get('style',{}),**({k:v for k,v in specs[ri].items() if k!='text'} if specs is not None and ri<len(specs) else {})}.items():
                            if specs is not None and ri<len(specs) and run.text!=specs[ri]['text']:fail('SAVED_NATIVE_RUN_TEXT_CHANGED',r['object_id'])
                            if key=='font':actual=run.font.name
                            elif key=='size':actual=run.font.size.pt/0.75 if run.font.size is not None else None
                            elif key=='bold':actual=bool(run.font.bold)
                            elif key=='italic':actual=bool(run.font.italic)
                            elif key=='color':
                                if 'gradient' in effects:continue
                                actual=('#'+str(run.font.color.rgb)) if run.font.color.type==1 else None
                            elif key=='line_height':actual=para.line_spacing
                            else:raise ValueError('Unsupported native style field: '+key)
                            if key=='color' and isinstance(actual,str):actual=actual.upper();expected=expected.upper()
                            same=math.isclose(actual,expected,abs_tol=.03) if isinstance(expected,(int,float)) and not isinstance(expected,bool) and isinstance(actual,(int,float)) else actual==expected
                            if not same:fail('SAVED_NATIVE_TEXT_STYLE_CHANGED',r['object_id']+':'+key)
            if saved:
                # Check both Latin and East Asian declarations, even when only one
                # had been manually specified in the contract.
                from pptx.oxml.ns import qn
                from pptx.enum.text import PP_ALIGN
                sh=saved_shape(r['page_id'],r['object_id'])
                for para in sh.text_frame.paragraphs:
                    wanted_align={'left':PP_ALIGN.LEFT,'center':PP_ALIGN.CENTER,'right':PP_ALIGN.RIGHT}[obj.get('align','left')]
                    if para.alignment!=wanted_align:fail('SAVED_PPT_ALIGNMENT_CHANGED',r['object_id'])
                    for run in para.runs:
                        ea=run._r.get_or_add_rPr().find(qn('a:ea'))
                        expected=r.get('style',{}).get('font',obj.get('font','Microsoft YaHei'))
                        if ea is None or ea.get('typeface')!=expected:fail('SAVED_EAST_ASIAN_FONT_CHANGED',r['object_id'])
                for key,val in {'x':sh.left/9525,'y':sh.top/9525,'w':sh.width/9525,'h':sh.height/9525}.items():
                    if not math.isclose(val,obj[key],abs_tol=.03):fail('SAVED_TEXT_BOX_CHANGED',r['object_id']+':'+key)
            if svg_roots:
                g=svg_text(r['page_id'],r['object_id'])
                lines=list(g.findall(SVG+'text'))
                if '\n'.join(''.join(n.itertext()) for n in lines)!=r['text']:fail('SAVED_SVG_TEXT_CHANGED',r['object_id'])
                box=[float(v) for v in g.get('data-box','').split(',')]
                if len(box)!=4 or any(not math.isclose(v,obj[k],abs_tol=.03) for v,k in zip(box,('x','y','w','h'))):
                    fail('SAVED_SVG_TEXT_BOX_CHANGED',r['object_id'])
                expected={'font':obj.get('font','Microsoft YaHei'),'size':obj.get('size',18),'bold':bool(obj.get('bold',False)),'italic':bool(obj.get('italic',False)),'color':obj.get('color','#292929'),'line_height':effective_line_height(obj)}
                expected.update(r.get('style',{}))
                for i,node in enumerate(lines):
                    actual={'font':node.get('font-family','').split(',')[0].strip(),'size':float(node.get('font-size',0)),'bold':node.get('font-weight')=='700','italic':node.get('font-style')=='italic','color':node.get('fill')}
                    if effects and not svg_effects_match(node,svg_roots[r['page_id']],effects):
                        fail('SAVED_SVG_TEXT_EFFECTS_CHANGED',r['object_id'])
                    if 'gradient' in effects:
                        actual.pop('color')
                    for key,value in actual.items():
                        wanted=expected[key]
                        if key=='color' and isinstance(value,str):value=value.upper();wanted=wanted.upper()
                        equal=math.isclose(value,wanted,abs_tol=.03) if isinstance(value,(int,float)) and not isinstance(value,bool) else value==wanted
                        if not equal:fail('SAVED_SVG_TEXT_STYLE_CHANGED',r['object_id']+':'+key)
                    if specs is not None:
                        if node.get('{http://www.w3.org/XML/1998/namespace}space')!='preserve':fail('SAVED_SVG_RUN_WHITESPACE_CHANGED',r['object_id'])
                        spans=list(node)
                        if len(spans)!=len(specs) or node.text not in (None,''):
                            fail('SAVED_SVG_RUN_COUNT_CHANGED',r['object_id'])
                        for span,spec in zip(spans,specs):
                            if span.tag!='{http://www.w3.org/2000/svg}tspan' or ''.join(span.itertext())!=spec['text']:
                                fail('SAVED_SVG_RUN_TEXT_CHANGED',r['object_id'])
                            if list(span) or span.tail or set(span.attrib)!={'fill','font-weight','font-style'}:
                                fail('SAVED_SVG_RUN_STRUCTURE_CHANGED',r['object_id'])
                            if span.get('fill','').upper()!=spec['color'].upper() or span.get('font-weight')!=('700' if spec['bold'] else '400') or span.get('font-style')!=('italic' if spec['italic'] else 'normal'):
                                fail('SAVED_SVG_RUN_STYLE_CHANGED',r['object_id'])
                    baseline=obj['y']+expected['size']+i*expected['size']*expected['line_height']
                    if not math.isclose(float(node.get('y','nan')),baseline,abs_tol=.03):fail('SAVED_SVG_BASELINE_CHANGED',r['object_id'])
                    align=obj.get('align','left');anchor='middle' if align=='center' else 'end' if align=='right' else 'start'
                    xx=obj['x']+obj['w']/2 if align=='center' else obj['x']+obj['w'] if align=='right' else obj['x']
                    if node.get('text-anchor')!=anchor or not math.isclose(float(node.get('x','nan')),xx,abs_tol=.03):fail('SAVED_SVG_ALIGNMENT_CHANGED',r['object_id'])
            if r.get('safe_box'):
                x,y,w,h=r['safe_box']
                if obj['x']<x or obj['y']<y or obj['x']+obj['w']>x+w+.01 or obj['y']+obj['h']>y+h+.01:fail('TEXT_OUTSIDE_SAFE_BOX',r['object_id'])
            report['checks'].append({'object':r['object_id'],'native_text':'checked' if saved else 'source_only'})
        except (ValueError,KeyError) as exc:fail('NATIVE_TEXT_CHECK_FAILED',str(exc))
    report['saved_artifact_checked']=bool(saved)
    report['svg_artifact_checked']=bool(svg_roots)
    return report
