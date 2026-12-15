"""Declarative native chart bindings. No business names, slide numbers or eval.

Read the embedded workbook, reconcile chart caches, then update explicitly bound
text/width objects and declared chart-point fills. This is an explicit refresh, not an Office event or macro.
"""
from __future__ import annotations
import argparse, copy, hashlib, io, json, math, re, string, os, tempfile
from pathlib import Path
from typing import Any
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.chart.data import CategoryChartData
from pptx.opc.package import Part
from pptx.opc.packuri import PackURI
from pptx.oxml.ns import qn
from openpyxl import load_workbook

SCHEMA='slide-master/chart-bindings/v1'
REL='urn:slide-master:chart-bindings:v1'
EMU_PER_PX=9525

class BindingError(ValueError): pass
class BindingReviewRequired(BindingError): pass

def _number(value, context='value'):
    if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value):
        raise BindingError(f'{context} must be a finite number; got {value!r}')
    return float(value)

def _finite_json(value):
    json.dumps(value,ensure_ascii=False,allow_nan=False)
    return value

def _validate(spec):
    if not isinstance(spec,dict) or spec.get('schema')!=SCHEMA: raise BindingError('Unsupported chart-binding schema')
    if not isinstance(spec.get('charts'),dict) or not spec['charts']: raise BindingError('charts must be a non-empty map')
    if not isinstance(spec.get('bindings'),list): raise BindingError('bindings must be a list')
    ids=[]
    for i,b in enumerate(spec['bindings']):
        if not isinstance(b,dict) or not isinstance(b.get('target'),dict):raise BindingError('Binding needs target')
        if b.get('property')=='chart_point_fill':
            if not all(isinstance(b['target'].get(k),str) and b['target'][k] for k in ('chart','series','category')):raise BindingError('Point fill needs named chart, series and category')
        elif b.get('property')=='notes':
            if set(b['target'])!={'page_id'} or not isinstance(b['target']['page_id'],str) or not b['target']['page_id'].strip():raise BindingError('Notes require exact target.page_id only')
        elif not b['target'].get('shape_name'):raise BindingError('Binding needs target.shape_name')
        if b.get('property') not in ('text','notes','width','chart_point_fill'): raise BindingError('Binding property must be text, notes, width or chart_point_fill')
        ids.append(b.get('id',str(i)))
    if len(ids)!=len(set(ids)): raise BindingError('Duplicate binding ID')
    checks=spec.get('review_checks',[])
    if not isinstance(checks,list):raise BindingError('review_checks must be a list')
    for check in checks:
        if not isinstance(check,dict) or 'test' not in check or not isinstance(check.get('reason'),str) or not check['reason'].strip():raise BindingError('Review check requires test and nonempty reason')
    _finite_json(spec)
    return spec

def _pick_series(chart, selector):
    series=chart['series']
    if isinstance(selector,int) and not isinstance(selector,bool):
        if 0<=selector<len(series): return series[selector]
    elif isinstance(selector,str):
        matches=[s for s in series if s['name']==selector]
        if len(matches)==1:return matches[0]
    raise BindingError(f'Unknown or ambiguous series: {selector!r}')

def _values(expr, charts):
    key=expr.get('chart')
    if key not in charts:raise BindingError(f'Unknown chart reference: {key}')
    c=charts[key];s=_pick_series(c,expr.get('series',0));values=s['values']
    if 'category' in expr:
        cat=expr['category']
        if isinstance(cat,int) and not isinstance(cat,bool):idx=cat
        else:
            found=[i for i,x in enumerate(c['categories']) if str(x)==str(cat)]
            if len(found)!=1:raise BindingError(f'Unknown or ambiguous category: {cat!r}')
            idx=found[0]
        if not 0<=idx<len(values):raise BindingError('Category index out of range')
        values=[values[idx]]
    if any(v is None for v in values):
        if expr.get('missing')!='skip':raise BindingReviewRequired('Missing chart values require an explicit missing:"skip" policy')
        values=[v for v in values if v is not None]
    if not values:raise BindingReviewRequired('No numeric observations remain')
    return [_number(v,'chart observation') for v in values]

