"""Expand role-based type groups and semantic contours into existing primitives.

The compiler checks explicit line geometry. It neither selects a visual style nor
silently shrinks or rewords content. All generated paths remain native vectors.
"""
from __future__ import annotations

import argparse
import copy
import json
import math
import re
from pathlib import Path

from text_width import display_width


CONTOUR_ROLES = {
    'curved_panel': {'group', 'compare', 'contain'},
    'stepped_band': {'group', 'compare', 'sequence'},
    'bracket': {'group', 'compare', 'annotation'},
    'brace': {'group', 'compare', 'annotation'},
    'ribbon': {'emphasize', 'annotation'},
    'chevron': {'sequence'},
}
STYLE_KEYS = {'size', 'font', 'color', 'bold', 'italic', 'align', 'line_height'}


def _number(v, label, *, positive=False, nonnegative=False):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        raise ValueError(f'{label} must be finite')
    if positive and v <= 0 or nonnegative and v < 0:
        raise ValueError(f'{label} must be {"positive" if positive else "nonnegative"}')
    return float(v)


def _color(v, label):
    if not isinstance(v, str) or not re.fullmatch(r'#[0-9a-fA-F]{6}', v):
        raise ValueError(f'{label} must be #RRGGBB')
    return v


def _id(v, label):
    if not isinstance(v, str) or not v.strip():
        raise ValueError(f'{label} requires a non-empty id')
    return v


def _rect(values, label, canvas):
    if not isinstance(values, (list, tuple)) or len(values) != 4:
        raise ValueError(f'{label} requires [x,y,w,h]')
    x, y, w, h = [_number(v, label) for v in values]
    if w <= 0 or h <= 0:
        raise ValueError(f'{label} requires positive width and height')
    W, H = canvas
    if x < 0 or y < 0 or x+w > W+1e-8 or y+h > H+1e-8:
        raise ValueError(f'{label} exceeds canvas bounds')
    return x, y, w, h


def _component_box(component, page, canvas, *, text=False):
    if component.get('region') is not None:
        if any(k in component for k in ('box', 'at', 'width', 'height')):
            raise ValueError('region and explicit geometry are mutually exclusive')
        name = component['region']
        regions = page.get('regions', {})
        if name not in regions:
            raise ValueError(f'Unknown region: {name}')
        return _rect(regions[name], f'region {name}', canvas)
    if 'box' in component:
        if any(k in component for k in ('at', 'width', 'height')):
            raise ValueError('box and at/width/height are mutually exclusive')
        return _rect(component['box'], component['id'], canvas)
    if not text:
        raise ValueError('contour requires box or region')
    at = component.get('at')
    if not isinstance(at, (list, tuple)) or len(at) != 2:
        raise ValueError('text_group requires at:[x,y] or box/region')
    x, y = [_number(v, 'text_group at') for v in at]
    return _rect([x, y, component.get('width'), component.get('height', canvas[1]-y)], component['id'], canvas)


def _style(role, local):
    if not isinstance(role, dict) or not isinstance(local, dict):
        raise ValueError('typography roles and item style must be objects')
    unknown = (set(role) | set(local)) - STYLE_KEYS
    if unknown:
        raise ValueError('Unknown typography keys: '+', '.join(sorted(unknown)))
    s = {**role, **local}
    size = _number(s.get('size'), 'typography size', positive=True)
    font = s.get('font')
    if not isinstance(font, str) or not font.strip():
        raise ValueError('typography font is required')
    color = _color(s.get('color'), 'typography color')
    line_height = _number(s.get('line_height', 1.4), 'line_height', positive=True)
    if line_height < 1:
        raise ValueError('line_height must be at least 1 to keep explicit lines separate')
    for key in ('bold', 'italic'):
        if key in s and not isinstance(s[key], bool):
            raise ValueError(f'{key} must be boolean')
    align = s.get('align', 'left')
    if align not in ('left', 'center', 'right'):
        raise ValueError('align must be left/center/right')
    return {'size': size, 'font': font, 'color': color, 'bold': s.get('bold', False),
            'italic': s.get('italic', False), 'align': align, 'line_height': line_height}


def text_group(component, page, typography, canvas):
    """Compile a vertically ordered group with explicit or opt-in font-measured lines."""
    x, y, w, h = _component_box(component, page, canvas, text=True)
    items = component.get('items')
    if not isinstance(items, list) or not items:
        raise ValueError('text_group requires non-empty items')
    ops, ids = [], set()
    cursor = y
    for item in items:
        if not isinstance(item, dict):
            raise ValueError('text_group items must be objects')
        iid = _id(item.get('id'), 'text_group item')
        if iid in ids:
            raise ValueError('Duplicate text_group item id: '+iid)
        ids.add(iid)
        role = item.get('role')
        if role not in typography:
            raise ValueError(f'Unknown typography role: {role}')
        text = item.get('text')
        if not isinstance(text, str) or not text.strip():
            raise ValueError('text_group item text must be non-empty')
        if '\r' in text or '\t' in text:
            raise ValueError('Use explicit \n lines and spaces, not CR or tabs')
        # Direct per-item attributes are supported as a convenience. Nested style
        # takes precedence; no geometry key can masquerade as a font override.
        local = {k: item[k] for k in STYLE_KEYS if k in item}
        nested = item.get('style', {})
        if not isinstance(nested, dict):
            raise ValueError('item style must be an object')
        local.update(nested)
        style = _style(typography[role], local)
        before = _number(item.get('gap_before', 0), 'gap_before', nonnegative=True)
        after = _number(item.get('gap_after', 0), 'gap_after', nonnegative=True)
        cursor += before
        wrap_mode=item.get('wrap',component.get('wrap','explicit'))
        if wrap_mode not in ('explicit','font'):raise ValueError('text_group wrap must be explicit or font')
        if wrap_mode=='font':
            from text_layout import wrap,measure
            metrics_font=item.get('font_metrics_path',component.get('font_metrics_path',style['font']))
            lines=wrap(text,w,style['size'],metrics_font,style.get('bold',False));text='\n'.join(lines)
            widths=[measure(line,style['size'],metrics_font,style.get('bold',False)) for line in lines]
        else:
            lines = text.split('\n')
            # Legacy explicit lines keep their historical width estimate.
            widths = [sum((1 if display_width(ch)==2 else .55 if display_width(ch)==1 else 0)
                          *style['size'] for ch in line) for line in lines]
        if max(widths) > w+1e-8:
            raise ValueError(f'{component["id"]}/{iid}: explicit line exceeds width '
                             f'({max(widths):.1f}>{w:.1f}); rebreak or recompose, no shrinking')
        height = len(lines)*style['size']*style['line_height']
        if cursor+height > y+h+1e-8:
            raise ValueError(f'{component["id"]}/{iid}: text group exceeds height; '
                             'recompose, no shrinking')
        op = {'id': iid, 'kind': 'text', 'text': text, 'x': x, 'y': cursor,
              'w': w, 'h': height, **style, 'style_role': role, 'text_role': role}
        for key in ('data_ref', 'semantic_role'):
            if key in item:
                op[key] = copy.deepcopy(item[key])
        ops.append(op)
        cursor += height+after
    # A trailing layout gap is not visible text and can extend beyond a region.
    used = ops[-1]['y']+ops[-1]['h']-y
    return ops, {'kind': 'text_group', 'box': [x,y,w,h], 'used_height': used,
                 'items': [{'id': o['id'], 'role': o['style_role']} for o in ops],
                 'width_check': 'measured_glyph_advance_when_wrap_font_else_legacy_estimate; real Office render required'}