def evaluate(expr: Any, charts: dict) -> Any:
    """Evaluate a closed expression grammar; strings and finite numbers are literals."""
    if expr is None:raise BindingReviewRequired('Missing expression value requires an explicit fallback')
    if isinstance(expr,(str,bool)):return expr
    if isinstance(expr,(int,float)):return _number(expr)
    if not isinstance(expr,dict):raise BindingError('Expression must be a literal or object')
    if set(expr)=={'literal'}:return evaluate(expr['literal'],charts)
    op=expr.get('op')
    if op in ('sum','mean','last','value','min','max','count'):
        if 'chart' not in expr:raise BindingError(f'{op} requires chart and series')
        vals=_values(expr,charts)
        if op=='value':
            if len(vals)!=1:raise BindingError('value requires exactly one category')
            return vals[0]
        return {'sum':lambda:sum(vals),'mean':lambda:sum(vals)/len(vals),'last':lambda:vals[-1],
                'min':lambda:min(vals),'max':lambda:max(vals),'count':lambda:len(vals)}[op]()
    if op=='cell':
        key=expr.get('chart');cell=expr.get('cell')
        if key not in charts or not re.fullmatch(r'[A-Za-z]{1,3}[1-9][0-9]*',str(cell)):raise BindingError('cell requires chart and A1 cell address')
        reader=charts[key].get('cell_reader')
        if reader is None:raise BindingError('cell expressions are available only when refreshing an embedded workbook')
        return _number(reader(str(cell).upper(),expr.get('sheet')),'workbook cell')
    if op=='if':
        test=evaluate(expr.get('test'),charts)
        if not isinstance(test,bool):raise BindingError('if.test must return boolean')
        return evaluate(expr.get('then') if test else expr.get('else'),charts)
    args=expr.get('args')
    if not isinstance(args,list) or len(args)!=2:raise BindingError(f'{op} requires exactly two args')
    a,b=(evaluate(x,charts) for x in args)
    if op in ('gt','ge','lt','le','eq','ne'):
        if op not in ('eq','ne') and not ((isinstance(a,str) and isinstance(b,str)) or (isinstance(a,(int,float)) and not isinstance(a,bool) and isinstance(b,(int,float)) and not isinstance(b,bool))):raise BindingError('Ordered comparison needs two numbers or two strings')
        return {'gt':lambda:a>b,'ge':lambda:a>=b,'lt':lambda:a<b,'le':lambda:a<=b,'eq':lambda:a==b,'ne':lambda:a!=b}[op]()
    a=_number(a);b=_number(b)
    if op in ('ratio','percent_change') and b==0:raise BindingReviewRequired(f'{op} denominator is zero')
    if op=='ratio':return a/b
    if op=='percent_change':return (a/b-1)*100
    if op in ('difference','subtract'):return a-b
    if op in ('add','sum_pair'):return a+b
    if op=='multiply':return a*b
    raise BindingError('Unsupported expression op: '+str(op))

def _review_checks(spec,charts):
    for check in spec.get('review_checks',[]):
        result=evaluate(check['test'],charts)
        if not isinstance(result,bool):raise BindingError('Review check test must return boolean')
        if result:raise BindingReviewRequired('Review required: '+check['reason'])

def _notes_page(pages,page_id,key):
    found=[p for p in pages if key(p)==page_id]
    if len(found)!=1:raise BindingError('Notes page_id must resolve exactly once: '+str(page_id))
    return found[0]