def _contour_geometry(kind, bend, notch, step):
    """Return unit-box paths. Control points stay in the box's convex hull."""
    if kind == 'curved_panel':
        return [['M',0,0],['L',1,0],['L',1,1],['L',0,1],
                ['C',bend,.73,bend,.27,0,0],['Z']]
    if kind == 'stepped_band':
        return [['M',0,0],['L',1-step,0],['L',1-step,.22],['L',1,.22],
                ['L',1,1],['L',step,1],['L',step,.78],['L',0,.78],['Z']]
    if kind == 'bracket':
        return [['M',1,0],['L',0,0],['L',0,1],['L',1,1]]
    if kind == 'brace':
        return [['M',1,0],['C',.22,0,.72,.32,0,.5],
                ['C',.72,.68,.22,1,1,1]]
    if kind == 'ribbon':
        return [['M',0,0],['L',1,0],['L',1-notch,.5],['L',1,1],
                ['L',0,1],['L',notch,.5],['Z']]
    if kind == 'chevron':
        return [['M',0,0],['L',1-notch,0],['L',1,.5],['L',1-notch,1],
                ['L',0,1],['L',notch,.5],['Z']]
    raise ValueError('Unknown contour kind: '+str(kind))


def contour(component, page, canvas):
    x,y,w,h = _component_box(component, page, canvas)
    s = component.get('spec', {})
    if not isinstance(s, dict):
        raise ValueError('contour spec must be an object')
    kind, role, purpose = s.get('kind'), s.get('role'), s.get('purpose')
    if kind not in CONTOUR_ROLES:
        raise ValueError('Unknown contour kind: '+str(kind))
    if role not in CONTOUR_ROLES[kind]:
        raise ValueError(f'contour {kind} cannot express role {role}')
    if not isinstance(purpose, str) or not purpose.strip():
        raise ValueError('contour requires an explicit semantic purpose')
    if kind == 'chevron' and not s.get('relationship'):
        raise ValueError('chevron requires a described sequence relationship; no decorative causal arrows')
    side = s.get('side', 'left')
    if side not in ('left', 'right'):
        raise ValueError('contour side must be left/right')
    bend = _number(s.get('bend', .2), 'bend')
    notch = _number(s.get('notch', .12), 'notch')
    step = _number(s.get('step', .12), 'step')
    if not all(0 < v < .5 for v in (bend, notch, step)):
        raise ValueError('bend, notch and step must be between 0 and .5')
    color = _color(s.get('color'), 'contour color')
    width = _number(s.get('width', 2), 'contour width', nonnegative=True)
    open_path = kind in ('bracket','brace')
    fill = s.get('fill', None if open_path else color)
    if open_path and fill is not None:
        raise ValueError('bracket/brace must remain open and unfilled')
    if fill is not None:
        _color(fill, 'contour fill')
    opacity = _number(s.get('opacity', 1), 'contour opacity')
    if not 0 <= opacity <= 1:
        raise ValueError('contour opacity must be between 0 and 1')
    commands = _contour_geometry(kind,bend,notch,step)
    transformed=[]
    for c in commands:
        coords=[]
        for i in range(1,len(c),2):
            xx = c[i] if side == 'left' else 1-c[i]
            coords.extend([x+xx*w, y+c[i+1]*h])
        transformed.append([c[0],*coords])
    op={'id':component['id']+'-path','kind':'path','commands':transformed,'color':color,
        'width':width,'fill':fill,'opacity':opacity,'semantic_role':role,
        'purpose':purpose}
    return [op], {'kind':'contour','shape':kind,'role':role,'purpose':purpose,
                  'box':[x,y,w,h],'quantity_encoding':False,
                  'relationship':s.get('relationship')}


def expand_design(deck):
    """Return a deep-copied ordinary deck with IDs for legacy primitives.

    The function is idempotent on already-expanded content. Receipts are data,
    not approvals, and leave typography/geometry quality to actual rendering.
    """
    out=copy.deepcopy(deck)
    size=out.get('size')
    if not isinstance(size,(list,tuple)) or len(size)!=2:
        raise ValueError('deck size requires [width,height]')
    canvas=tuple(_number(v,'canvas size',positive=True) for v in size)
    design=out.get('design',{})
    if not isinstance(design,dict):
        raise ValueError('design must be an object')
    typography=design.get('typography',{})
    if not isinstance(typography,dict):
        raise ValueError('design.typography must be an object')
    receipts=[]
    for page in out.get('pages',[]):
        page_design=page.get('design',{})
        if not isinstance(page_design,dict):
            raise ValueError('page design must be an object')
        overrides=page_design.get('typography',{})
        if not isinstance(overrides,dict):
            raise ValueError('page design.typography must be an object')
        page_typography=copy.deepcopy(typography)
        for role,style in overrides.items():
            if not isinstance(style,dict) or not isinstance(page_typography.get(role,{}),dict):
                raise ValueError('typography roles must be objects')
            page_typography[role]={**page_typography.get(role,{}),**style}
        seen=set();components=[]
        for comp in page.get('components',[]):
            cid=_id(comp.get('id'),'component')
            if cid in seen:
                raise ValueError('Duplicate component id: '+cid)
            seen.add(cid)
            typ=comp.get('type')
            if typ=='primitives':
                # Older inputs used the renderer's position-based default.
                for index, op in enumerate(comp.get('ops', [])):
                    op.setdefault('id', str(index))
            if typ=='text_group':
                ops,receipt=text_group(comp,page,page_typography,canvas)
            elif typ=='contour':
                ops,receipt=contour(comp,page,canvas)
            else:
                components.append(comp);continue
            components.append({'id':cid,'type':'primitives','ops':ops})
            receipts.append({'page_id':page.get('id'),'component_id':cid,**receipt})
        page['components']=components
    if receipts:
        out['design_expansion']={'schema':'slide-master/design-expansion-v1',
                                 'components':receipts,'acceptance':'render_required'}
    return out


def style_chart_ops(ops, spec):
    """Style semantic chart text without moving or scaling quantity geometry.

    Missing typography is an exact deep-copy compatibility route. With an
    override, only text style and its minimum box height can change; x/y/width,
    text content and every quantitative path/shape remain untouched. Authors
    must allocate plot and label space and inspect the resulting real output.
    """
    result=copy.deepcopy(ops)
    typography=spec.get('typography')
    if typography is None:
        return result
    if not isinstance(typography,dict):
        raise ValueError('chart typography must be an object')
    for role,style in typography.items():
        if not isinstance(role,str) or not role or not isinstance(style,dict):
            raise ValueError('chart typography requires named style objects')
        unknown=set(style)-STYLE_KEYS
        if unknown:
            raise ValueError('Unknown chart typography keys: '+', '.join(sorted(unknown)))
        if 'size' in style:_number(style['size'],'chart typography size',positive=True)
        if 'font' in style and (not isinstance(style['font'],str) or not style['font'].strip()):
            raise ValueError('chart typography font must be non-empty')
        if 'color' in style:_color(style['color'],'chart typography color')
        if 'line_height' in style and _number(style['line_height'],'chart line_height',positive=True)<1:
            raise ValueError('chart line_height must be at least 1')
        for key in ('bold','italic'):
            if key in style and not isinstance(style[key],bool):
                raise ValueError(f'chart typography {key} must be boolean')
        if 'align' in style and style['align'] not in ('left','center','right'):
            raise ValueError('chart typography align must be left/center/right')
    for op in result:
        if op.get('kind')!='text':continue
        # An explicit role wins over ID inference, including custom roles.
        role=op.get('text_role') or op.get('style_role')
        if not role:
            oid=str(op.get('id','')).rsplit('--',1)[-1]
            if oid=='chart-title':role='title'
            elif oid.startswith(('axis-','h-axis-')):role='axis'
            elif oid.startswith(('value-','seglab-','tot-')):role='value'
            elif oid.startswith(('label-','cat-','legend-')):role='label'
            else:role='body'
        style=typography.get(role)
        if not style:continue
        op.update(copy.deepcopy(style))
        op['text_role']=role
        size=_number(op.get('size',18),'chart text size',positive=True)
        line_height=_number(op.get('line_height',1.4),'chart line_height',positive=True)
        required=max(1,len(str(op.get('text','')).split('\n')))*size*line_height
        op['h']=max(_number(op.get('h',0),'chart text height',nonnegative=True),required)
    return result