def _format(template, fields):
    if not isinstance(template,str):raise BindingError('template must be text')
    for _,name,fmt,conv in string.Formatter().parse(template):
        if name is None:continue
        fmt=fmt or ''
        if name is not None and (not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*',name) or name not in fields):raise BindingError('Templates allow named fields only')
        if conv is not None:raise BindingError('Template conversions are not supported')
        if '{' in fmt or '}' in fmt:raise BindingError('Nested format fields are not supported')
    try:return template.format_map(fields)
    except (ValueError,TypeError) as exc:raise BindingError('Cannot format binding: '+str(exc)) from exc

def _point_target(binding, charts):
    t=binding['target'];key=t['chart']
    if key not in charts:raise BindingError('Unknown point chart')
    c=charts[key]
    if 'shape' in c:
        if _waterfall_contract(c['shape'].chart) is not None:raise BindingError('Native waterfall point fills are fixed by semantic series; chart_point_fill is unsupported')
        plots=c['shape'].chart.plots
        if len(plots)!=1 or plots[0]._element.tag!=qn('c:barChart'):raise BindingError('Point fill supports native bar/column only')
    elif c['component']['spec'].get('kind') not in ('bar','column'):raise BindingError('Point fill supports native bar/column only')
    names=[s['name'] for s in c['series']];cats=list(map(str,c['categories']))
    if len(names)!=len(set(names)) or len(cats)!=len(set(cats)):raise BindingError('Point fill requires unique series and categories')
    if t['series'] not in names or t['category'] not in cats:raise BindingError('Unknown point series or category')
    si=names.index(t['series']);ci=cats.index(t['category']);values=c['series'][si]['values']
    if len(values)!=len(cats):raise BindingError('Point category/value lengths differ')
    if values[ci] is None:raise BindingReviewRequired('Cannot color a missing observation')
    _number(values[ci],'point observation')
    return c,si,ci

def _bound_result(binding, charts):
    if binding['property']=='chart_point_fill':
        _point_target(binding,charts);color=evaluate(binding.get('value'),charts)
        if not isinstance(color,str) or not re.fullmatch(r'#[0-9a-fA-F]{6}',color):raise BindingError('Point fill requires #RRGGBB')
        return color.upper()
    value=evaluate(binding.get('value'),charts) if 'value' in binding else None
    fields={k:evaluate(v,charts) for k,v in binding.get('fields',{}).items()}
    if 'value' in binding:fields['value']=value
    if binding['property'] in ('text','notes'):
        result=_format(binding['template'],fields) if 'template' in binding else value
        if not isinstance(result,str):result=str(result)
        return result
    value=_number(value,'width multiplier');allowed=binding.get('range',[0,1])
    if not isinstance(allowed,list) or len(allowed)!=2 or not allowed[0]<=value<=allowed[1]:raise BindingReviewRequired('Width multiplier outside declared range')
    return value

def _deck_shape(deck, selector):
    matches=[]
    for p in deck.get('pages',[]):
        if selector.get('page_id') and p.get('id')!=selector['page_id']:continue
        for c in p.get('components',[]):
            if c.get('type')=='primitives':
                for op in c.get('ops',[]):
                    if op.get('id')==selector['shape_name']:matches.append(op)
    if len(matches)!=1:raise BindingError('Target must resolve to exactly one primitive: '+str(selector))
    return matches[0]

def apply_initial_bindings(deck: dict, bindings: dict|None=None) -> dict:
    """Return a bound copy of a source deck, before native/SVG rendering.

    Uses source chart data, never page order. cell expressions intentionally fail
    here because source JSON is not an embedded workbook. Use category selectors.
    """
    result=copy.deepcopy(deck);result.pop('chart_binding_receipt',None);spec=bindings or result.get('chart_bindings',result.get('bindings'))
    if not spec:return result
    _validate(spec);charts={}
    for key,ref in spec['charts'].items():
        found=[c for p in result.get('pages',[]) if not ref.get('page_id') or p.get('id')==ref['page_id'] for c in p.get('components',[]) if c.get('type')=='chart' and c.get('id')==ref.get('chart_component_id',ref.get('shape_name'))]
        if len(found)!=1:raise BindingError('Chart reference must resolve exactly once: '+key)
        chart_spec=found[0]['spec'];data=chart_spec.get('data',{})
        if chart_spec.get('kind')=='waterfall' and chart_spec.get('native_waterfall'):
            from engine import native_waterfall_data
            data=native_waterfall_data(chart_spec)
        charts[key]={'categories':data.get('categories',data.get('periods',[])),'series':copy.deepcopy(data.get('series',[])),'component':found[0]}
    _review_checks(spec,charts)
    receipt=[]
    for i,b in enumerate(spec['bindings']):
        v=_bound_result(b,charts)
        if b['property']=='chart_point_fill':
            c,si,ci=_point_target(b,charts);t=b['target']
            c['component']['spec'].setdefault('point_colors',{}).setdefault(t['series'],{})[t['category']]=v
            receipt.append({'id':b.get('id',str(i)),'target':copy.deepcopy(t),'property':b['property'],'value':v})
            continue
        if b['property']=='notes':
            page=_notes_page(result.get('pages',[]),b['target']['page_id'],lambda p:p.get('id'));page['notes']=v
            receipt.append({'id':b.get('id',str(i)),'target':copy.deepcopy(b['target']),'property':'notes','value':v})
            continue
        op=_deck_shape(result,b['target'])
        if b['property']=='text':
            if op.get('kind')!='text':raise BindingError('Text binding target must be text')
            op['text']=v
        else:
            if 'base_width' in b:base=_number(b['base_width'],'base_width')
            elif 'base_shape' in b:base=_number(_deck_shape(result,b['base_shape'])['w'],'base shape width')
            else:raise BindingError('Width binding requires base_width(px) or base_shape')
            if base<0:raise BindingError('base_width cannot be negative')
            op['w']=base*v
        receipt.append({'id':b.get('id',str(i)),'target':copy.deepcopy(b['target']),'property':b['property'],'value':op['text'] if b['property']=='text' else op['w']})
    result['chart_binding_receipt']=receipt
    result['chart_bindings']=copy.deepcopy(spec)
    return result

def initial_binding_receipt(deck: dict, bindings: dict|None=None) -> list:
    """Recompute a source-bound receipt; do not trust an incoming receipt."""
    return apply_initial_bindings(deck,bindings).get('chart_binding_receipt',[])

def _page_name(slide):return slide._element.find(qn('p:cSld')).get('name','')

def _ppt_shape(prs, selector, require_chart=False):
    found=[]
    for slide in prs.slides:
        if selector.get('page_id') and _page_name(slide)!=selector['page_id']:continue
        for shape in slide.shapes:
            if shape.name==selector.get('shape_name',selector.get('chart_component_id')):
                if require_chart and not shape.has_chart:raise BindingError('Selected shape is not a native chart')
                found.append(shape)
    if len(found)!=1:raise BindingError('Shape must resolve exactly once: '+str(selector))
    return found[0]

def _metadata(prs):
    for rel in prs.part.rels.values():
        if rel.reltype==REL:return json.loads(rel.target_part.blob.decode('utf8'))
    return None

def attach_bindings(pptx, bindings: dict|None=None, deck: dict|None=None, out=None):
    """Attach declarative JSON metadata and stable page IDs to an existing PPTX."""
    prs=Presentation(pptx);spec=bindings or (deck or {}).get('chart_bindings',(deck or {}).get('bindings'))
    if not spec:raise BindingError('No bindings supplied')
    _validate(spec)
    if deck is not None:
        if len(prs.slides)!=len(deck['pages']):raise BindingError('Deck and PPTX slide counts differ')
        for page,slide in zip(deck['pages'],prs.slides):slide._element.find(qn('p:cSld')).set('name',page['id'])
    raw=json.dumps(spec,ensure_ascii=False,allow_nan=False).encode('utf8');existing=None
    for rel in prs.part.rels.values():
        if rel.reltype==REL:existing=rel.target_part;break
    if existing is not None:existing._blob=raw
    else:
        part=Part(PackURI('/ppt/slideMasterBindings.json'),'application/json',prs.part.package,raw);prs.part.relate_to(part,REL)
    target=Path(out or pptx);prs.save(target)
    return {'schema':SCHEMA,'attached':len(spec['bindings']),'output':str(target)}

def _range(ws_formula, ws_values, formula):
    if '!' not in formula:raise BindingError('Chart source must be an explicit sheet range')
    sheet,rng=formula.rsplit('!',1);sheet=sheet.strip("'").replace("''", "'")
    if '[' in sheet:raise BindingError('External workbook references are unsupported')
    if sheet not in ws_values.parent.sheetnames:raise BindingError('Chart refers to a missing worksheet')
    wf=ws_formula.parent[sheet];wv=ws_values.parent[sheet]
    try:cells=wv[rng]
    except Exception as exc:raise BindingError('Unsupported chart range: '+formula) from exc
    if not isinstance(cells,tuple):cells=((cells,),)
    if cells and not isinstance(cells[0],tuple):cells=(cells,)
    values=[]
    for row in cells:
        for cell in row:
            val=cell.value
            if val is None and wf[cell.coordinate].data_type=='f':raise BindingReviewRequired('Formula has no recalculated Excel cache: '+formula)
            values.append(val)
    return values

def _waterfall_contract(chart):
    for rel in chart.part.rels.values():
        if rel.reltype=='urn:slide-master:native-waterfall:v1':return json.loads(rel.target_part.blob.decode('utf8'))
    return None


def _check_waterfall(snapshot,wf,wv,contract):
    """Reconcile input literals, helper formulas, caches and cumulative domain."""
    from engine import native_waterfall_data, native_waterfall_formulas
    if contract.get('schema')!='slide-master/native-waterfall/v1':raise BindingError('Unknown native waterfall contract')
    plots=snapshot['shape'].chart.plots
    plot=plots[0]._element if len(plots)==1 else None
    grouping=plot.find(qn('c:grouping')) if plot is not None else None
    direction=plot.find(qn('c:barDir')) if plot is not None else None
    overlap=plot.find(qn('c:overlap')) if plot is not None else None
    if plot is None or plot.tag!=qn('c:barChart') or grouping is None or grouping.get('val')!='stacked' or direction is None or direction.get('val')!='col' or overlap is None or overlap.get('val')!='100':
        raise BindingReviewRequired('Native waterfall requires unchanged stacked-column chart type and 100% overlap')
    if snapshot['categories']!=contract['categories']:raise BindingReviewRequired('Native waterfall category edits require source rebuild')
    if 'Sheet1' not in wf.sheetnames:raise BindingError('Native waterfall Sheet1 is missing')
    sf=wf['Sheet1'];sv=wv['Sheet1'];cats=contract['categories'];inputs=[]
    for r in range(2,len(cats)+1):
        cell=sf[f'F{r}']
        if cell.data_type=='f':raise BindingReviewRequired('Native waterfall input cells must be numeric literals, not formulas')
        try:inputs.append(_number(cell.value,f'waterfall input F{r}'))
        except BindingError as exc:raise BindingReviewRequired(str(exc)) from exc
    spec={'kind':'waterfall','native_waterfall':True,'data':{'start':inputs[0],'changes':[{'name':c,'value':v} for c,v in zip(cats[1:-1],inputs[1:])],'start_label':cats[0],'end_label':cats[-1]},'value_min':0}
    if 'value_max' in contract:spec['value_max']=contract['value_max']
    try:model=native_waterfall_data(spec)
    except ValueError as exc:raise BindingReviewRequired(str(exc)) from exc
    expected={f'{col}{i+2}':v for col,s in zip('BCDE',model['series']) for i,v in enumerate(s['values'])}
    expected.update({f'G{i+2}':v for i,v in enumerate(model['cumulative'])});expected[f'F{len(cats)+1}']=model['cumulative'][-1]
    for cell,formula in native_waterfall_formulas(len(cats)).items():
        actual=sf[cell].value
        if not isinstance(actual,str) or actual.replace('$','').replace(' ','').upper()!=formula.upper():
            raise BindingReviewRequired('Native waterfall helper formula changed: '+cell)
        value=sv[cell].value
        if not isinstance(value,(int,float)) or isinstance(value,bool) or not math.isfinite(value) or not math.isclose(value,expected[cell],rel_tol=1e-10,abs_tol=1e-8):
            raise BindingReviewRequired('Native waterfall formula cache missing or stale: '+cell+'; calculate and save Excel first')
    if snapshot['series']!=model['series']:
        # Excel serialization can round the last binary digits.
        if len(snapshot['series'])!=4 or any(a['name']!=b['name'] or len(a['values'])!=len(b['values']) or any(x is None or not math.isclose(x,y,rel_tol=1e-10,abs_tol=1e-8) for x,y in zip(a['values'],b['values'])) for a,b in zip(snapshot['series'],model['series'])):
            raise BindingReviewRequired('Native waterfall chart ranges no longer match helper formulas')
    snapshot['axis_values']=[0]+model['cumulative']
    snapshot['native_waterfall']=True


def _chart_snapshot(shape):
    chart=shape.chart;part=chart.part;book_part=part.chart_workbook.xlsx_part
    if book_part is None:raise BindingError('Chart has no embedded Excel workbook')
    blob=book_part.blob;wv=load_workbook(io.BytesIO(blob),data_only=True);wf=load_workbook(io.BytesIO(blob),data_only=False)
    firstv=wv.active;firstf=wf.active;series=[];categories=None
    for ser in chart._chartSpace.findall('.//'+qn('c:ser')):
        if ser.find(qn('c:xVal')) is not None:raise BindingError('XY/scatter bindings need a dedicated X/Y source contract; not supported')
        val=ser.find(qn('c:val'))
        if val is None:raise BindingError('Only category chart series are supported')
        f=val.find('.//'+qn('c:f'))
        if f is None:raise BindingError('Chart values must reference embedded workbook cells')
        values=_range(firstf,firstv,f.text)
        for v in values:
            if v is not None:_number(v,'embedded chart observation')
        tx=ser.find(qn('c:tx'));name=''
        if tx is not None:
            nf=tx.find('.//'+qn('c:f'))
            if nf is not None:
                names=_range(firstf,firstv,nf.text);name=str(names[0])
            else:
                nv=tx.find(qn('c:v'));name=nv.text if nv is not None else ''
        cat=ser.find(qn('c:cat'));cf=cat.find('.//'+qn('c:f')) if cat is not None else None
        if cf is None:raise BindingError('Category chart must reference workbook categories')
        cats=_range(firstf,firstv,cf.text)
        if categories is None:categories=cats
        elif categories!=cats:raise BindingError('Series category ranges differ')
        if len(cats)!=len(values):raise BindingError('Category and series lengths differ')
        series.append({'name':name,'values':values})
    def cell_reader(address,sheet=None):
        if sheet is not None and sheet not in wv.sheetnames:raise BindingError('Unknown workbook sheet: '+str(sheet))
        sv=wv[sheet] if sheet else firstv;sf=wf[sheet] if sheet else firstf;v=sv[address].value
        if v is None and sf[address].data_type=='f':raise BindingReviewRequired('Cell formula needs Excel recalculation')
        return v
    snapshot={'categories':categories or [],'series':series,'cell_reader':cell_reader,'blob':blob,'shape':shape}
    contract=_waterfall_contract(chart)
    if contract:_check_waterfall(snapshot,wf,wv,contract)
    return snapshot

def _axis_check(snapshot, reference):
    shape=snapshot['shape'];vals=snapshot.get('axis_values',[_number(v) for s in snapshot['series'] for v in s['values'] if v is not None])
    if not vals:return
    axes=shape.chart._chartSpace.findall('.//'+qn('c:valAx'))
    for axis in axes:
        scaling=axis.find(qn('c:scaling'))
        if scaling is None:continue
        lo=scaling.find(qn('c:min'));hi=scaling.find(qn('c:max'))
        if lo is not None and min(vals)<float(lo.get('val'))-1e-8:raise BindingReviewRequired(f'{reference}: value below fixed axis minimum; redesign/review required')
        if hi is not None and max(vals)>float(hi.get('val'))+1e-8:raise BindingReviewRequired(f'{reference}: value above fixed axis maximum; redesign/review required')

def _replace_text_preserve_style(shape,text):
    if not shape.has_text_frame:raise BindingError('Text binding target has no text frame')
    tf=shape.text_frame
    styles={bytes(r._r.rPr.xml,'utf8') if r._r.rPr is not None else b'' for p in tf.paragraphs for r in p.runs}
    if len(styles)>1 and shape.text!=str(text):raise BindingReviewRequired('Mixed character styles require an explicit design refresh')
    # Keep the first paragraph/run style and paragraph properties. A binding
    # owns the whole text box; mixed character styling is not inferred.
    first=tf.paragraphs[0];ppr=copy.deepcopy(first._p.pPr) if first._p.pPr is not None else None
    run=next(iter(first.runs),None);rpr=copy.deepcopy(run._r.rPr) if run is not None and run._r.rPr is not None else None
    tf.clear()
    for i,line in enumerate(str(text).split('\n')):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph()
        if ppr is not None:
            old=p._p.pPr
            if old is not None:p._p.remove(old)
            p._p.insert(0,copy.deepcopy(ppr))
        r=p.add_run();r.text=line
        if rpr is not None:
            old=r._r.rPr
            if old is not None:r._r.remove(old)
            r._r.insert(0,copy.deepcopy(rpr))

def _refresh_cache_preserving_style(snapshot):
    """Update declared cache leaves only; never regenerate chart/workbook layout.

    Narrow opt-in: existing category charts, unchanged point counts and complete
    cache declarations. Preserves non-cache XML semantics, not ZIP byte identity.
    """
    from pptx.oxml.xmlchemy import OxmlElement
    chart=snapshot['shape'].chart
    nodes=chart._chartSpace.findall('.//'+qn('c:ser'))
    if len(nodes)!=len(snapshot['series']):
        raise BindingReviewRequired('Preserve-style refresh requires unchanged series topology')

    def cache(owner,values,numeric):
        if owner is None:raise BindingReviewRequired('Preserve-style refresh requires an existing cache')
        count=owner.find(qn('c:ptCount'))
        if count is None or count.get('val')!=str(len(values)):
            raise BindingReviewRequired('Preserve-style refresh requires unchanged point count')
        old=owner.findall(qn('c:pt'));indices=[]
        for point in old:
            raw=point.get('idx','')
            if not raw.isdigit() or int(raw)>=len(values) or point.find(qn('c:v')) is None:
                raise BindingReviewRequired('Preserve-style refresh found an invalid cache point')
            indices.append(int(raw))
        if len(set(indices))!=len(indices):raise BindingReviewRequired('Duplicate chart cache index')
        by_index=dict(zip(indices,old));new=[]
        for index,value in enumerate(values):
            if value is None:continue
            if numeric:value=format(_number(value,'numeric chart cache'),'.17g')
            else:value=str(value)
            point=copy.deepcopy(by_index[index]) if index in by_index else OxmlElement('c:pt')
            point.set('idx',str(index));leaf=point.find(qn('c:v'))
            if leaf is None:leaf=OxmlElement('c:v');point.append(leaf)
            leaf.text=value;new.append(point)
        position=min((owner.index(p) for p in old),default=owner.index(count)+1)
        for point in old:owner.remove(point)
        for offset,point in enumerate(new):owner.insert(position+offset,point)

    for node,series in zip(nodes,snapshot['series']):
        cache(node.find('./'+qn('c:val')+'/'+qn('c:numRef')+'/'+qn('c:numCache')),series['values'],True)
        cat=node.find(qn('c:cat'))
        if cat is None:raise BindingReviewRequired('Missing category cache')
        numeric=cat.find(qn('c:numRef')) is not None
        cache(cat.find('./'+qn('c:numRef' if numeric else 'c:strRef')+'/'+qn('c:numCache' if numeric else 'c:strCache')),snapshot['categories'],numeric)
        tx=node.find(qn('c:tx'))
        if tx is not None:
            ref=tx.find(qn('c:strRef'))
            if ref is not None:cache(ref.find(qn('c:strCache')),[series['name']],False)
            else:
                value=tx.find(qn('c:v'))
                if value is None:raise BindingReviewRequired('Unsupported series title cache')
                value.text=series['name']


def refresh_pptx(pptx, bindings=None, out=None, expected_source_sha256=None, preserve_chart_style=False):
    """Refresh caches and bindings from embedded workbooks, writing a new file.

    On missing values, absent formula caches, zero division, unsupported charts
    or fixed-axis overflow, raises before writing. Inputs remain untouched.
    """
    source=Path(pptx);target=Path(out) if out else source.with_name(source.stem+'-refreshed.pptx')
    if target.resolve()==source.resolve():raise BindingError('Refresh requires a distinct output path')
    if target.exists():raise BindingError('Output already exists; choose a new copy path')
    raw=source.read_bytes();before=hashlib.sha256(raw).hexdigest()
    if expected_source_sha256 is not None and expected_source_sha256!=before:raise BindingError('Stale source SHA256 mismatch')
    prs=Presentation(io.BytesIO(raw))
    if isinstance(bindings,(str,Path)):bindings=json.loads(Path(bindings).read_text(encoding='utf-8-sig'))
    spec=copy.deepcopy(bindings or _metadata(prs))
    native_shapes=[(sl,sh) for sl in prs.slides for sh in sl.shapes if sh.has_chart and _waterfall_contract(sh.chart)]
    if not spec and native_shapes:spec={'schema':SCHEMA,'charts':{},'bindings':[]}
    if spec:
        for i,(sl,sh) in enumerate(native_shapes):
            covered=any(_ppt_shape(prs,ref,True).chart.part is sh.chart.part for ref in spec['charts'].values())
            if not covered:spec['charts'][f'__native_waterfall_{i}']={'page_id':_page_name(sl),'shape_name':sh.name}
    _validate(spec);charts={}
    for key,ref in spec['charts'].items():
        shape=_ppt_shape(prs,ref,True);snap=_chart_snapshot(shape);_axis_check(snap,key);charts[key]=snap
    _review_checks(spec,charts)
    changes=[]
    # Evaluate all targets first. A failed expression cannot leave a partial output.
    prepared=[]
    for b in spec['bindings']:
        v=_bound_result(b,charts)
        if b['property']=='chart_point_fill':
            snap,si,ci=_point_target(b,charts);prepared.append((b,(snap['shape'],si,ci),v));continue
        if b['property']=='notes':
            slide=_notes_page(prs.slides,b['target']['page_id'],_page_name)
            prepared.append((b,slide,v));continue
        shape=_ppt_shape(prs,b['target'])
        if b['property']=='width':
            if 'base_width' in b:base=_number(b['base_width'],'base_width')*EMU_PER_PX
            elif 'base_shape' in b:base=_ppt_shape(prs,b['base_shape']).width
            else:raise BindingError('Width requires explicit base_width(px) or base_shape')
            if base<0:raise BindingError('Base width must be non-negative')
            v=round(base*v)
        prepared.append((b,shape,v))
    synced=set()
    for key,snap in charts.items():
        shape=snap['shape']
        if id(shape.chart.part) in synced:continue
        if preserve_chart_style:
            _refresh_cache_preserving_style(snap)
        else:
            data=CategoryChartData();data.categories=snap['categories']
            for s in snap['series']:data.add_series(s['name'],s['values'])
            shape.chart.replace_data(data)
        # replace_data refreshes chart caches. Restore the source workbook bytes
        # so formulas, formats and non-chart cells are not destroyed by regeneration.
        shape.chart.part.chart_workbook.update_from_xlsx_blob(snap['blob']);synced.add(id(shape.chart.part))
    for b,shape,v in prepared:
        if b['property']=='notes':
            tf=shape.notes_slide.notes_text_frame
            if tf is None:raise BindingError('Notes body placeholder unavailable')
            previous=tf.text;tf.text=v
            changes.append({'id':b.get('id'),'page_id':b['target']['page_id'],'property':'notes','before':previous,'after':v});continue
        if b['property']=='chart_point_fill':
            shape,si,ci=shape;point=shape.chart.series[si].points[ci]
            # Point._element is the entire series, not this point's fill.
            dpt=next((d for d in shape.chart.series[si]._element.findall(qn('c:dPt')) if d.find(qn('c:idx')).get('val')==str(ci)),None)
            sp=dpt.find(qn('c:spPr')) if dpt is not None else None
            fill=next((e for e in sp if e.tag in {qn('a:'+k) for k in ('solidFill','noFill','gradFill','blipFill','pattFill','grpFill')}),None) if sp is not None else None
            previous={'type':fill.tag.rsplit('}',1)[-1] if fill is not None else 'inherited'}
            if fill is not None and fill.tag==qn('a:solidFill') and len(fill):
                previous.update(color_type=fill[0].tag.rsplit('}',1)[-1],color=fill[0].get('val'))
            point.format.fill.solid();point.format.fill.fore_color.rgb=RGBColor.from_string(v[1:])
        elif b['property']=='text':
            previous=shape.text;_replace_text_preserve_style(shape,v)
        else:previous=shape.width;shape.width=v
        changes.append({'id':b.get('id'),'shape_name':shape.name,'property':b['property'],'before':previous,'after':v})
    target.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(prefix='.'+target.stem+'-',suffix='.pptx',dir=target.parent);os.close(fd);warnings=[]
    try:
        prs.save(tmp)
        Presentation(tmp)  # Verify complete package is readable before committing.
        if before!=hashlib.sha256(source.read_bytes()).hexdigest():raise BindingError('Input file unexpectedly changed')
        if target.exists():raise BindingError('Output already exists; choose a new copy path')
        # Keep no-clobber semantics even when Windows denies hard links.
        # Windows rename fails if the target appeared meanwhile. POSIX rename can replace it.
        try:
            try:
                os.link(tmp, target)
            except PermissionError as error:
                if os.name != "nt" or getattr(error, "winerror", None) != 5:
                    raise
                os.rename(tmp, target)
        except OSError as exc:raise BindingError('Cannot publish without overwriting: '+str(exc)) from exc
    finally:
        try:
            if os.path.exists(tmp):os.unlink(tmp)
        except OSError as exc:warnings.append({'code':'temporary_cleanup_failed','path':tmp,'message':str(exc)})
    return {'schema':SCHEMA,'status':'pass','source':str(source),'output':str(target),'source_sha256':before,'output_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'charts_refreshed':len(synced),'bindings_updated':len(changes),'changes':changes,'automatic_office_event':False,'requires_visual_review':True,'preserve_chart_style':bool(preserve_chart_style),'warnings':warnings}

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('pptx');ap.add_argument('--bindings');ap.add_argument('--out');ap.add_argument('--report');ap.add_argument('--expected-source-sha256');ap.add_argument('--preserve-chart-style',action='store_true');a=ap.parse_args()
    # Reports are outputs too: validate before changing or creating any PPTX.
    report=Path(a.report) if a.report else None
    if report is not None:
        destination=Path(a.out) if a.out else Path(a.pptx).with_name(Path(a.pptx).stem+'-refreshed.pptx')
        try:
            if report.exists() or report.is_symlink():
                raise BindingError('Report already exists; choose a new report path')
            if report.resolve()==destination.resolve():
                raise BindingError('Report and PPTX output must have distinct paths')
        except (BindingError,OSError) as exc:
            print(json.dumps({'status':'fail','message':str(exc)},ensure_ascii=False));return 2
    try:r=refresh_pptx(a.pptx,a.bindings,a.out,a.expected_source_sha256,preserve_chart_style=a.preserve_chart_style)
    except BindingReviewRequired as exc:r={'status':'review_required','message':str(exc)};code=3
    except BindingError as exc:r={'status':'fail','message':str(exc)};code=2
    else:code=0
    text=json.dumps(r,ensure_ascii=False,indent=2)
    if report is not None:
        try:
            with report.open('x',encoding='utf8') as stream:stream.write(text)
        except OSError as exc:
            print(json.dumps({'status':'fail','message':'Report could not be created: '+str(exc),'refresh_result':r},ensure_ascii=False));return 2
    print(text);return code
if __name__=='__main__':raise SystemExit(main())