def resolve_design_control(choices, overrides=None, confirmed=None):
    """Resolve author/user choices, not an automatic design recommendation engine."""
    import copy
    if not isinstance(choices,dict):raise ValueError('choices must be an object')
    overrides={} if overrides is None else overrides
    if not isinstance(overrides,dict) or (confirmed is not None and not isinstance(confirmed,dict)):
        raise ValueError('overrides/confirmed must be objects')
    fields=('purpose','style','density','reason','reading_load')
    allowed=set(fields)|{'approved','source','field_sources','deprecated'}
    for obj in (choices,overrides,confirmed or {}):
        if set(obj)-allowed:raise ValueError('Unknown design control field')
    result={};origins={}
    for field in fields:
        if field in overrides:result[field]=copy.deepcopy(overrides[field]);origins[field]='current_override'
        elif confirmed is not None and field in confirmed:result[field]=copy.deepcopy(confirmed[field]);origins[field]='confirmed'
        else:result[field]=copy.deepcopy(choices.get(field));origins[field]='recommendation'
    for field in ('purpose','style','reason'):
        if not isinstance(result[field],str) or not result[field].strip():raise ValueError(field+' must be nonempty')
    if result['density'] not in ('concise','standard','rich','D1','D2','D3','D4','D5'):raise ValueError('Invalid design density')
    if result['reading_load'] is not None and result['reading_load'] not in ('L1','L2','L3','L4','L5'):raise ValueError('Invalid reading_load')
    result['deprecated']=result['density'] in ('concise','standard','rich')
    # Explicit current selections or supplied confirmed selections establish approval;
    # recommended fallback for either visual choice does not.
    result['approved']=all(origins[k]!='recommendation' for k in ('style','density'))
    result['source']='mixed' if len(set(origins.values()))>1 else origins['style']
    result['field_sources']=origins
    return result


def _design_semantic_payload(deck):
    """Strict authored text/data comparison; not visual or semantic understanding."""
    import copy,json
    texts=[];data=[]
    def visit(obj):
        if isinstance(obj,list):
            for v in obj:visit(v)
        elif isinstance(obj,dict):
            if 'text' in obj and isinstance(obj['text'],str):texts.append(obj['text'])
            if obj.get('type') in ('chart','kpi'):
                spec=copy.deepcopy(obj.get('spec',{}))
                visual={'width','height','size','colors','palette','gridlines','style','theme','typography','presentation','variant','icon','microchart'}
                data.append({k:v for k,v in spec.items() if k not in visual})
                return
            for k,v in obj.items():
                if k not in ('core_content','design_control','design_control_receipt','sources','notes','speaker_notes'):visit(v)
    visit(deck.get('pages',[]))
    return {'texts':sorted(texts),'data':sorted(data,key=lambda x:json.dumps(x,sort_keys=True,ensure_ascii=False)),
            'sources':copy.deepcopy(deck.get('sources',{}))}


_LOADS=('L1','L2','L3','L4','L5')

def _check_text_projection(deck):
    import string,math
    core=deck.get('core_content',{});projection=deck.get('content_projection')
    if not isinstance(projection,dict):raise ValueError('D-density requires content_projection')
    facts=core.get('facts');contexts=core.get('contexts',{});required=core.get('required_context',[])
    if not isinstance(facts,dict) or not facts:raise ValueError('core_content.facts must be nonempty map')
    if not isinstance(contexts,dict) or not isinstance(required,list) or any(not isinstance(k,str) or k not in contexts for k in required):raise ValueError('Invalid required_context contract')
    for v in contexts.values():
        if not isinstance(v,str) or not v.strip():raise ValueError('Context must be nonempty text')
    bindings=projection.get('bindings')
    if not isinstance(bindings,list) or not bindings:raise ValueError('Projection needs explicit text bindings')
    indexed={};all_text=[];unverified_components=[]
    for page in deck.get('pages',[]):
        for component in page.get('components',[]):
            if component.get('type') in ('chart','kpi'):raise ValueError('Chart/KPI projection unsupported; not silently verified')
            if component.get('type')=='image':
                unverified_components.append({'page_id':page.get('id'),'component_id':component.get('id'),'type':'image'});continue
            if component.get('type')!='primitives':raise ValueError('Projection supports original primitives only')
            for op in component.get('ops',[]):
                if op.get('kind')=='text':
                    key=(page.get('id'),component.get('id'),op.get('id'))
                    indexed.setdefault(key,[]).append(op);all_text.append((key,op.get('text')))
    bound=set();used=[];covered=set()
    for binding in bindings:
        target=binding.get('target',{})
        if set(target)!={'page_id','component_id','op_id'} or any(not isinstance(v,str) or not v for v in target.values()):raise ValueError('Exact text target IDs required')
        key=(target['page_id'],target['component_id'],target['op_id'])
        matches=indexed.get(key,[])
        if len(matches)!=1:raise ValueError('Text target unknown or ambiguous')
        if key in bound:raise ValueError('Duplicate text target binding')
        if 'fact_id' in binding and 'context_id' in binding:raise ValueError('Binding cannot mix fact and context')
        if 'context_id' in binding:
            cid=binding['context_id']
            if cid not in contexts:raise ValueError('Unknown context')
            expected=contexts[cid];covered.add(cid)
        else:
            fid=binding.get('fact_id')
            if fid not in facts:raise ValueError('Unknown fact')
            fact=facts[fid]
            if not isinstance(fact,dict) or 'value' not in fact or not isinstance(fact.get('unit',''),str):raise ValueError('Fact needs value and string unit')
            value=fact['value'];unit=fact.get('unit','')
            if isinstance(value,bool) or not isinstance(value,(str,int,float)) or isinstance(value,(int,float)) and not math.isfinite(value):raise ValueError('Unsupported fact value')
            template=binding.get('format','{value} {unit}' if unit else '{value}')
            if not isinstance(template,str):raise ValueError('Format must be text')
            names=[]
            for _,name,fmt,conversion in string.Formatter().parse(template):
                if name is None:continue
                if name not in ('value','unit') or conversion or '{' in fmt or '}' in fmt:raise ValueError('Only value/unit simple format fields allowed')
                names.append(name)
            if 'value' not in names or unit and 'unit' not in names:raise ValueError('Value and nonempty unit must be bound')
            expected=template.format(value=value,unit=unit);used.append(fid)
        if matches[0].get('text')!=expected:raise ValueError('Bound text differs from source fact/context')
        bound.add(key)
    if not set(required)<=covered:raise ValueError('Required context not bound')
    return {'unit_boundary':'source_unit is metadata only. Explicit context targets are checked exactly; automatic unit-to-number association is not verified.','unverified_components':unverified_components,'verified_fact_ids':sorted(set(used)),'verified_context_ids':sorted(covered),
            'unverified_texts':[{'target':dict(zip(('page_id','component_id','op_id'),key)),'text':text} for key,text in all_text if key not in bound],
            'boundary':'Exact declared text value/context mapping only. Unbound text and primitive geometry are not verified; not density/load or visual acceptance.'}


def _apply_text_projection(deck,control,variants):
    import copy
    from visual_variants import digest
    if control.get('reading_load') is not None and control['reading_load'] not in _LOADS:raise ValueError('Invalid independent reading_load')
    style=control.get('style');density=control['density']
    if not isinstance(style,str) or not style.strip():raise ValueError('Style must be nonempty')
    key=(style,density);skey=style+'::'+density
    if key in variants and skey in variants:raise ValueError('Ambiguous variant key')
    selected=variants.get(key,variants.get(skey))
    if not isinstance(selected,dict):raise ValueError('Variant not authored')
    if not deck.get('core_content') or digest(deck['core_content'])!=digest(selected.get('core_content')):raise ValueError('Protected core_content changed')
    if digest(deck.get('sources',{}))!=digest(selected.get('sources',{})):raise ValueError('Sources changed')
    check=_check_text_projection(selected)
    out=copy.deepcopy(selected);out['design_control']=copy.deepcopy(control)
    out['design_control_receipt']={**check,'core_content_sha256':digest(deck['core_content']),
        'source_deck_sha256':digest(deck),'variant_deck_sha256':digest(selected),
        'density':density,'reading_load':control.get('reading_load'),'deprecated':False,
        'requires_visual_review':True,'approved':bool(control.get('approved',False))}
    return out


def apply_design_control(deck, control, variants):
    """Select an already-authored complete variant. Never invent layout or reduce text."""
    import copy
    from visual_variants import digest
    if not isinstance(deck,dict) or not isinstance(control,dict) or not isinstance(variants,dict):
        raise ValueError('deck/control/variants must be objects')
    if control.get('density') in ('D1','D2','D3','D4','D5'):
        return _apply_text_projection(deck,control,variants)
    style=control.get('style');density=control.get('density')
    if not isinstance(style,str) or not style.strip() or density not in ('concise','standard','rich'):
        raise ValueError('Invalid resolved style/density')
    key=(style,density);string_key=style+'::'+density
    if key in variants and string_key in variants:raise ValueError('Ambiguous variant key')
    selected=variants.get(key,variants.get(string_key))
    if selected is None:raise ValueError('Variant not authored or layout capacity unresolved: '+string_key)
    if not isinstance(selected,dict):raise ValueError('Variant must be a complete deck')
    if not deck.get('core_content') or not selected.get('core_content'):
        raise ValueError('Both decks require explicit nonempty core_content including facts, units and qualifiers')
    core_hash=digest(deck['core_content'])
    if core_hash!=digest(selected['core_content']):raise ValueError('Protected core_content changed')
    source_payload=_design_semantic_payload(deck);selected_payload=_design_semantic_payload(selected)
    core=deck['core_content']
    anchored=isinstance(core,dict) and 'required_texts' in core
    if anchored:
        anchors=core['required_texts']
        if not isinstance(anchors,list) or not anchors or any(not isinstance(t,str) or not t.strip() for t in anchors):
            raise ValueError('core_content.required_texts must be a nonempty list of nonempty strings')
        # Author-selected literal anchors, not understanding of all drawn facts.
        for name,payload in (('source',source_payload),('variant',selected_payload)):
            missing=[t for t in anchors if not any(t in drawn for drawn in payload['texts'])]
            if missing:raise ValueError('Required text missing from '+name+': '+repr(missing))
        for field in ('data','sources'):
            if digest(source_payload[field])!=digest(selected_payload[field]):
                raise ValueError('Authored data/source content changed despite core_content declaration')
    elif digest(source_payload)!=digest(selected_payload):
        raise ValueError('Authored text/data/source content changed despite core_content declaration')
    out=copy.deepcopy(selected)
    out['design_control']=copy.deepcopy(control)
    out['design_control_receipt']={'core_content_sha256':core_hash,'authored_content_sha256':digest(source_payload),
        'selected_authored_content_sha256':digest(selected_payload),'text_check_mode':'required_texts' if anchored else 'strict',
        'source_deck_sha256':digest(deck),'variant_deck_sha256':digest(selected),
        'deprecated':True,'style':style,'density':density,'approved':bool(control.get('approved',False)),
        'boundary':'Selects an authored variant only. Hashes compare explicit core_content and authored data/sources. With required_texts, text validation only checks author-selected literal anchors in source and variant text; it does not understand all drawn facts or validate added explanations. Otherwise text is strictly equal. Not automatic design, capacity, visual quality or rendering acceptance.'}
    return out

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('input');ap.add_argument('--out',required=True)
    args=ap.parse_args()
    deck=expand_design(json.loads(Path(args.input).read_text(encoding='utf-8-sig')))
    Path(args.out).write_text(json.dumps(deck,ensure_ascii=False,indent=2),encoding='utf-8')


if __name__=='__main__':main()
