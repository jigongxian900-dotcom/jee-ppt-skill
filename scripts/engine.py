"""Slide Master internal scene compiler. No third-party Skill imports or runtime adapters."""
import copy, math

VECTOR_CHART_KINDS = frozenset(('waterfall','dumbbell','bullet','combo','distribution','bump','gantt','radar','heatmap','funnel','pareto','sankey','treemap','butterfly','gauge','histogram','bubble','matrix2x2','progress','sunburst','stacked','calendar_heat','candlestick','parallel','violin','ridgeline','jitter','stream','pictorial','spectrum','waffle','chord'))


def finite(v):
    return isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v)


def vector_chart_output(spec):
    kind = spec.get("kind")
    if kind == "line" and spec.get("presentation") in ("direct", "paired"):
        return True
    return kind in VECTOR_CHART_KINDS and not (kind == "waterfall" and spec.get("native_waterfall"))


def nested_column_gaps(spec):
    """Return per-plot gaps for a reference column behind an observed column."""
    if 'nested_gap_width' not in spec:
        return None
    background = spec.get('gap_width', 70)
    foreground = spec['nested_gap_width']
    series = spec.get('data', {}).get('series', [])
    if spec.get('kind') != 'column' or len(series) != 2 or 'grouping' in spec:
        raise ValueError('Nested columns require a reference series and an observed series')
    if any(not finite(gap) or int(gap) != gap for gap in (background, foreground)):
        raise ValueError('Nested column gaps must be integers')
    if not 0 <= background < foreground <= 500:
        raise ValueError('Nested columns need a larger gap for the foreground plot')
    bounds = spec.get('value_min', 0), spec.get('value_max', 0)
    if not all(finite(value) for value in bounds) or bounds[0] > 0 or bounds[1] < 0:
        raise ValueError('Nested columns require a value axis that includes zero')
    return int(background), int(foreground)


def scatter_domain(spec):
    """Return a checked X domain and paired points for both preview and Office."""
    groups = []
    for series in spec.get("data", {}).get("series", []):
        x_values, y_values = series.get("x", []), series.get("values", [])
        if len(x_values) != len(y_values):
            raise ValueError("Scatter X and Y must have the same length")
        pairs = [(x, y) for x, y in zip(x_values, y_values) if x is not None and y is not None]
        if not pairs or any(not finite(x) or not finite(y) for x, y in pairs):
            raise ValueError("Scatter needs finite, paired X and Y observations")
        groups.append(pairs)
    if not groups:
        raise ValueError("Scatter needs at least one series")
    minimum = min(x for pairs in groups for x, _ in pairs)
    maximum = max(x for pairs in groups for x, _ in pairs)
    lo, hi = spec.get("x_min", minimum), spec.get("x_max", maximum if maximum > minimum else minimum + 1)
    if not finite(lo) or not finite(hi) or not lo < hi or lo > minimum or hi < maximum:
        raise ValueError("Scatter X range must contain all paired observations")
    step = spec.get("x_major_unit")
    if step is not None and (not finite(step) or step <= 0 or (hi-lo)/step > 100):
        raise ValueError("Scatter x_major_unit must be positive and yield at most 101 ticks")
    if spec.get("scatter_mode", "lines") not in ("lines", "markers"):
        raise ValueError("scatter_mode must be lines or markers")
    return lo, hi, groups


def native_waterfall_data(spec):
    """Bounded, nonnegative-cumulative waterfall as native stacked columns.

    This is not Office's dedicated waterfall chart type. The four helper series
    are also the public binding series: base, increase, decrease, total.
    """
    if spec.get('kind')!='waterfall' or spec.get('native_waterfall') is not True:
        raise ValueError('Native waterfall requires kind=waterfall and native_waterfall=true')
    d=spec.get('data',{})
    if not isinstance(d,dict):raise ValueError('native waterfall data must be an object')
    start=d.get('start');changes=d.get('changes')
    if not finite(start) or not isinstance(changes,list) or not changes:
        raise ValueError('native waterfall requires finite start and non-empty changes')
    if any(not isinstance(z,dict) or not finite(z.get('value')) for z in changes):
        raise ValueError('native waterfall changes must contain finite values')
    cats=[d.get('start_label','起点')]+[z.get('name',f'变化{i+1}') for i,z in enumerate(changes)]+[d.get('end_label','终点')]
    if any(not isinstance(c,str) or not c.strip() for c in cats) or len(set(cats))!=len(cats):
        raise ValueError('native waterfall requires unique non-empty category labels')
    inputs=[start]+[z['value'] for z in changes];cumulative=[start]
    for v in inputs[1:]:cumulative.append(cumulative[-1]+v)
    if any(not finite(v) for v in cumulative) or min(cumulative)<0:
        raise ValueError('native waterfall supports nonnegative cumulative values only')
    end=cumulative[-1]
    if 'end' in d and (not finite(d['end']) or not math.isclose(end,d['end'],rel_tol=1e-9,abs_tol=1e-9)):
        raise ValueError('native waterfall end does not reconcile')
    lo=spec.get('value_min',0);hi=spec.get('value_max')
    if not finite(lo) or lo!=0 or (hi is not None and (not finite(hi) or hi<=0 or max(cumulative)>hi)):
        raise ValueError('native waterfall axis must start at zero and contain all cumulative values')
    decimals=spec.get('value_decimals',0)
    if type(decimals) is not int or not 0<=decimals<=6:raise ValueError('waterfall value_decimals must be 0..6')
    for option in ('show_start_label', 'show_end_label'):
        if type(spec.get(option, True)) is not bool:
            raise ValueError(f'waterfall {option} must be boolean')
    unsupported=('point_colors','data_label_points','colors','data_label_number_format','line_width','marker_size','axis_min','axis_max')
    if any(k in spec for k in unsupported) or any('color' in z for z in changes):
        raise ValueError('native waterfall uses semantic waterfall_colors, not point/series overrides')
    if spec.get('legend',False) or spec.get('overlap',100)!=100:
        raise ValueError('native waterfall requires legend=false and overlap=100')
    if spec.get('data_label_position','center') not in ('center','inside_end'):
        raise ValueError('native waterfall labels support center or inside_end only')
    if 'native_waterfall' in spec and type(spec['native_waterfall']) is not bool:
        raise ValueError('native_waterfall must be boolean')
    base=[0]+[min(a,b) for a,b in zip(cumulative,cumulative[1:])]+[0]
    inc=[0]+[max(v,0) for v in inputs[1:]]+[0]
    dec=[0]+[max(-v,0) for v in inputs[1:]]+[0]
    total=[start]+[0]*len(changes)+[end]
    return {'categories':cats,'series':[{'name':n,'values':v} for n,v in zip(('base','increase','decrease','total'),(base,inc,dec,total))],
            'inputs':inputs,'cumulative':cumulative+[end]}


def native_waterfall_formulas(count):
    """Fixed-category workbook contract; F2:F<count> are the only input cells."""
    result={};last=count+1
    for r in range(2,last+1):
        endpoint=r in (2,last)
        result[f'B{r}']='=0' if endpoint else f'=MIN(G{r-1},G{r})'
        result[f'C{r}']='=0' if endpoint else f'=MAX(F{r},0)'
        result[f'D{r}']='=0' if endpoint else f'=MAX(-F{r},0)'
        result[f'E{r}']=f'=G{r}' if endpoint else '=0'
        result[f'G{r}']='=F2' if r==2 else f'=G{r-1}' if r==last else f'=G{r-1}+F{r}'
    result[f'F{last}']=f'=G{last}'
    return result

def point_colors(spec,categories,series):
    """Resolve optional category highlights without changing quantitative geometry."""
    mapping=spec.get('point_colors',{})
    if not mapping:return {}
    import re
    if spec.get('kind') not in ('bar','column') or not isinstance(mapping,dict):raise ValueError('point_colors requires a bar/column mapping')
    names={s.get('name','Series') for s in series};cats=set(map(str,categories))
    for name,values in mapping.items():
        if name not in names or not isinstance(values,dict):raise ValueError('point_colors references an unknown series')
        if any(str(cat) not in cats or not isinstance(color,str) or not re.fullmatch(r'#[0-9a-fA-F]{6}',color) for cat,color in values.items()):raise ValueError('point_colors requires known categories and #RRGGBB colors')
    return mapping


def kpi_status(actual,target=None,direction='higher',baseline=None,interval=None):
    if direction not in ('higher','lower','range','neutral'): raise ValueError('Unknown KPI direction')
    if any(v is not None and not finite(v) for v in (actual,target,baseline)): raise ValueError('KPI values must be finite or missing')
    if interval is not None and (len(interval)!=2 or not all(finite(v) for v in interval) or interval[0]>interval[1]): raise ValueError('Invalid target interval')
    out={'actual':actual,'target':target,'direction':direction,'met':None,'difference':None,'attainment':None,'improvement':None}
    if actual is None:return out
    if direction=='range':
        if interval is None:raise ValueError('range direction requires interval')
        out.update(met=interval[0]<=actual<=interval[1],interval=interval,outside=max(interval[0]-actual,actual-interval[1],0))
    elif target is not None:
        out['difference']=actual-target
        if direction!='neutral':out['met']=actual>=target if direction=='higher' else actual<=target
        if direction=='higher' and target>0 and actual>=0:out['attainment']=actual/target
    if baseline is not None and target is not None and target!=baseline:out['improvement']=(actual-baseline)/(target-baseline)
    return out


def path_commands(op):
    """Validate absolute M/L/C/Q/Z commands. Legacy points are not changed."""
    if 'commands' not in op:return None
    if 'points' in op:raise ValueError('path requires commands or points, not both')
    cmds=op['commands'];arity={'M':2,'L':2,'C':6,'Q':4,'Z':0}
    if not isinstance(cmds,(list,tuple)) or not cmds:raise ValueError('path commands must be non-empty')
    active=False;drawn=False;segments=0
    for cmd in cmds:
        if not isinstance(cmd,(list,tuple)) or not cmd or not isinstance(cmd[0],str) or cmd[0] not in arity:
            raise ValueError('path command must be M/L/C/Q/Z')
        tag=cmd[0]
        if len(cmd)!=arity[tag]+1 or any(not finite(v) for v in cmd[1:]):
            raise ValueError('path command has invalid arity or non-finite coordinates')
        if tag=='M':
            if active and op.get('fill'):raise ValueError('filled path subpaths require explicit Z')
            active=True;drawn=False
        elif not active:raise ValueError('path subpath requires M before drawing')
        elif tag=='Z':
            if not drawn:raise ValueError('path cannot close an empty subpath')
            active=False
        else:drawn=True;segments+=1
    if not segments:raise ValueError('path requires at least one drawing segment')
    if active and op.get('fill'):raise ValueError('filled path requires explicit Z')
    return cmds


def translate(ops,x,y):
    result=copy.deepcopy(ops)
    for op in result:
        if 'commands' in op:
            path_commands(op)
            op['commands']=[[c[0]]+[v+(x if j%2==0 else y) for j,v in enumerate(c[1:])] for c in op['commands']]
        elif 'points' in op:op['points']=[[a+x,b+y] for a,b in op['points']]
        else:op['x']+=x;op['y']+=y
    return result


def _text(i,text,x,y,w,h,size,color,bold=False,align='left',font=None,italic=False):
    out={'id':i,'kind':'text','text':str(text),'x':x,'y':y,'w':w,'h':h,'size':size,'color':color,'bold':bold,'align':align,'italic':italic}
    if font:out['font']=font
    return out

def _rect(i,x,y,w,h,color):return {'id':i,'kind':'rect','x':x,'y':y,'w':w,'h':h,'color':color}

def _line(i,x1,y1,x2,y2,color,width=2):return {'id':i,'kind':'path','points':[[x1,y1],[x2,y2]],'color':color,'width':width,'fill':None}

def _kpi(spec,at,palette):
    if spec.get('presentation')=='card':
        from kpi_card_ops import render_card
        return render_card(spec,at,palette)
    x,y=at; w=470; ops=[]; title=spec.get('title','指标'); value=spec.get('value'); unit=spec.get('unit',''); color=palette if isinstance(palette,str) and palette.startswith('#') else '#C8102E'
    ops += [_text('title',title,x,y,w,34,22,'#333333',True),_text('value','—' if value is None else f'{value:g}{unit}',x,y+48,w,76,52,color,True)]
    target=spec.get('target',spec.get('threshold'))
    if target is not None:
        status=kpi_status(value,target,spec.get('direction','higher'),spec.get('baseline'),spec.get('interval'))
        actual='缺失' if value is None else f'{value:g} {unit}'.strip(); label=spec.get('target_label','目标')
        ops.append(_text('status',f'{actual} / {label} {target:g} {unit}  '+('达成' if status['met'] else '未达成' if status['met'] is False else '待核'),x,y+132,w,32,16,'#555555'))
        if spec.get('direction','higher')=='higher' and target>0:
            track=420; frac=0 if value is None else max(0,min(float(value)/float(target),1.25)); ops.append(_rect('track',x,y+178,track,12,'#E8E8E8'));ops.append(_rect('progress',x,y+178,track*frac,12,color));ops.append(_line('target-mark',x+track,y+170,x+track,y+198,'#333333',2))
    for op in ops:op['id']=f"{spec.get('id','kpi')}--{op['id']}"
    return ops



def doughnut_hole_size(spec):
    percent = spec.get('hole_size', 50)
    if 'hole_size' in spec and spec.get('kind') != 'doughnut':
        raise ValueError('hole_size requires a doughnut chart')
    if type(percent) is not int or not 10 <= percent <= 90:
        raise ValueError('hole_size must be an integer from 10 through 90')
    return percent


def _circular_chart_preview(spec, at):
    """Bounded circular preview: same clockwise values and hole as native Office.
    Labels/legends need explicit native parity; never silently draw a line chart.
    """
    data=spec.get('data',{}); series=data.get('series',[]); cats=data.get('categories',[])
    if not series or (spec['kind']=='pie' and len(series)!=1):
        raise ValueError('pie requires one series; doughnut needs at least one ring')
    rings=[item.get('values',[]) for item in series]
    for vals in rings:
        if not vals or len(vals)!=len(cats) or any(not finite(v) or v<0 for v in vals) or sum(vals)<=0:
            raise ValueError('circular preview requires nonnegative finite values and positive total in each ring')
    if spec.get('legend',True) or spec.get('data_labels',False):
        raise ValueError('circular HTML preview currently requires legend=false and data_labels=false')
    w=spec.get('width',1600);h=spec.get('height',900)
    pa=spec.get('plot_area',dict(x=0,y=0,w=1,h=1))
    if any(not finite(pa.get(k)) for k in ('x','y','w','h')) or pa['w']<=0 or pa['h']<=0:
        raise ValueError('invalid circular plot_area')
    cx=at[0]+w*(pa['x']+pa['w']/2);cy=at[1]+h*(pa['y']+pa['h']/2)
    radius=min(w*pa['w'],h*pa['h'])/2
    if radius<=0:raise ValueError('invalid circular chart size')
    hole=radius*doughnut_hole_size(spec)/100 if spec['kind']=='doughnut' else 0
    if spec['kind']=='pie' and 'hole_size' in spec:
        doughnut_hole_size(spec)
    thickness=(radius-hole)/len(rings)
    colors=spec.get('colors') or ['#C8102E','#4472C4','#FFC000','#70AD47','#7030A0']
    if not isinstance(colors,list) or not colors:raise ValueError('circular colors must be a list')
    def point(r,t):return [cx+r*math.cos(t),cy+r*math.sin(t)]
    def arc(r,start,end):
        n=max(1,math.ceil(abs(end-start)/(math.pi/4)));result=[]
        for j in range(n):
            a=start+(end-start)*j/n;b=start+(end-start)*(j+1)/n;k=4/3*math.tan((b-a)/4)
            u=point(r,a);v=point(r,b)
            result.append(['C',u[0]-k*r*math.sin(a),u[1]+k*r*math.cos(a),v[0]+k*r*math.sin(b),v[1]-k*r*math.cos(b),*v])
        return result
    ops=[]
    for ring, vals in enumerate(rings):
        inner=hole+ring*thickness
        outer=inner+thickness
        start=-math.pi/2
        total=sum(vals)
        for i,v in enumerate(vals):
            end=start+2*math.pi*v/total
            if v:
                cmds=[['M',*point(outer,start)]]+arc(outer,start,end)
                if inner:cmds += [['L',*point(inner,end)]]+arc(inner,end,start)
                else:cmds += [['L',cx,cy]]
                cmds += [['Z']]
                color=colors[i%len(colors)]
                name=f'sector-{i}' if len(rings)==1 else f'ring-{ring}-sector-{i}'
                ops.append({'id':name,'kind':'path','commands':cmds,'fill':color,'color':color,'width':0})
            start=end
    return ops

def percent_bar_rows(spec):
    """Validate percent-bar options and return validated rows in workbook order."""
    if spec.get('kind')!='bar' or spec.get('grouping')!='percent_stacked':
        raise ValueError('grouping supports only percent_stacked bar')
    if spec.get('legend',False) or spec.get('data_labels',False):
        raise ValueError('percent_stacked bar uses direct editable labels and no legend')
    if any(k in spec for k in ('value_min','value_max','value_major_unit','overlap','point_colors','data_label_points')):
        raise ValueError('percent_stacked bar uses the full 0–100% scale and fixed overlap')
    data=spec.get('data',{})
    categories=data.get('categories',[])
    series=data.get('series',[])
    if not categories or not series or any(len(s.get('values',[]))!=len(categories) for s in series):
        raise ValueError('100% stacked bar requires categories and complete series')
    rows=list(zip(*(s['values'] for s in series),strict=True))
    if any(any(not finite(v) or v<0 for v in values) or sum(values)<=0 for values in rows):
        raise ValueError('100% stacked rows require nonnegative data and a positive total')
    return rows


def _percent_bar_preview(spec, at):
    """Read each native 100% stacked row on a shared 0–100% scale."""
    rows=percent_bar_rows(spec)
    colors=spec.get('colors',['#861A32','#C8102E','#F2A9B7','#6F7075'])
    width,height=spec['width'],spec['height']
    plot=spec.get('plot_area',{'x':0,'y':0,'w':1,'h':1})
    x,y=at[0]+width*plot['x'],at[1]+height*plot['y']
    plot_width=width*plot['w']
    slot=height*plot['h']/len(rows)
    bar_height=slot/(1+spec.get('gap_width',150)/100)
    ops=[]
    for index,values in enumerate(rows):
        left=x
        row_y=y+slot*(len(rows)-index-.5)-bar_height/2
        total=sum(values)
        for j,value in enumerate(values):
            segment=plot_width*value/total
            if value:
                ops.append(dict(id=f'bar-{index}-{j}',kind='rect',x=left,y=row_y,
                                w=segment,h=bar_height,color=colors[j%len(colors)]))
            left+=segment
    return ops


def compact_table_model(spec):
    """Resolve a dashboard grid once for the native table and its page preview."""
    data = spec.get('data', {})
    cols, rows = data.get('columns', []), data.get('rows', [])
    width, height = spec['width'], spec['height']
    weights = spec.get('column_weights', [1] * (len(cols) + 1))
    if not cols or len(weights) != len(cols) + 1 or any(
        isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v <= 0 for v in weights
    ):
        raise ValueError('Compact table requires one positive column weight per visible column')
    if not all(math.isfinite(v) and v > 0 for v in (width, height)):
        raise ValueError('Compact table requires positive width and height')
    row_height = height / (len(rows) + 1)
    body_size = spec.get('font_size', 17)
    if not 8 <= body_size <= row_height * .7:
        raise ValueError('Compact table font size exceeds the cell height')
    widths = [width * w / sum(weights) for w in weights]
    values = [[data.get('row_label', '')] + [c.get('label', c['id']) for c in cols]]
    for row in rows:
        values.append([row.get('name', '')] + [row.get('values', {}).get(c['id']) for c in cols])
    signed_column = spec.get('signed_column')
    column_ids = [c['id'] for c in cols]
    if signed_column is not None and signed_column not in column_ids:
        raise ValueError('Compact table signed_column must name a data column')
    signed_index = column_ids.index(signed_column) + 1 if signed_column is not None else -1
    colors = [[spec.get('text_color', '#202B32')] * len(values[0]) for _ in values]
    if signed_index > 0:
        for j, row in enumerate(values[1:], 1):
            value = str(row[signed_index])
            if value.startswith(('-', '−')):
                colors[j][signed_index] = '#8F233D'
            elif value.startswith('+'):
                colors[j][signed_index] = '#35654C'
    fills = [spec.get('header_fill', '#EFE1E4')] + [row.get('fill', '#F0DCE1' if row.get('total') else
                                  '#FFFFFF' if i % 2 else '#F8F5F2') for i, row in enumerate(rows)]
    microbars = spec.get('microbars', False)
    if microbars and signed_index < 0:
        raise ValueError('Compact table microbars need a signed_column')
    span = min(29, widths[signed_index] * .18) if microbars else 0
    reserve = 2 * span + 13 if microbars else 0
    if microbars and widths[signed_index] - reserve < 3 * body_size:
        raise ValueError('Compact table signed column needs room for both value and microbar')
    bar_values = [None] * len(values)
    if microbars:
        for j, row in enumerate(values[1:], 1):
            raw = row[signed_index]
            if raw in (None, '', '—'):
                continue
            value = float(str(raw).replace('−','-').replace(',','').removesuffix('%'))
            if not math.isfinite(value):
                raise ValueError('Compact table microbar values must be finite')
            bar_values[j] = value
    scale = max((abs(v) for v in bar_values if v is not None), default=0) or 1
    bar_pads = [0 if v is None else span+13+span*abs(min(v,0))/scale for v in bar_values]
    return {
        'widths': widths, 'row_height': row_height, 'font_size': body_size,
        'values': [['—' if v is None else str(v) for v in row] for row in values],
        'fills': fills, 'colors': colors, 'bold_rows': {0, *(i for i, row in enumerate(rows, 1) if row.get('total'))},
        'font': spec.get('font', 'Microsoft YaHei'),
        'signed_index': signed_index, 'bar_span': span, 'bar_pads': bar_pads,
        'bar_values': bar_values, 'bar_scale': scale,
        'row_markers': [None] + [row.get('marker_color') for row in rows],
    }


def compact_table_marks(table, x, y, prefix):
    """Place editable graphics against the exact cell grid used for the numbers."""
    row_h = table['row_height']
    for j, marker in enumerate(table['row_markers']):
        if marker:
            yield _rect(f'{prefix}-market-{j}', x+4, y+j*row_h+row_h*.24, 5, row_h*.52, marker)
    if not table['bar_span']:
        return
    span = table['bar_span']
    axis = x + sum(table['widths'][:table['signed_index']+1]) - span - 6
    for j, value in enumerate(table['bar_values']):
        if value is None:
            continue
        mid = y + (j+.5)*row_h
        yield _rect(f'{prefix}-zero-{j}', axis-.5, mid-6, 1, 12, '#BCB0AD')
        if value:
            extent = span*value/table['bar_scale']
            color = '#A1304A' if value < 0 else '#4B8067'
            yield _rect(f'{prefix}-bar-{j}', axis+min(0,extent), mid-3.6, abs(extent), 7.2, color)


def category_label_interval(spec):
    """Space the axis labels independently from the number of data points."""
    interval = spec.get('category_label_interval', 1)
    if type(interval) is not int or interval < 1:
        raise ValueError('category_label_interval must be a positive integer')
    if 'category_label_interval' in spec and spec.get('kind') not in ('bar', 'column', 'line', 'area'):
        raise ValueError('category_label_interval requires a category axis')
    return interval


def _direct_line_ops(spec, at):
    """Project the source series into the declared box and label actual marks."""
    import re

    data = spec.get("data", {})
    periods = data.get("periods", data.get("categories", []))
    series = data.get("series", [])
    if not isinstance(periods, list) or len(periods) < 2 or not isinstance(series, list) or len(series) != 1:
        raise ValueError("A direct line needs two or more ordered periods and one series")
    period_labels = [str(period) for period in periods]
    if any(not label.strip() for label in period_labels) or len(set(period_labels)) != len(periods):
        raise ValueError("Direct-line period labels must be non-empty and distinct")
    values = series[0].get("values", [])
    if len(values) != len(periods) or any(v is not None and not finite(v) for v in values):
        raise ValueError("A direct line needs one finite number or null for every period")
    present = [v for v in values if v is not None]
    if not present:
        raise ValueError("A direct line needs an observed value")
    lo, hi = spec.get("value_min"), spec.get("value_max")
    if not finite(lo) or not finite(hi) or hi <= lo or not finite(hi - lo) or any(v < lo or v > hi for v in present):
        raise ValueError("Direct-line bounds must be finite, increasing, and contain every observed value")

    w, h = spec.get("width"), spec.get("height")
    line_width = spec.get("line_width", 2.5)
    marker = spec.get("marker_size", 10)
    value_size = spec.get("data_label_size", 28)
    period_size = spec.get("axis_font_size", 18)
    if not all(finite(v) and v > 0 for v in (w, h, line_width, marker, value_size, period_size)):
        raise ValueError("Direct-line plot and type dimensions must be positive and finite")
    color = spec.get("line_color", "#FFFFFF")
    label_color = spec.get("data_label_color", color)
    period_color = spec.get("label_color", label_color)
    halo = spec.get("halo_color")
    palette = [color, label_color, period_color] + ([halo] if halo is not None else [])
    if not all(isinstance(v, str) and re.fullmatch(r"#[0-9A-Fa-f]{6}", v) for v in palette):
        raise ValueError("Direct-line colors must use #RRGGBB")
    fmt_prefix, fmt_suffix = spec.get("value_prefix", ""), spec.get("value_suffix", "")
    if not isinstance(fmt_prefix, str) or not isinstance(fmt_suffix, str):
        raise ValueError("Direct-line value prefix and suffix must be text")
    x, y = at
    stride = w / (len(values) - 1)
    lines, labels = [], []
    previous = None
    font = spec.get("font")
    label_width = max(36, stride * 0.88)
    for i, (period, value) in enumerate(zip(period_labels, values)):
        if value is None:
            previous = None
            continue
        px = x + stride * i
        py = y + h * ((hi - value) / (hi - lo))
        if previous is not None:
            start_x, start_y = previous
            if halo:
                lines.append(_line(f"halo-{i}", start_x, start_y, px, py, halo, line_width + 2))
            lines.append(_line(f"segment-{i}", start_x, start_y, px, py, color, line_width))
        previous = (px, py)
        text_value = str(value)
        if isinstance(value, float) and value.is_integer():
            text_value = str(int(value))
        text_value = fmt_prefix + text_value + fmt_suffix
        if halo:
            rim = marker + 3
            labels.append({"id": f"point-halo-{i}", "kind": "dot", "x": px-rim/2, "y": py-rim/2,
                           "w": rim, "h": rim, "color": halo})
        labels.append({"id": f"point-{i}", "kind": "dot", "x": px-marker/2, "y": py-marker/2,
                       "w": marker, "h": marker, "color": color})
        adjacent = values[max(0, i-1):i] + values[i+1:i+2]
        nearby_peak = max([value] + [v for v in adjacent if v is not None])
        half_text_width = min(label_width/2, max(len(text_value)*value_size, len(period)*period_size)*0.35)
        line_rise = h * ((nearby_peak-value)/(hi-lo)) * half_text_width/stride
        baseline = py - max(marker/2, line_rise) - 10
        label_x = px - label_width / 2
        labels.append(_text(f"period-{i}", period, label_x, baseline-value_size-period_size-6,
                            label_width, period_size+4, period_size, period_color, False, "center", font))
        labels.append(_text(f"value-{i}", text_value, label_x, baseline-value_size,
                            label_width, value_size+4, value_size, label_color, True, "center", font))
    return lines + labels


def _paired_line_ops(spec, at):
    """Draw two measured series over one date rail, with labels on the outer sides."""
    import re

    data = spec.get("data", {})
    periods = data.get("categories", [])
    series = data.get("series", [])
    if not isinstance(periods, list) or len(periods) < 2 or any(not isinstance(p, str) or not p.strip() for p in periods):
        raise ValueError("A paired line needs two or more ordered period labels")
    if (len(set(periods)) != len(periods) or not isinstance(series, list) or len(series) != 2
            or any(not isinstance(track, dict) for track in series)):
        raise ValueError("A paired line needs distinct periods and two series")

    lo, hi = spec.get("value_min"), spec.get("value_max")
    if not finite(lo) or not finite(hi) or hi <= lo or not finite(hi - lo):
        raise ValueError("A paired line needs a finite shared value domain")
    values = [track.get("values", []) for track in series]
    for track in values:
        if not isinstance(track, list) or len(track) != len(periods) or all(v is None for v in track):
            raise ValueError("Each paired line series needs observations and one entry per period")
        if any(v is not None and (not finite(v) or not lo <= v <= hi) for v in track):
            raise ValueError("Paired line values must fit the shared value domain")

    width, height = spec.get("width"), spec.get("height")
    marker = spec.get("marker_size", 7)
    line_width = spec.get("line_width", 2.8)
    data_size = spec.get("data_label_size", 18)
    axis_size = spec.get("axis_font_size", 17)
    if any(not finite(v) or v <= 0 for v in (width, height, marker, line_width, data_size, axis_size)):
        raise ValueError("Paired line plot and type dimensions must be positive and finite")
    decimals = spec.get("value_decimals", 0)
    if type(decimals) is not int or not 0 <= decimals <= 6:
        raise ValueError("Paired line value_decimals must be 0..6")
    end_labels = spec.get("end_labels", False)
    if type(end_labels) is not bool:
        raise ValueError("Paired line end_labels must be boolean")
    if end_labels and any(not isinstance(track.get("name"), str) or not track["name"].strip() for track in series):
        raise ValueError("Paired line end labels need both series names")
    colors = spec.get("colors", ["#646A73", "#781B35"])
    axis_color = spec.get("label_color", "#555861")
    band_color = spec.get("difference_fill")
    if not isinstance(colors, list) or len(colors) != 2 or any(
        not isinstance(color, str) or not re.fullmatch(r"#[0-9A-Fa-f]{6}", color)
        for color in [*colors, axis_color, *([band_color] if band_color is not None else [])]
    ) or colors[0].upper() == colors[1].upper():
        raise ValueError("Paired line colors must use #RRGGBB and distinguish the two series")
    ticks = spec.get("value_ticks", [])
    if not isinstance(ticks, list) or any(not finite(t) or not lo <= t <= hi for t in ticks) or sorted(set(ticks)) != ticks:
        raise ValueError("Paired line ticks must be ascending and inside the value domain")
    x, y = at
    stride = width / (len(periods) - 1)
    label_width = stride * 0.90
    font = spec.get("font", "Microsoft YaHei")

    def value_y(value):
        return y + height * (hi - value) / (hi - lo)

    def value_text(value):
        return f"{value:,.{decimals}f}"

    points = [
        [None if v is None else [x + i * stride, value_y(v)] for i, v in enumerate(track)]
        for track in values
    ]
    bands = []
    if band_color:
        start = None
        for i, pair in enumerate([*zip(*points), (None, None)]):
            if all(point is not None for point in pair):
                if start is None:
                    start = i
            elif start is not None:
                if i - start >= 2:
                    bands.append({
                        "id": f"gap-{start}", "kind": "path",
                        "points": points[0][start:i] + points[1][start:i][::-1],
                        "color": band_color, "width": 0, "fill": band_color,
                    })
                start = None

    axes = [
        _text(f"tick-{i}", value_text(tick), x - 82, value_y(tick) - axis_size * .68, 64, math.ceil(axis_size * 1.55),
              axis_size, axis_color, False, "right", font)
        for i, tick in enumerate(ticks)
    ]
    for i, period in enumerate(periods):
        axes.append(_text(f"period-{i}", period, x + i * stride - label_width / 2,
                          y + height + data_size + 13, label_width, math.ceil(axis_size * 1.55),
                          axis_size, axis_color, False, "center", font))

    lines, markers, labels = [], [], []
    for track, track_points in enumerate(points):
        color = colors[track]
        for i, point in enumerate(track_points):
            if point is None:
                continue
            px, py = point
            if i and track_points[i - 1] is not None:
                lines.append(_line(f"track-{track}-segment-{i}", *track_points[i - 1], px, py, color, line_width))
            markers.append({"id": f"track-{track}-point-{i}", "kind": "dot",
                            "x": px - marker / 2, "y": py - marker / 2,
                            "w": marker, "h": marker, "color": color})
            other = points[1 - track][i]
            above = track == 0 if other is None or py == other[1] else py < other[1]
            neighbors = [p[1] for p in track_points[max(i-1, 0):i] + track_points[i+1:i+2] if p is not None]
            adjacent = min([py, *neighbors]) if above else max([py, *neighbors])
            offset = max(marker / 2, abs(adjacent - py) * .36) + 3
            label_y = py - offset - data_size if above else py + offset
            labels.append(_text(f"track-{track}-value-{i}", value_text(values[track][i]),
                                px - label_width / 2, label_y, label_width, math.ceil(data_size * 1.55), data_size,
                                color, True, "center", font))
            if end_labels and i == len(periods) - 1:
                name = series[track]["name"]
                label_center = py
                if other is not None and abs(py - other[1]) < axis_size * 1.45:
                    label_center = (py + other[1]) / 2 + (-1 if above else 1) * axis_size * .82
                label_left = px + max(marker + 8, label_width * .48)
                lines.append(_line(f"track-{track}-leader", px + marker / 2, py,
                                   label_left - 5, label_center, color, 1))
                labels.append(_text(f"track-{track}-name", name, label_left, label_center - axis_size * .75,
                                    max(62, len(name)*axis_size + 6), math.ceil(axis_size * 1.55),
                                    axis_size, color, True, "left", font))
    return bands + axes + lines + markers + labels


def _chart_ops(spec,at):
    # HTML/SVG preview fallback for supported simple chart kinds. Native PPT charts are emitted by native_pptx.py.
    x,y=at; data=spec.get('data',{}); kind=spec.get('kind'); ops=[]
    if kind == "line" and spec.get("presentation") == "direct":
        return _direct_line_ops(spec, at)
    if kind == "line" and spec.get("presentation") == "paired":
        return _paired_line_ops(spec, at)
    label_interval=category_label_interval(spec)
    if 'grouping' in spec:return _percent_bar_preview(spec,at)
    if kind in ('pie','doughnut'):return _circular_chart_preview(spec,at)
    if kind=='table_chart':
        if spec.get('presentation') == 'compact':
            table = compact_table_model(spec)
            h = table['row_height']
            for j, row in enumerate(table['values']):
                left = x
                for i, (width, label) in enumerate(zip(table['widths'], row)):
                    ops.append(_rect(f'fill-{j}-{i}', left, y+j*h, width, h, table['fills'][j]))
                    pad = table['bar_pads'][j] if i == table['signed_index'] else 0
                    ops.append(_text(f'cell-{j}-{i}', label, left+2, y+j*h, width-4-pad, h,
                                     table['font_size'], table['colors'][j][i], j in table['bold_rows'] or i==0,
                                     'right' if pad else 'center', table['font']))
                    left += width
            ops.extend(compact_table_marks(table,x,y,'compact'))
            return ops
        cols=data.get('columns',[]); rows=data.get('rows',[]); width=1400; row_h=76; col_w=width/max(1,len(cols)+1)
        ops.append(_text('chart-title',spec.get('metadata',{}).get('title',''),x,y,width,38,26,'#292929',True))
        for j,c in enumerate(cols):ops.append(_text(f'h{j}',c.get('label',c.get('id','')),x+col_w*(j+1),y+54,col_w-10,50,18,'#861A32',True))
        for i,r in enumerate(rows):
            yy=y+115+i*row_h;ops.append(_text(f'name{i}',r.get('name',''),x,yy,col_w-10,50,18,'#292929',True))
            for j,c in enumerate(cols):
                v=r.get('values',{}).get(c.get('id')); text='—' if v is None else (', '.join('—' if z is None else str(z) for z in v) if isinstance(v,list) else str(v))
                ops.append(_text(f'v{i}-{j}',text,x+col_w*(j+1),yy,col_w-10,50,16,'#444444'))
        return ops
    # Advanced semantic charts are compiled to editable vector primitives.
    if kind in VECTOR_CHART_KINDS:
        W,H=spec.get('size',[1100,470]); px=x+90; py=y+80; pw=W-150; ph=H-145
        palette=spec.get('palette',{}); red=palette.get('primary','#D71921'); dark=palette.get('dark','#1F2D38'); light=palette.get('light','#C9CDD4'); gray=palette.get('neutral','#8A8D93'); ink='#1F2D38'; muted='#6E6A64'
        def T(i,t,xx,yy,ww=100,hh=24,sz=16,col=ink,b=False,align='left'): ops.append(_text(i,t,xx,yy,ww,hh,sz,col,b,align))
        def R(i,xx,yy,ww,hh,col): ops.append(_rect(i,xx,yy,max(0,ww),max(0,hh),col))
        def L(i,x1,y1,x2,y2,col=gray,width=1): ops.append(_line(i,x1,y1,x2,y2,col,width))
        def nice_step(raw):
            if raw<=0:return 1
            power=10**math.floor(math.log10(raw)); fraction=raw/power
            unit=1 if fraction<=1 else 2 if fraction<=2 else 2.5 if fraction<=3.5 else 5 if fraction<=7 else 10
            return unit*power
        def ticks(vmin,vmax):
            step=nice_step((vmax-vmin)/4); values=[vmin]; cur=vmin+step
            while cur < vmax-1e-9 and len(values)<10:
                values.append(cur); cur+=step
            return values
        def axis_ticks(vmin,vmax,unit=''):
            L('axis-line',px,py,px,py+ph,'#B9BBC0',1)
            for j,v in enumerate(ticks(vmin,vmax)):
                yy=py+ph-(v-vmin)/(vmax-vmin)*ph
                T(f'axis-{j}',f'{v:,.0f}{unit}',x+2,yy-10,82,22,12,muted)
                L(f'axis-mark-{j}',px-5,yy,px,yy,'#B9BBC0',1)
        def horizontal_ticks(vmin,vmax,unit=''):
            L('horizontal-baseline',px,py+ph,px+pw,py+ph,'#B9BBC0',1)
            for j,v in enumerate(ticks(vmin,vmax)):
                xx=px+(v-vmin)/(vmax-vmin)*pw
                T(f'h-axis-{j}',f'{v:,.0f}{unit}',xx-34,py+ph+8,68,20,12,muted)
                L(f'h-axis-mark-{j}',xx,py+ph,xx,py+ph+5,'#B9BBC0',1)
        T('chart-title',spec.get('title',''),x,y,W,34,24,ink,True)
        if kind=='waterfall':
            if 'native_waterfall' in spec and type(spec['native_waterfall']) is not bool:raise ValueError('native_waterfall must be boolean')
            if spec.get('native_waterfall'):native_waterfall_data(spec)
            d=spec.get('data',{}); start=d.get('start'); changes=d.get('changes',[]); end=d.get('end')
            if not finite(start) or not changes or any(not finite(z.get('value')) for z in changes): raise ValueError('waterfall requires finite start and non-empty finite changes')
            computed=start+sum(z['value'] for z in changes)
            if end is not None and (not finite(end) or not math.isclose(computed,end,rel_tol=1e-9,abs_tol=1e-9)): raise ValueError('waterfall end does not reconcile')
            end=computed if end is None else end; vals=[start]+[z['value'] for z in changes]+[end]; names=[d.get('start_label','起点')]+[z.get('name',f'变化{i+1}') for i,z in enumerate(changes)]+[d.get('end_label','终点')]
            lows=[min(0,start)]; highs=[max(0,start)]; cur=start
            for z in changes:
                nxt=cur+z['value']; lows.append(min(cur,nxt)); highs.append(max(cur,nxt)); cur=nxt
            lows.append(min(0,end)); highs.append(max(0,end)); vmin=min(0,min(lows)); vmax=max(highs); vmax=vmax if vmax>vmin else vmin+1
            vmin=spec.get('value_min',vmin);vmax=spec.get('value_max',vmax)
            if not finite(vmin) or not finite(vmax) or vmax<=vmin or vmin>min(0,min(lows)) or vmax<max(highs):raise ValueError('waterfall axis bounds invalid or exclude data')
            step=nice_step((vmax-vmin)/4)
            if 'value_min' not in spec:vmin=math.floor(vmin/step)*step
            if 'value_max' not in spec:vmax=math.ceil(vmax/step)*step
            L('axis-line',px,py,px,py+ph,'#B9BBC0',1)
            tick=math.ceil(vmin/step)*step; j=0
            while tick<=vmax+step*1e-8 and j<20:
                ty=py+ph-(tick-vmin)/(vmax-vmin)*ph
                value=0 if abs(tick)<step*1e-8 else tick
                T(f'axis-{j}',f'{value:g}'+d.get('unit',''),x+2,ty-10,82,22,12,muted)
                L(f'axis-mark-{j}',px-5,ty,px,ty,'#B9BBC0',1)
                tick+=step; j+=1
            zero_y=py+ph-(0-vmin)/(vmax-vmin)*ph
            L('zero-baseline',px,zero_y,px+pw,zero_y,'#7B818A',1.6)
            n=len(vals); slot=pw/n; bw=min(88,slot*.56)
            label_offset = spec.get('value_label_offset', 0)
            if not finite(label_offset) or label_offset < 0:
                raise ValueError('Waterfall value_label_offset must be a finite non-negative number')
            def yy(v): return py+ph-(v-vmin)/(vmax-vmin)*ph
            if len(vals)>2: L('connector-start',px+slot*.5+bw/2,yy(start),px+slot*1.5-bw/2,yy(start),'#B9BBC0',1)
            for i,(lo,hi,val,name) in enumerate(zip(lows,highs,vals,names)):
                cx=px+slot*(i+.5); top=yy(hi); bottom=yy(lo); semantic=spec.get('waterfall_colors',{})
                color=(semantic.get('total',dark) if i in (0,n-1) else changes[i-1].get('color',semantic.get('increase',red) if val>=0 else semantic.get('decrease','#777777')))
                decimals=spec.get('value_decimals',0)
                if type(decimals) is not int or not 0<=decimals<=6:raise ValueError('waterfall value_decimals must be 0..6')
                R(f'bar-{i}',cx-bw/2,top,bw,max(0,bottom-top),color)
                endpoint_label = 'show_start_label' if i == 0 else 'show_end_label' if i == n-1 else None
                if endpoint_label is None or spec.get(endpoint_label, True):
                    T(f'value-{i}',f'{val:+,.{decimals}f}' if 0<i<n-1 else f'{val:,.{decimals}f}',cx-slot*.55,top-27-label_offset,slot*1.1,22,13,color,True,'center')
                T(f'label-{i}',name,cx-slot*.52,py+ph+12,slot*1.04,34,13,muted,False,'center')
                if 0<i<n-1:
                    prev=hi if val>=0 else lo; L(f'connector-{i}',cx+bw/2,yy(prev),px+slot*(i+1.5)-bw/2,yy(prev),'#B9BBC0',1)
            return ops
        if kind=='dumbbell':
            d=spec.get('data',{}); cats=d.get('categories',[]); series=d.get('series',[])
            if len(series)!=2 or not cats or any(len(z.get('values',[]))!=len(cats) for z in series): raise ValueError('dumbbell requires categories and exactly two equal-length series')
            vals=[v for z in series for v in z['values'] if v is not None]
            if not vals: raise ValueError('dumbbell has no values')
            vmin=spec.get('axis_min',min(vals)); vmax=spec.get('axis_max',max(vals))
            if not finite(vmin) or not finite(vmax) or vmax<=vmin or min(vals)<vmin or max(vals)>vmax: raise ValueError('dumbbell axis bounds invalid or exclude data')
            horizontal_ticks(vmin,vmax,spec.get('unit','')); slot=ph/len(cats)
            for i,cat in enumerate(cats):
                yy=py+slot*(i+.5); a=series[0]['values'][i]; b=series[1]['values'][i]
                if a is None or b is None: continue
                xa=px+(a-vmin)/(vmax-vmin)*pw; xb=px+(b-vmin)/(vmax-vmin)*pw; T(f'cat-{i}',cat,x+2,yy-12,82,24,14,ink,True); L(f'link-{i}',xa,yy,xb,yy,'#B9BBC0',3); R(f'a-{i}',xa-7,yy-7,14,14,dark); R(f'b-{i}',xb-7,yy-7,14,14,red); T(f'a-val-{i}',f'{a:,.0f}',xa-40,yy-32,80,20,12,dark,True,'center'); T(f'b-val-{i}',f'{b:,.0f}',xb-40,yy+12,80,20,12,red,True,'center')
            T('series-a',series[0].get('name','期初'),px,py-42,180,22,14,dark,True); T('series-b',series[1].get('name','期末'),px+220,py-42,180,22,14,red,True); return ops
        if kind=='bullet':
            rows=spec.get('data',{}).get('rows',[])
            if not rows: raise ValueError('bullet requires data.rows')
            vals=[v for r in rows for v in [r.get('actual'),r.get('target')]+r.get('ranges',[]) if v is not None]; vmin=spec.get('axis_min',0); vmax=spec.get('axis_max',max(vals)*1.1 if vals else 1)
            if not finite(vmin) or not finite(vmax) or vmax<=vmin or any(v<vmin or v>vmax for v in vals): raise ValueError('bullet axis bounds invalid or exclude data')
            horizontal_ticks(vmin,vmax,spec.get('unit','')); slot=ph/len(rows)
            for i,r in enumerate(rows):
                yy=py+slot*(i+.5); h=min(22,slot*.28); name=r.get('name',f'指标{i+1}'); ranges=r.get('ranges',[]); unit=spec.get('unit',''); unit=spec.get('unit','')
                if ranges and (sorted(ranges)!=ranges or len(ranges)>3): raise ValueError('bullet ranges must be ascending and contain at most three upper bounds')
                bounds=[vmin]+ranges+[vmax]; shades=['#F0F0F1','#DADADD','#BFC1C5']
                for j,(a,b) in enumerate(zip(bounds,bounds[1:])): R(f'range-{i}-{j}',px+(a-vmin)/(vmax-vmin)*pw,yy-h/2,(b-a)/(vmax-vmin)*pw,h,shades[min(j,2)])
                actual=r.get('actual'); target=r.get('target'); T(f'name-{i}',name,x+2,yy-12,82,24,14,ink,True)
                if actual is not None: R(f'actual-{i}',px,yy-5,(actual-vmin)/(vmax-vmin)*pw,10,red)
                if target is not None:
                    tx=px+(target-vmin)/(vmax-vmin)*pw; L(f'target-{i}',tx,yy-h*.8,tx,yy+h*.8,dark,3); T(f'target-label-{i}',f'目标 {target:g}{unit}',tx-40,yy+h*.8+2,90,18,11,dark,True)
                if actual is not None: T(f'actual-label-{i}',f'{actual:g}{unit}',px+(actual-vmin)/(vmax-vmin)*pw+6,yy-24,70,18,12,red,True)
            return ops
        if kind=='combo':
            d=spec.get('data',{}); cats=d.get('categories',[]); series=d.get('series',[]); axes=d.get('axes',{})
            if not cats or not series: raise ValueError('combo requires categories and series')
            for side in ('left','right'):
                if not axes.get(side) or not all(finite(axes[side].get(k)) for k in ('min','max')) or axes[side]['max']<=axes[side]['min']: raise ValueError('combo requires explicit valid left and right axes')
            for z in series:
                if z.get('axis') not in ('left','right') or z.get('kind') not in ('line','bar') or len(z.get('values',[]))!=len(cats): raise ValueError('combo series requires axis, line/bar kind and one value per category')
                ax=axes[z['axis']]
                if any(v is not None and (not finite(v) or v<ax['min'] or v>ax['max']) for v in z['values']): raise ValueError('combo axis excludes series data')
            L('left-axis',px,py,px,py+ph,'#B9BBC0',1); L('right-axis',px+pw,py,px+pw,py+ph,'#B9BBC0',1); L('baseline',px,py+ph,px+pw,py+ph,'#B9BBC0',1)
            for side,xx in [('left',x+2),('right',px+pw+8)]:
                ax=axes[side]
                for j,v in enumerate(ticks(ax['min'],ax['max'])):
                    yy=py+ph-(v-ax['min'])/(ax['max']-ax['min'])*ph
                    label=f'{v:,.1f}' if abs(ax["max"]-ax["min"])<10 else f'{v:,.0f}'
                    T(f'{side}-tick-{j}',label,xx,yy-9,70,18,11,muted)
                    if side=='left': L(f'{side}-tick-mark-{j}',px-5,yy,px,yy,'#B9BBC0',1)
                    else: L(f'{side}-tick-mark-{j}',px+pw,yy,px+pw+5,yy,'#B9BBC0',1)
                T(f'{side}-unit',ax.get('unit',''),xx,py-35,90,18,12,ink,True)
            slot=pw/len(cats); bar_series=[z for z in series if z['kind']=='bar']; barw=min(28,slot*.5/max(1,len(bar_series)))
            for si,z in enumerate(series):
                ax=axes[z['axis']]; col=dark if z['kind']=='bar' else red; pts=[]
                for i,v in enumerate(z['values']):
                    if v is None: continue
                    xx=px+slot*(i+.5); yy=py+ph-(v-ax['min'])/(ax['max']-ax['min'])*ph
                    if z['kind']=='bar':
                        base=py+ph-(max(0,ax['min'])-ax['min'])/(ax['max']-ax['min'])*ph; R(f'bar-{si}-{i}',xx-barw/2,min(yy,base),barw,max(2,abs(base-yy)),col)
                    else: pts.append([xx,yy]); ops.append({'id':f'point-{si}-{i}','kind':'dot','x':xx-4,'y':yy-4,'w':8,'h':8,'color':col})
                if z['kind']=='line' and len(pts)>1: ops.append({'id':f'line-{si}','kind':'path','points':pts,'color':col,'width':3,'fill':None})
                T(f'legend-{si}',z.get('name','系列'),px+si*210,py+ph+42,190,20,13,col,True)
            for i,c in enumerate(cats): T(f'cat-{i}',c,px+slot*(i+.5)-32,py+ph+12,80,20,12,muted)
            return ops
        if kind=='distribution':
            rows=spec.get('data',{}).get('stats',[])
            if not rows: raise ValueError('distribution requires precomputed stats rows')
            vals=[]
            for r in rows:
                q=[r.get(k) for k in ('whisker_low','q1','median','q3','whisker_high')]
                if not all(finite(v) for v in q) or not q[0]<=q[1]<=q[2]<=q[3]<=q[4]: raise ValueError('distribution stats must satisfy whisker_low<=q1<=median<=q3<=whisker_high')
                if any(not finite(v) or q[0]<=v<=q[4] for v in r.get('outliers',[])): raise ValueError('distribution outliers must be finite and outside whisker bounds')
                vals.extend(q); vals.extend(r.get('outliers',[]))
            vmin=spec.get('axis_min',min(vals)); vmax=spec.get('axis_max',max(vals))
            if vmax<=vmin or min(vals)<vmin or max(vals)>vmax: raise ValueError('distribution axis bounds invalid or exclude data')
            horizontal_ticks(vmin,vmax,spec.get('unit','')); slot=ph/len(rows)
            def xx(v): return px+(v-vmin)/(vmax-vmin)*pw
            for i,r in enumerate(rows):
                cy=py+ph*(i+.5)/len(rows); h=min(44,ph/len(rows)*.45); T(f'name-{i}',r.get('name',f'组{i+1}'),x+2,cy-12,82,24,14,ink,True); L(f'whisker-{i}',xx(r['whisker_low']),cy,xx(r['whisker_high']),cy,dark,2); L(f'cap-min-{i}',xx(r['whisker_low']),cy-h/3,xx(r['whisker_low']),cy+h/3,dark,2); L(f'cap-max-{i}',xx(r['whisker_high']),cy-h/3,xx(r['whisker_high']),cy+h/3,dark,2); R(f'box-{i}',xx(r['q1']),cy-h/2,xx(r['q3'])-xx(r['q1']),h,light); L(f'median-{i}',xx(r['median']),cy-h/2,xx(r['median']),cy+h/2,red,3)
                for j,v in enumerate(r.get('outliers',[])): ops.append({'id':f'outlier-{i}-{j}','kind':'dot','x':xx(v)-4,'y':cy-4,'w':8,'h':8,'color':red})
                T(f'summary-{i}',f"{r['median']:g} 中位数",xx(r['median'])+8,cy-h/2-22,100,18,11,red,True)
            return ops
        if kind=='bump':
            d=spec.get('data',{}); cats=d.get('categories',[]); items=d.get('items',[])
            if not isinstance(cats,list) or len(cats)<2 or not isinstance(items,list) or not items:
                raise ValueError('bump requires at least two periods and non-empty items')
            for it in items:
                values=it.get('ranks',[])
                if len(values)!=len(cats): raise ValueError('bump ranks must match the period count')
                if any(r is not None and (type(r) is not int or r<1) for r in values):
                    raise ValueError('bump ranks must be positive integers or missing')
            ranks=[r for it in items for r in it['ranks'] if r is not None]
            if not ranks: raise ValueError('bump has no observed ranks')
            rmax=max(ranks); rmin=min(ranks); slot=pw/(len(cats)-1)
            def ry(r): return py+ph*((r-rmin)/(rmax-rmin)) if rmax>rmin else py+ph/2
            def rx(i): return px+slot*i
            grid=spec.get('gridlines','none')
            if grid not in ('none','subtle','major'): raise ValueError('invalid bump gridline style')
            distinct=sorted(set(ranks))
            def rank_ticks(count):
                if len(distinct)<=count:return distinct
                return sorted({distinct[round(k*(len(distinct)-1)/(count-1))] for k in range(count)})
            for rank in rank_ticks(5):
                T(f'rank-label-{rank}',str(rank),px-42,ry(rank)-10,32,20,12,muted,False,'right')
            if grid!='none':
                for rank in rank_ticks(3 if grid=='subtle' else 5):
                    L(f'guideline-{rank}',px,ry(rank),px+pw,ry(rank),'#EDEDEF',0.65)
            for k,c in enumerate(cats): T(f'cat-{k}',c,rx(k)-40,py+ph+12,80,20,12,muted,False,'center')
            pal=spec.get('colors',[red,dark,light,gray])
            if not isinstance(pal,(list,tuple)) or not pal:raise ValueError('bump requires a non-empty colour palette')
            for j,it in enumerate(items):
                col=pal[j%len(pal)]; segments=[]; current=[]
                # Missing periods are gaps, never a licence to interpolate a rank path.
                for k,r in enumerate(it['ranks']):
                    if r is None:
                        if current:segments.append(current)
                        current=[]
                    else:current.append([rx(k),ry(r)])
                if current:segments.append(current)
                for segment_index,pts in enumerate(segments):
                    if len(pts)>1:
                        suffix='' if segment_index==0 else f'-seg{segment_index}'
                        ops.append({'id':f'line-{j}{suffix}','kind':'path','points':pts,'color':col,'width':3,'fill':None})
                for k,r in enumerate(it['ranks']):
                    if r is not None:ops.append({'id':f'pt-{j}-{k}','kind':'dot','x':rx(k)-6,'y':ry(r)-6,'w':12,'h':12,'color':col})
                observed=[k for k,r in enumerate(it['ranks']) if r is not None]
                if observed:
                    k=observed[-1];label=it.get('name',f'项{j+1}')
                    if k!=len(cats)-1:label+=f'（截至{cats[k]}）'
                    T(f'name-{j}',label,rx(k)+12,ry(it['ranks'][k])-10,160,24,12,col,True)
            return ops
        if kind=='gantt':
            d=spec.get('data',{}); tasks=d.get('tasks',[]); cols=d.get('columns',[])
            if not tasks or not cols: raise ValueError('gantt requires tasks and columns')
            colw=pw/max(1,len(cols)); rowh=min(46,ph/max(1,len(tasks)))
            for k,c in enumerate(cols): T(f'col-{k}',c,px+colw*k,py-30,colw,22,12,muted,True,'center')
            for i,tk in enumerate(tasks):
                yy=py+rowh*i+rowh/2; start=tk.get('start'); span=tk.get('span')
                if not isinstance(start,int) or not isinstance(span,int) or start<0 or span<1 or start+span>len(cols):
                    raise ValueError('gantt task start/span out of range')
                T(f'name-{i}',tk.get('name',f'任务{i+1}'),x+2,yy-11,px-x-10,22,13,ink,True)
                L(f'grid-{i}',px,yy+rowh/2-1,px+pw,yy+rowh/2-1,'#F2F2F4',1)
                bx=px+colw*start; bwid=colw*span-6
                R(f'bar-{i}',bx+3,yy-9,bwid,18,tk.get('color',red))
                T(f'label-{i}',tk.get('label',f'{span}期'),bx+bwid/2-40,yy-9,80,18,11,'#FFFFFF',True,'center')
            return ops
        if kind=='radar':
            d=spec.get('data',{}); axes=d.get('axes',[]); series=d.get('series',[])
            if len(axes)<3 or not series: raise ValueError('radar requires at least three axes and a series')
            for z in series:
                if len(z.get('values',[]))!=len(axes): raise ValueError('radar series must have one value per axis')
            vmax=spec.get('axis_max',max([v for z in series for v in z['values'] if v is not None] or [1]))
            if not finite(vmax) or vmax<=0: raise ValueError('radar axis_max must be positive')
            cx=px+pw/2; cy=py+ph/2; Rr=min(pw,ph)/2*0.82
            for g in range(1,5):
                ring=[]; 
                for k in range(len(axes)):
                    a=-math.pi/2+2*math.pi*k/len(axes); ring.append([cx+Rr*g/4*math.cos(a),cy+Rr*g/4*math.sin(a)])
                ring.append(ring[0]); ops.append({'id':f'ring-{g}','kind':'path','points':ring,'color':'#E6E7EA','width':1,'fill':None})
            for k,ax in enumerate(axes):
                a=-math.pi/2+2*math.pi*k/len(axes); ex=cx+Rr*math.cos(a); ey=cy+Rr*math.sin(a)
                L(f'spoke-{k}',cx,cy,ex,ey,'#E6E7EA',1)
                lx=cx+(Rr+26)*math.cos(a)-40; ly=cy+(Rr+26)*math.sin(a)-10
                T(f'axis-{k}',ax,lx,ly,80,20,12,ink,True,'center')
            pal=spec.get('colors',[red,dark,light,gray])
            for si,z in enumerate(series):
                col=pal[si%len(pal)]; pts=[]
                for k,v in enumerate(z['values']):
                    if v is None: continue
                    a=-math.pi/2+2*math.pi*k/len(axes); rr=Rr*max(0,min(1,v/vmax))
                    pts.append([cx+rr*math.cos(a),cy+rr*math.sin(a)])
                if len(pts)>1: pts.append(pts[0]); ops.append({'id':f'poly-{si}','kind':'path','points':pts,'color':col,'width':2,'fill':col,'opacity':0.18})
                for k,pt in enumerate(pts[:-1] if len(pts)>1 else pts):
                    ops.append({'id':f'vtx-{si}-{k}','kind':'dot','x':pt[0]-4,'y':pt[1]-4,'w':8,'h':8,'color':col})
                T(f'legend-{si}',z.get('name',f'系列{si+1}'),px+si*180,py+ph+16,170,20,13,col,True)
            return ops
        if kind=='heatmap':
            d=spec.get('data',{}); rows=d.get('rows',[]); cols=d.get('columns',[])
            if not rows or not cols: raise ValueError('heatmap requires rows and columns')
            for r in rows:
                if len(r.get('values',[]))!=len(cols): raise ValueError('heatmap row must have one value per column')
            vals=[v for r in rows for v in r['values'] if v is not None]
            if not vals: raise ValueError('heatmap has no values')
            vmin=spec.get('value_min',min(vals)); vmax=spec.get('value_max',max(vals))
            if not finite(vmin) or not finite(vmax) or vmax<=vmin: raise ValueError('heatmap value bounds invalid')
            labw=100; cw=(pw-labw)/len(cols); rh=ph/max(1,len(rows))
            for k,c in enumerate(cols): T(f'col-{k}',c,px+labw+cw*k,py-26,cw,20,12,muted,True,'center')
            def mix(t):
                # 从浅色到主色的线性插值
                a=(0xF2,0xE9,0xEB); b=(0xC8,0x10,0x2E)
                return '#%02X%02X%02X'%tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3))
            for i,r in enumerate(rows):
                T(f'row-{i}',r.get('name',f'行{i+1}'),x+2,py+rh*i+rh/2-11,labw-6,22,13,ink,True)
                for k,v in enumerate(r['values']):
                    if v is None: continue
                    t=(v-vmin)/(vmax-vmin); cellcol=mix(t)
                    R(f'cell-{i}-{k}',px+labw+cw*k+1,py+rh*i+1,cw-2,rh-2,cellcol)
                    tc='#FFFFFF' if t>0.55 else ink
                    T(f'val-{i}-{k}',f'{v:g}',px+labw+cw*k,py+rh*i+rh/2-9,cw,18,12,tc,True,'center')
            return ops
        if kind=='funnel':
            d=spec.get('data',{}); stages=d.get('stages',[])
            if len(stages)<2: raise ValueError('funnel requires at least two stages')
            vals=[s.get('value') for s in stages]
            if any(not finite(v) for v in vals): raise ValueError('funnel stage values must be finite')
            if any(vals[i+1]>vals[i] for i in range(len(vals)-1)): raise ValueError('funnel values must be non-increasing')
            vmax=max(vals) or 1; cx=px+pw/2; rowh=ph/len(stages)
            for i,s in enumerate(stages):
                wtop=pw*(vals[i]/vmax); wbot=pw*(vals[i+1]/vmax) if i+1<len(vals) else wtop*0.86
                ytop=py+rowh*i; ybot=ytop+rowh-6
                pts=[[cx-wtop/2,ytop],[cx+wtop/2,ytop],[cx+wbot/2,ybot],[cx-wbot/2,ybot],[cx-wtop/2,ytop]]
                segcol=red if i==0 else (dark if i%2==0 else light)
                ops.append({'id':f'seg-{i}','kind':'path','points':pts,'color':segcol,'width':1,'fill':segcol,'opacity':max(0.35,1-(i*0.12))})
                T(f'label-{i}',f"{s.get('name','')}  {vals[i]:g}",cx-pw/2,ytop+rowh/2-22,pw,20,14,'#FFFFFF',True,'center')
                if i+1<len(vals) and vals[i]: T(f'rate-{i}',f"{vals[i+1]/vals[i]*100:.0f}%",cx+pw/2+8,ytop+rowh/2-10,90,20,12,muted,True)
            return ops
        if kind=='pareto':
            d=spec.get('data',{}); items=d.get('items',[])
            if not items: raise ValueError('pareto requires items')
            vals=[it.get('value') for it in items]
            if any(not finite(v) for v in vals) or any(v<0 for v in vals): raise ValueError('pareto values must be finite and non-negative')
            order=sorted(range(len(items)),key=lambda i:-vals[i]); total=sum(vals) or 1
            cum=0; cums=[]
            for i in order: cum+=vals[i]; cums.append(cum/total*100)
            vmax=max(vals) or 1; slot=pw/len(items); bw=min(56,slot*0.62)
            for k,i in enumerate(order):
                h=ph*(vals[i]/vmax); xx=px+slot*(k+0.5)
                R(f'bar-{k}',xx-bw/2,py+ph-h,bw,h,red if k<3 else light)
                T(f'val-{k}',f'{vals[i]:g}',xx-bw/2,py+ph-h-22,bw,18,12,ink,True,'center')
                T(f'cat-{k}',items[i].get('name',''),xx-slot/2,py+ph+10,slot,20,12,muted,False,'center')
            pts=[]
            for k in range(len(order)):
                xx=px+slot*(k+0.5); yy=py+ph-cums[k]/100*ph; pts.append([xx,yy])
                ops.append({'id':f'cump-{k}','kind':'dot','x':xx-4,'y':yy-4,'w':8,'h':8,'color':dark})
            if len(pts)>1: ops.append({'id':'cumline','kind':'path','points':pts,'color':dark,'width':2,'fill':None})
            for pct in (80,):
                L(f'ref-{pct}',px,py+ph-pct/100*ph,px+pw,py+ph-pct/100*ph,'#C9A961',1)
                T(f'reflab-{pct}',f'{pct}%',px+pw+4,py+ph-pct/100*ph-10,60,18,11,'#C9A961',True)
            return ops
        if kind=='sankey':
            d=spec.get('data',{}); nodes=d.get('nodes',[]); links=d.get('links',[])
            if len(nodes)<2 or not links: raise ValueError('sankey requires nodes and links')
            for lk in links:
                if lk.get('source') not in nodes or lk.get('target') not in nodes: raise ValueError('sankey link references unknown node')
                if not finite(lk.get('value')) or lk['value']<=0: raise ValueError('sankey link value must be positive')
            groups=spec.get('columns',None); ncol=3
            colx={}
            if groups:
                for ci,grp in enumerate(groups):
                    for n in grp: colx[n]=ci
                ncol=len(groups)
            else:
                per=max(1,(len(nodes)+ncol-1)//ncol)
                for i,n in enumerate(nodes): colx[n]=min(ncol-1,i//per)
            inflow={n:0.0 for n in nodes}; outflow={n:0.0 for n in nodes}
            for lk in links:
                outflow[lk['source']]+=lk['value']; inflow[lk['target']]+=lk['value']
            thru={n:max(inflow[n],outflow[n]) for n in nodes}
            cw=pw/max(1,ncol-1) if ncol>1 else pw
            cols={}
            for n in nodes: cols.setdefault(colx.get(n,0),[]).append(n)
            node_y={}; node_h={}
            gap=20
            for ci,ns in cols.items():
                ctot=sum(thru[n] for n in ns) or 1
                avail=ph-gap*(len(ns)-1)
                cur=py
                for n in ns:
                    h=max(14,avail*thru[n]/ctot)
                    node_y[n]=cur; node_h[n]=h; cur+=h+gap
            # 节点柱：细而克制，主色信号红，其余墨色
            def nodex(n): return px+(cw*colx.get(n,0) if ncol>1 else 0)
            for n in nodes:
                xx=nodex(n)
                col=red if n==spec.get('highlight') else '#3A4550'
                R(f'node-{n}',xx-6,node_y[n],12,node_h[n],col)
                labv=f'{n}  {thru[n]:,.0f}'
                if colx.get(n,0)==0: T(f'nodelab-{n}',labv,xx-146,node_y[n]+node_h[n]/2-10,134,20,12,ink,True,'right')
                else: T(f'nodelab-{n}',labv,xx+14,node_y[n]+node_h[n]/2-10,170,20,12,ink,True,'left')
            # 流带：填充多边形 + S 形曲线（顶/底各取若干采样点）
            out_cursor={n:node_y[n] for n in nodes}; in_cursor={n:node_y[n] for n in nodes}
            def ribbon(idx,xa,ya0,ya1,xb,yb0,yb1,col,op):
                N=16; top=[]; bot=[]
                for k in range(N+1):
                    t=k/N
                    # 平滑插值（smoothstep），无直角
                    e=t*t*(3-2*t)
                    xx=xa+(xb-xa)*t
                    top.append([xx,ya0+(yb0-ya0)*e])
                    bot.append([xx,ya1+(yb1-ya1)*e])
                poly=top+list(reversed(bot))
                ops.append({'id':f'flow-{idx}','kind':'path','points':poly,'color':col,'width':1,'fill':col,'opacity':op})
            for j,lk in enumerate(links):
                a,b=lk['source'],lk['target']
                xa=nodex(a)+6; xb=nodex(b)-6
                ha=node_h[a]*lk['value']/max(1e-9,thru[a]); hb=node_h[b]*lk['value']/max(1e-9,thru[b])
                ya0=out_cursor[a]; ya1=ya0+ha; out_cursor[a]=ya1
                yb0=in_cursor[b]; yb1=yb0+hb; in_cursor[b]=yb1
                col=red if (j%2==0) else '#9AA3AD'
                ribbon(j,xa,ya0,ya1,xb,yb0,yb1,col,0.32 if j%2 else 0.40)
                pass
            return ops
        if kind=='treemap':
            d=spec.get('data',{}); items=d.get('items',[])
            if not items: raise ValueError('treemap requires items')
            vals=[it.get('value') for it in items]
            if any(not finite(v) or v<=0 for v in vals): raise ValueError('treemap values must be positive')
            total=sum(vals); order=sorted(range(len(items)),key=lambda i:-vals[i])
            # 简易 squarified 近似：按面积占比横向切条
            cur_y=py; pal=[red,dark,light,gray,'#B8945A','#4A7C6F','#8B6D3C','#5C6B54']
            for rank,i in enumerate(order):
                frac=vals[i]/total; h=ph*frac
                if h<4: h=4
                if cur_y+h>py+ph: h=py+ph-cur_y
                R(f'cell-{rank}',px,cur_y,pw,h,pal[rank%len(pal)])
                if h>26:
                    T(f'lab-{rank}',f"{items[i].get('name','')}  {vals[i]:g}",px+14,cur_y+h/2-12,pw-28,24,14,'#FFFFFF',True)
                cur_y+=h
                if cur_y>=py+ph: break
            return ops
        if kind=='butterfly':
            d=spec.get('data',{}); cats=d.get('categories',[]); left=d.get('left',{}); right=d.get('right',{})
            if not cats or not left.get('values') or not right.get('values'): raise ValueError('butterfly requires categories and left/right values')
            if len(left['values'])!=len(cats) or len(right['values'])!=len(cats): raise ValueError('butterfly series must match categories')
            vals=[v for v in left['values']+right['values'] if v is not None]
            if any(not finite(v) for v in vals): raise ValueError('butterfly values must be finite or null')
            observed=max([abs(v) for v in vals] or [0]); vmax=spec.get('axis_max',observed or 1)
            if not finite(vmax) or vmax<=0 or vmax<observed: raise ValueError('butterfly axis_max must be positive and contain all magnitudes')
            cx=px+pw/2; half=pw/2-40; slot=ph/len(cats); bh=min(24,slot*0.5)
            show_values=spec.get('show_value_labels',False)
            if type(show_values) is not bool:raise ValueError('butterfly show_value_labels must be boolean')
            if show_values:
                # Conservative candidate boundary. Do not silently collide or shrink text.
                if half<=0 or slot<76:
                    raise ValueError('butterfly label rows need at least 76 px: paginate or increase chart height')
                def fits_label(text,width,size):
                    import unicodedata
                    text=str(text)
                    if '\n' in text or '\r' in text:return False
                    # Deliberately conservative width envelope, not font-metrics proof.
                    units=sum(1 if unicodedata.east_asian_width(c) in ('W','F') else 0.9 for c in text)
                    return units*size<=width-4
                if any(not fits_label(c,80,12) for c in cats):
                    raise ValueError('butterfly category label too wide: use a detail table or wider label layout')
                if any(not fits_label(z.get('name',''),half,13) for z in (left,right)):
                    raise ValueError('butterfly series header too wide: shorten header or widen chart')
                if any(not fits_label(str(v),76,13) for v in vals):
                    raise ValueError('butterfly value label too wide: explicitly rescale units or use a detail table')
            L('center',cx,py,cx,py+ph,'#D9DADD',1)
            for i,cat in enumerate(cats):
                yy=py+slot*(i+.5)
                lv=left['values'][i]; rv=right['values'][i]
                if lv is not None: R(f'lb-{i}',cx-half*abs(lv)/vmax,yy-bh/2,half*abs(lv)/vmax,bh,dark)
                if rv is not None: R(f'rb-{i}',cx,yy-bh/2,half*abs(rv)/vmax,bh,red)
                if show_values:
                    # Labels retain original sign; bar lengths encode magnitude.
                    for side,value,col in [('left',lv,dark),('right',rv,red)]:
                        label='—' if value is None else str(value)
                        anchor=cx if value is None else cx+(-1 if side=='left' else 1)*half*abs(value)/vmax
                        T(f'{side}-value-{i}',label,anchor-80 if side=='left' else anchor+4,yy-bh/2-25,76,22,13,col,True,'right' if side=='left' else 'left')
                T(f'cat-{i}',cat,cx-40,yy+bh/2+4,80,18,12,muted,True,'center')
            T('lhead',left.get('name','左'),px,py-30,half,22,13,dark,True,'center')
            T('rhead',right.get('name','右'),cx,py-30,half,22,13,red,True,'center')
            return ops
        if kind=='gauge':
            d=spec.get('data',{}); val=d.get('value'); vmin=d.get('min',0); vmax=d.get('max',100)
            if not finite(val) or not finite(vmin) or not finite(vmax) or vmax<=vmin: raise ValueError('gauge requires finite value and valid min<max')
            if val<vmin or val>vmax: raise ValueError('gauge value outside range')
            cx=px+pw/2; cy=py+ph*0.78; Rr=min(pw/2,ph*0.72)
            def arc(a0,a1,col,w):
                pts=[]; n=max(8,int(abs(a1-a0)/0.12))
                for k in range(n+1):
                    a=a0+(a1-a0)*k/n; pts.append([cx+Rr*math.cos(a),cy+Rr*math.sin(a)])
                ops.append({'id':f'arc-{col}-{int(a0*100)}','kind':'path','points':pts,'color':col,'width':w,'fill':None})
            a_start=math.pi; a_end=0; a_val=math.pi-(val-vmin)/(vmax-vmin)*math.pi
            arc(a_start,a_end,'#E6E7EA',18); arc(a_start,a_val,red,18)
            T('gauge-val',f'{val:g}',cx-100,cy-70,200,52,40,ink,True,'center')
            T('gauge-range',f'{vmin:g} — {vmax:g}',cx-100,cy+8,200,20,12,muted,False,'center')
            if d.get('label'): T('gauge-lab',d['label'],cx-150,cy+30,300,22,14,ink,True,'center')
            return ops
        if kind=='histogram':
            d=spec.get('data',{}); bins=d.get('bins',[])
            if len(bins)<2: raise ValueError('histogram requires at least two bins')
            counts=[b.get('count') for b in bins]
            if any(not finite(c) or c<0 for c in counts): raise ValueError('histogram counts must be finite non-negative')
            cmax=max(counts) or 1; slot=pw/len(bins); bw=slot*0.9
            for i,b in enumerate(bins):
                h=ph*(counts[i]/cmax); xx=px+slot*(i+.5)
                R(f'bar-{i}',xx-bw/2,py+ph-h,bw,h,red if i==len(bins)-1 else dark)
                T(f'cnt-{i}',f'{counts[i]:g}',xx-bw/2,py+ph-h-20,bw,18,11,ink,True,'center')
                T(f'bin-{i}',b.get('label',''),xx-slot/2,py+ph+8,slot,20,11,muted,False,'center')
            T('ylabel',d.get('y_label','频数'),x+2,py+4,70,20,12,muted)
            return ops
        if kind=='bubble':
            if spec.get('detail_view') is True:
                from risk_detail import render
                return render(spec,at)
            d=spec.get('data',{}); points=d.get('points',[])
            if not points: raise ValueError('bubble requires points')
            xs=[p.get('x') for p in points]; ys=[p.get('y') for p in points]
            if any(not finite(v) for v in xs+ys): raise ValueError('bubble points need finite x and y')
            xmin=spec.get('x_min',min(xs)); xmax=spec.get('x_max',max(xs)); ymin=spec.get('y_min',min(ys)); ymax=spec.get('y_max',max(ys))
            if any(not finite(v) for v in (xmin,xmax,ymin,ymax)) or xmax<=xmin or ymax<=ymin: raise ValueError('bubble axis bounds invalid')
            if min(xs)<xmin or max(xs)>xmax or min(ys)<ymin or max(ys)>ymax: raise ValueError('bubble axis bounds must cover all points')
            szs=[p.get('size',1) for p in points]
            if any(not finite(v) or v<0 for v in szs): raise ValueError('bubble sizes must be finite and non-negative')
            smax=max(szs) or 1
            for j,p in enumerate(points):
                xx=px+(p['x']-xmin)/(xmax-xmin)*pw; yy=py+ph-(p['y']-ymin)/(ymax-ymin)*ph
                r=36*math.sqrt(p.get('size',1)/smax)
                if r>0:
                    ops.append({'id':f'pt-{j}','kind':'dot','x':xx-r,'y':yy-r,'w':r*2,'h':r*2,'color':red,'opacity':0.55})
                if p.get('label'): T(f'lab-{j}',p['label'],xx-r,yy+r+2,r*2,16,11,ink,True,'center')
            L('xaxis',px,py+ph,px+pw,py+ph,'#B9BBC0',1); L('yaxis',px,py,px,py+ph,'#B9BBC0',1)
            T('xunit',spec.get('x_label',''),px+pw/2-60,py+ph+10,120,18,12,muted,False,'center')
            return ops
        if kind=='matrix2x2':
            d=spec.get('data',{}); quads=d.get('quadrants',[]); items=d.get('items',[])
            if len(quads)!=4: raise ValueError('matrix2x2 requires exactly four quadrants')
            cx=px+pw/2; cy=py+ph/2
            shades=['#F7F2F3','#F2E9EB','#FBF7F0','#F2F0EA']
            positions=[(px,py),(cx,py),(px,cy),(cx,cy)]
            for i,(qx,qy) in enumerate(positions):
                R(f'quad-{i}',qx,qy,pw/2,ph/2,shades[i])
                T(f'qlab-{i}',quads[i],qx+14,qy+12,pw/2-28,24,13,ink,True)
            L('vline',cx,py,cx,py+ph,'#D9DADD',1); L('hline',px,cy,px+pw,cy,'#D9DADD',1)
            T('xlab',spec.get('x_label',''),px+pw/2-80,py+ph+12,160,20,12,muted,False,'center')
            T('ylab',spec.get('y_label',''),x+2,py+ph/2-10,70,20,12,muted,True)
            for j,it in enumerate(items):
                ix=px+it.get('x',0.5)*pw; iy=py+(1-it.get('y',0.5))*ph
                ops.append({'id':f'item-{j}','kind':'dot','x':ix-5,'y':iy-5,'w':10,'h':10,'color':red})
                T(f'itemlab-{j}',it.get('name',''),ix+8,iy-10,120,18,11,ink,True)
            return ops
        if kind=='progress':
            d=spec.get('data',{}); rows=d.get('rows',[])
            if not rows: raise ValueError('progress requires rows')
            vmax=spec.get('max',100); slot=ph/len(rows); bh=min(16,slot*0.34)
            for i,r in enumerate(rows):
                yy=py+slot*(i+.5); v=r.get('value',0); pct=max(0,min(1,v/vmax))
                T(f'name-{i}',r.get('name',f'项{i+1}'),x+2,yy-bh/2-4,px-x-10,20,13,ink,True)
                R(f'track-{i}',px,yy-bh/2,pw,bh,'#ECEDEF')
                R(f'fill-{i}',px,yy-bh/2,pw*pct,bh,r.get('color',red))
                T(f'val-{i}',f'{v:g}{spec.get("unit","")}',px+pw+6,yy-bh/2-2,90,20,12,ink,True)
            return ops
        if kind=='sunburst':
            d=spec.get('data',{}); rings=d.get('rings',[])
            if len(rings)<2: raise ValueError('sunburst requires at least two rings')
            cx=px+pw/2; cy=py+ph/2; Rmax=min(pw,ph)/2*0.86
            for ri,ring in enumerate(rings):
                total=sum(x.get('value',0) for x in ring) or 1; a0=-math.pi/2
                r_in=Rmax*ri/len(rings); r_out=Rmax*(ri+1)/len(rings)-2
                for k,seg in enumerate(ring):
                    a1=a0+2*math.pi*seg.get('value',0)/total
                    col=[red,dark,light,gray,'#B8945A','#4A7C6F'][(k+ri)%6]
                    pts=[]; steps=max(4,int((a1-a0)/0.15))
                    for t in range(steps+1):
                        a=a0+(a1-a0)*t/steps; pts.append([cx+r_out*math.cos(a),cy+r_out*math.sin(a)])
                    for t in range(steps+1):
                        a=a1-(a1-a0)*t/steps; pts.append([cx+r_in*math.cos(a),cy+r_in*math.sin(a)])
                    pts.append(pts[0])
                    ops.append({'id':f'seg-{ri}-{k}','kind':'path','points':pts,'color':col,'width':1,'fill':col})
                    if ri==len(rings)-1 and (a1-a0)>0.4:
                        am=(a0+a1)/2; rr=(r_in+r_out)/2
                        T(f'lab-{ri}-{k}',seg.get('name',''),cx+rr*math.cos(am)-40,cy+rr*math.sin(am)-9,80,18,11,'#FFFFFF',True,'center')
                    a0=a1
            return ops
        if kind=='stacked':
            d=spec.get('data',{}); cats=d.get('categories',[]); series=d.get('series',[])
            if not cats or not series: raise ValueError('stacked requires categories and series')
            for z in series:
                if len(z.get('values',[]))!=len(cats): raise ValueError('stacked series must match categories')
            totals=[sum((z['values'][i] or 0) for z in series) for i in range(len(cats))]
            vmax=max(totals) or 1; slot=pw/len(cats); bw=min(64,slot*0.6)
            pal=spec.get('colors',[red,dark,light,gray,'#B8945A','#4A7C6F'])
            hi=spec.get('highlight')  # 类目名或列表；未命中的类目整体变灰
            def cat_is_hi(i):
                if hi is None: return True
                if isinstance(hi,str): return cats[i]==hi
                return cats[i] in hi
            greys=['#D7DBE0','#C2C8CF','#AEB5BD','#9AA3AD','#868F9A']
            for i in range(len(cats)):
                xx=px+slot*(i+.5); acc=0; on=cat_is_hi(i)
                for si,z in enumerate(series):
                    v=z['values'][i] or 0; h=ph*(v/vmax)
                    segcol=pal[si%len(pal)] if on else greys[si%len(greys)]
                    R(f'seg-{i}-{si}',xx-bw/2,py+ph-acc-h,bw,h,segcol)
                    if h>22: T(f'seglab-{i}-{si}',f'{v:g}',xx-bw/2,py+ph-acc-h+4,bw,18,11,'#FFFFFF',True,'center')
                    acc+=h
                T(f'tot-{i}',f'{totals[i]:g}',xx-bw/2,py+ph-acc-22,bw,18,12,ink,True,'center')
                T(f'cat-{i}',cats[i],xx-slot/2,py+ph+10,slot,20,12,muted,False,'center')
            for si,z in enumerate(series):
                T(f'legend-{si}',z.get('name',''),px+si*160,py-28,150,18,12,pal[si%len(pal)],True)
            return ops
        if kind=='calendar_heat':
            d=spec.get('data',{}); days=d.get('days',[])
            if not days: raise ValueError('calendar_heat requires days')
            vals=[x.get('value') for x in days if x.get('value') is not None]
            if not vals: raise ValueError('calendar_heat has no values')
            vmin=spec.get('value_min',min(vals)); vmax=spec.get('value_max',max(vals))
            if vmax<=vmin: vmax=vmin+1
            weeks=d.get('weeks',53); cw=pw/weeks; ch=ph/7
            def mix(t):
                a=(0xF2,0xE9,0xEB); b=(0xC8,0x10,0x2E)
                return '#%02X%02X%02X'%tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3))
            for x_ in days:
                wk=x_.get('week',0); dy=x_.get('day',0)
                if x_.get('value') is None: continue
                t=(x_['value']-vmin)/(vmax-vmin)
                R(f'cell-{wk}-{dy}',px+cw*wk+1,py+ch*dy+1,cw-2,ch-2,mix(t))
            T('monthlabel',d.get('month_label',''),px,py+ph+8,pw,18,11,muted,False,'center')
            return ops
        if kind=='candlestick':
            d=spec.get('data',{}); candles=d.get('candles',[])
            if not candles: raise ValueError('candlestick requires candles')
            highs=[c.get('high') for c in candles]; lows=[c.get('low') for c in candles]
            if any(not finite(v) for v in highs+lows): raise ValueError('candlestick OHLC must be finite')
            vmin=min(lows); vmax=max(highs)
            if vmax<=vmin: raise ValueError('candlestick range invalid')
            slot=pw/len(candles); bw=min(16,slot*0.6)
            def yy(v): return py+ph-(v-vmin)/(vmax-vmin)*ph
            for i,c in enumerate(candles):
                o,h,l,cl=c['open'],c['high'],c['low'],c['close']
                if not (l<=min(o,cl)<=max(o,cl)<=h): raise ValueError('candlestick OHLC ordering invalid')
                xx=px+slot*(i+.5); up=cl>=o; col=red if up else dark
                L(f'wick-{i}',xx,yy(h),xx,yy(l),col,1)
                R(f'body-{i}',xx-bw/2,yy(max(o,cl)),bw,max(1,abs(yy(o)-yy(cl))),col)
                T(f'lab-{i}',c.get('label',''),xx-slot/2,py+ph+8,slot,18,10,muted,False,'center')
            return ops
        if kind=='parallel':
            d=spec.get('data',{}); axes=d.get('axes',[]); items=d.get('items',[])
            if len(axes)<3 or not items: raise ValueError('parallel requires >=3 axes and items')
            for it in items:
                if len(it.get('values',[]))!=len(axes): raise ValueError('parallel item must have one value per axis')
            ranges=d.get('ranges',{})
            def norm(ai,v):
                lo,hi=ranges.get(axes[ai],[0,1]); return (v-lo)/(hi-lo) if hi>lo else 0.5
            slot=pw/max(1,len(axes)-1)
            for ai,ax in enumerate(axes):
                xx=px+slot*ai; L(f'axis-{ai}',xx,py,xx,py+ph,'#D9DADD',1)
                T(f'axislab-{ai}',ax,xx-60,py-24,120,20,12,ink,True,'center')
            pal=[red,dark,light,gray,'#B8945A','#4A7C6F','#8B6D3C']
            for j,it in enumerate(items):
                col=pal[j%len(pal)]; pts=[]
                for ai,v in enumerate(it['values']):
                    if v is None: continue
                    pts.append([px+slot*ai,py+ph-norm(ai,v)*ph])
                if len(pts)>1: ops.append({'id':f'line-{j}','kind':'path','points':pts,'color':col,'width':2,'fill':None})
                for p_ in pts: ops.append({'id':f'pt-{j}-{int(p_[0])}','kind':'dot','x':p_[0]-3,'y':p_[1]-3,'w':6,'h':6,'color':col})
            return ops
        if kind=='violin':
            d=spec.get('data',{}); groups=d.get('groups',[])
            if not groups: raise ValueError('violin requires groups')
            for g in groups:
                if not g.get('samples'): raise ValueError('violin group requires samples')
            allv=[v for g in groups for v in g['samples']]
            vmin=spec.get('value_min',min(allv)); vmax=spec.get('value_max',max(allv))
            if vmax<=vmin: vmax=vmin+1
            slot=pw/len(groups); half=min(slot*0.34,64)
            def yy(v): return py+ph-(v-vmin)/(vmax-vmin)*ph
            import statistics as _st
            def kde(vals,grid):
                sd=_st.pstdev(vals) or (max(vals)-min(vals) or 1)/4 or 1
                bw=1.06*sd*(len(vals)**-0.2) or sd*0.5 or 1
                out=[]
                for x in grid:
                    ssum=0.0
                    for v in vals:
                        z=(x-v)/bw; ssum+=math.exp(-0.5*z*z)
                    out.append(ssum/(len(vals)*bw*2.5066))
                return out
            npts=40
            for i,g in enumerate(groups):
                vals=sorted(g['samples']); cx=px+slot*(i+.5)
                grid=[vmin+(vmax-vmin)*k/(npts-1) for k in range(npts)]
                dens=kde(vals,grid); dmax=max(dens) or 1
                right=[[cx+half*(dd/dmax),yy(vv)] for vv,dd in zip(grid,dens)]
                left=[[cx-half*(dd/dmax),yy(vv)] for vv,dd in reversed(list(zip(grid,dens)))]
                poly=right+left
                ops.append({'id':f'body-{i}','kind':'path','points':poly,'color':red,'width':1.5,'fill':red,'opacity':0.26})
                med=_st.median(vals); n=len(vals)
                L(f'median-{i}',cx-half*0.35,yy(med),cx+half*0.35,yy(med),dark,2.5)
                T(f'lab-{i}',g.get('name',''),cx-slot/2,py+ph+8,slot,18,11,muted,False,'center')
                T(f'medval-{i}',f'{med:g}',cx-half*0.35,yy(med)-20,half*0.7,16,10,dark,True,'center')
            return ops
        if kind=='ridgeline':
            d=spec.get('data',{}); groups=d.get('groups',[])
            if len(groups)<2: raise ValueError('ridgeline requires >=2 groups')
            allv=[v for g in groups for v in g.get('samples',[])]
            if not allv: raise ValueError('ridgeline has no samples')
            vmin=min(allv); vmax=max(allv); rowh=ph/len(groups)
            def xx_(v): return px+(v-vmin)/(vmax-vmin)*pw
            import statistics as _st2
            for i,g in enumerate(groups):
                vals=sorted(g['samples']); base=py+rowh*(i+1)
                pts=[[xx_(v),base-rowh*0.6*(1-abs(k-(len(vals)-1)/2)/max(1,(len(vals)-1)/2))] for k,v in enumerate(vals)]
                if len(pts)>1: ops.append({'id':f'ridge-{i}','kind':'path','points':pts,'color':red if i%2==0 else dark,'width':2,'fill':None})
                T(f'lab-{i}',g.get('name',''),x+2,base-rowh*0.7,px-x-10,18,12,ink,True)
            return ops
        if kind=='jitter':
            d=spec.get('data',{}); groups=d.get('groups',[])
            if not groups: raise ValueError('jitter requires groups')
            allv=[v for g in groups for v in g.get('values',[])]
            vmin=spec.get('value_min',min(allv)); vmax=spec.get('value_max',max(allv))
            slot=pw/len(groups)
            def xx__(v): return px+(v-vmin)/(vmax-vmin)*pw
            for i,g in enumerate(groups):
                cy=py+ph/2
                for k,v in enumerate(g.get('values',[])):
                    # 确定性伪随机偏移（不用 random）
                    jit=((k*2654435761)%1000/1000-0.5)*40
                    ops.append({'id':f'pt-{i}-{k}','kind':'dot','x':xx__(v)-3,'y':cy+jit-3,'w':6,'h':6,'color':red,'opacity':0.6})
                T(f'lab-{i}',g.get('name',''),px+slot*i+slot/2-40,py+ph-14,80,18,11,muted,False,'center')
                T(f'n-{i}',f'n={len(g.get("values",[]))}',px+slot*i+slot/2-40,py+ph+6,80,16,10,muted,False,'center')
            return ops
        if kind=='stream':
            d=spec.get('data',{}); cats=d.get('categories',[]); series=d.get('series',[])
            if not cats or len(series)<2: raise ValueError('stream requires categories and >=2 series')
            for z in series:
                if len(z.get('values',[]))!=len(cats): raise ValueError('stream series must match categories')
            totals=[sum((z['values'][i] or 0) for z in series) for i in range(len(cats))]
            vmax=max(totals) or 1; pal=spec.get('colors',[red,dark,light,gray,'#B8945A'])
            n=len(cats)
            def xx___(i): return px+pw*i/max(1,n-1)
            lower=[0.0]*n
            for si,z in enumerate(series):
                upper=[lower[i]+(z['values'][i] or 0) for i in range(n)]
                pts=[[xx___(i),py+ph-upper[i]/vmax*ph] for i in range(n)]+[[xx___(i),py+ph-lower[i]/vmax*ph] for i in reversed(range(n))]
                ops.append({'id':f'band-{si}','kind':'path','points':pts,'color':pal[si%len(pal)],'width':1,'fill':pal[si%len(pal)],'opacity':0.6})
                lower=upper
                T(f'legend-{si}',z.get('name',''),px+si*150,py-28,140,18,12,pal[si%len(pal)],True)
            for i in range(0,n,max(1,n//6)): T(f'cat-{i}',cats[i],xx___(i)-30,py+ph+8,60,18,11,muted,False,'center')
            return ops
        if kind=='pictorial':
            d=spec.get('data',{}); items=d.get('items',[]); unit=d.get('unit_value',1)
            if not items or unit<=0: raise ValueError('pictorial requires items and positive unit_value')
            vmax=max(it.get('value',0) for it in items); maxsym=spec.get('max_symbols',20)
            slot=pw/len(items)
            for i,it in enumerate(items):
                nsym=int(round(it.get('value',0)/unit)); nsym=min(nsym,maxsym)
                cx0=px+slot*(i+.5); sym=min(24,slot*0.5/max(1,nsym)**0.5)
                for k in range(nsym):
                    ops.append({'id':f'sym-{i}-{k}','kind':'dot','x':cx0-sym/2,'y':py+ph-(k+1)*sym*1.15,'w':sym,'h':sym,'color':red if k<nsym-1 else dark})
                T(f'val-{i}',f"{it.get('value',0):g}",cx0-slot/2,py+ph-(nsym+1)*sym*1.15-18,slot,18,12,ink,True,'center')
                T(f'lab-{i}',it.get('name',''),cx0-slot/2,py+ph+8,slot,18,11,muted,False,'center')
            T('unitnote',f"1 符号 = {unit:g}",x+2,py,120,18,11,muted)
            return ops
        if kind=='spectrum':
            d=spec.get('data',{}); scale=d.get('scale',{}); items=d.get('items',[])
            if not items: raise ValueError('spectrum requires items')
            lmin=scale.get('min',0); lmax=scale.get('max',100); mid=(lmin+lmax)/2
            barh=min(40,ph/len(items)-10)
            for i,it in enumerate(items):
                yy=py+ (ph/len(items))*(i+.5); v=it.get('value',mid)
                if not finite(v): raise ValueError('spectrum value must be finite')
                R(f'track-{i}',px,yy-barh/2,pw,barh,'#ECEDEF')
                R(f'left-{i}',px,yy-barh/2,pw/2,barh,'#F2E9EB')
                R(f'right-{i}',px+pw/2,yy-barh/2,pw/2,barh,'#E9EFF2')
                vx=px+(v-lmin)/(lmax-lmin)*pw
                ops.append({'id':f'pt-{i}','kind':'dot','x':vx-7,'y':yy-7,'w':14,'h':14,'color':red})
                T(f'lab-{i}',it.get('name',''),x+2,yy-10,px-x-10,20,12,ink,True)
            L('midline',px+pw/2,py,px+pw/2,py+ph,'#B9BBC0',1)
            T('lminlab',f'{lmin:g}',px,py+ph+8,60,16,10,muted); T('lmaxlab',f'{lmax:g}',px+pw-60,py+ph+8,60,16,10,muted,False,'right')
            T('scaleL',scale.get('left_label',''),px,py-24,140,18,11,muted); T('scaleR',scale.get('right_label',''),px+pw-140,py-24,140,18,11,muted,False,'right')
            return ops
        if kind=='waffle':
            d=spec.get('data',{}); items=d.get('items',[])
            if not items: raise ValueError('waffle requires items')
            total=sum(it.get('value',0) for it in items) or 1
            cols=10; rows_=10; cell=min(pw/cols,ph/rows_); gap=2
            pal=spec.get('colors',[red,dark,light,gray,'#B8945A','#4A7C6F'])
            filled=0; seq=[]
            for si,it in enumerate(items):
                n_=int(round(it.get('value',0)/total*100))
                seq+= [si]*n_; 
            for k in range(100):
                r=k//cols; c=k%cols
                col=pal[seq[k]%len(pal)] if k<len(seq) else '#ECEDEF'
                R(f'cell-{k}',px+c*cell+gap/2,py+r*cell+gap/2,cell-gap,cell-gap,col)
            for si,it in enumerate(items):
                T(f'legend-{si}',f"{it.get('name','')} {it.get('value',0)/total*100:.0f}%",px+pw+8,py+si*22,160,20,12,pal[si%len(pal)],True)
            return ops
        if kind=='chord':
            d=spec.get('data',{}); nodes=d.get('nodes',[]); matrix=d.get('matrix',[])
            if len(nodes)<2 or len(matrix)!=len(nodes): raise ValueError('chord requires nodes and square matrix')
            for r in matrix:
                if len(r)!=len(nodes): raise ValueError('chord matrix must be square')
            cx=px+pw/2; cy=py+ph/2; Rr=min(pw,ph)/2*0.72
            n=len(nodes); pal=[red,dark,light,gray,'#B8945A','#4A7C6F']
            ang={}
            for i in range(n):
                a=-math.pi/2+2*math.pi*i/n; ang[i]=a
                ax=cx+Rr*math.cos(a); ay=cy+Rr*math.sin(a)
                ops.append({'id':f'node-{i}','kind':'dot','x':ax-9,'y':ay-9,'w':18,'h':18,'color':pal[i%len(pal)]})
                T(f'nodelab-{i}',nodes[i],cx+(Rr+24)*math.cos(a)-50,cy+(Rr+24)*math.sin(a)-10,100,20,12,ink,True,'center')
            mx=max([matrix[i][j] for i in range(n) for j in range(n)] or [1]) or 1
            for i in range(n):
                for j in range(i+1,n):
                    if matrix[i][j]<=0: continue
                    a1=ang[i]; a2=ang[j]
                    x1=cx+Rr*0.85*math.cos(a1); y1=cy+Rr*0.85*math.sin(a1)
                    x2=cx+Rr*0.85*math.cos(a2); y2=cy+Rr*0.85*math.sin(a2)
                    pts=[[x1,y1],[cx,cy],[x2,y2]]
                    ops.append({'id':f'chord-{i}-{j}','kind':'path','points':pts,'color':pal[i%len(pal)],'width':max(1,int(matrix[i][j]/mx*8)),'fill':None,'opacity':0.5})
            return ops
    cats=data.get('categories',data.get('periods',[])); series=data.get('series',[])
    if not cats or not series:raise ValueError('Chart requires categories/periods and series')
    values=[v for s in series for v in s.get('values',[]) if v is not None]
    if not values:raise ValueError('Chart has no numeric values')
    lo=spec.get('value_min',min(0,min(values)))
    hi=spec.get('value_max',max(0,max(values)) if kind=='bar' else max(values))
    if not finite(lo) or not finite(hi):raise ValueError('Chart preview axis bounds must be finite')
    if hi<=lo:
        if 'value_min' in spec or 'value_max' in spec:raise ValueError('Chart preview axis bounds are invalid')
        hi=lo+1
    if min(values)<lo or max(values)>hi:raise ValueError('Chart preview axis bounds exclude data')
    W,H=spec.get("width",1100),spec.get("height",470); plot_x=x+70;plot_y=y+58;plot_w=W-100;plot_h=H-115
    nested_gaps = nested_column_gaps(spec)
    if nested_gaps and 'plot_area' in spec:
        area = spec['plot_area']
        plot_x, plot_y = x + W * area['x'], y + H * area['y']
        plot_w, plot_h = W * area['w'], H * area['h']
    ops.append(_text('chart-title',spec.get('title',''),x,y,W,40,24,'#292929',True))
    gridlines=spec.get('gridlines','none')
    if gridlines not in ('none','subtle','major'):raise ValueError('gridlines must be none, subtle or major')
    # Preserve numeric meaning in HTML; Office number formats are not Python formats.
    def format_value(value, code=None):
        import re
        if code is None:
            label=f'{value:,.6f}'.rstrip('0').rstrip('.')
            return '0' if label=='-0' else label
        m=re.fullmatch(r'(0|#,##0)(?:\.(0{1,6}))?(%)?',code)
        if not m:raise ValueError('HTML chart supports 0 / #,##0 with up to six decimals and optional %; unsupported number_format: '+str(code))
        from decimal import Decimal, ROUND_HALF_UP
        decimals=len(m.group(2) or '');v=Decimal(str(value))*(100 if m.group(3) else 1)
        v=v.quantize(Decimal(1).scaleb(-decimals),rounding=ROUND_HALF_UP)
        if v==0:v=abs(v)
        return format(v,(',' if m.group(1)=='#,##0' else '')+'.'+str(decimals)+'f')+('%' if m.group(3) else '')
    from decimal import Decimal
    dlo,dhi=Decimal(str(lo)),Decimal(str(hi))
    step=spec.get('value_major_unit')
    if step is not None:
        if not finite(step) or step<=0 or (hi-lo)/step>100:raise ValueError('HTML chart value_major_unit must be positive and yield at most 101 ticks')
        dstep=Decimal(str(step))
        tick_values=[dlo+i*dstep for i in range(int((dhi-dlo)//dstep)+1)]
    else:tick_values=[dhi-(dhi-dlo)*t/4 for t in range(5)]
    labels=[format_value(v,spec.get('number_format')) for v in tick_values]
    if len(set(labels))!=len(labels):raise ValueError('HTML chart number_format hides distinct axis ticks; increase precision or value_major_unit')
    colors=['#861A32','#C8102E','#F2A9B7','#6F7075']
    if kind=='bar':
        from unicodedata import east_asian_width

        font=spec.get('font')
        axis_size=spec.get('axis_font_size',9)*4/3
        value_size=spec.get('data_label_size',9)*4/3
        axis_color=spec.get('label_color','#444444')
        value_color=spec.get('data_label_color',axis_color)
        line_color=spec.get('axis_line_color','#B4B7BD')
        palette=spec.get('colors',colors)
        category_position=spec.get('category_label_position')
        selected=spec.get('data_label_points')
        show_values=spec.get('data_labels',False) or selected is not None
        legend=spec.get('legend',len(series)>1)
        number_format=spec.get('data_label_number_format',spec.get('number_format'))

        def label_width(label,size):
            return size*sum(1 if east_asian_width(char) in ('W','F') else .65 for char in str(label))+12

        category_width=max(label_width(c,axis_size) for c in cats) if category_position!='none' else 0
        tick_padding=max(label_width(label,axis_size) for label in labels)/2
        value_width=max(label_width(format_value(v,number_format),value_size) for v in values) if show_values else 0
        left_padding=max(tick_padding,value_width+6 if lo<0 else 0)
        right_padding=max(tick_padding,value_width+6 if hi>0 else 0)
        header_height=45 if spec.get('title') else 10
        bottom_padding=axis_size*2.1+(30 if legend else 0)
        area=spec.get('plot_area',{'x':0,'y':0,'w':1,'h':1})
        left=max(x+W*area['x'],x+left_padding+(0 if category_position=='high' else category_width))
        right=min(left+W*area['w'],x+W-right_padding-(category_width if category_position=='high' else 0))
        top=max(y+H*area['y'],y+header_height)
        bottom=min(y+H*(area['y']+area['h']),y+H-bottom_padding)
        if right<=left or bottom<=top:raise ValueError('HTML bar chart needs room for the plot and labels')

        def x_pos(value):
            return left+(right-left)*(value-lo)/(hi-lo)

        base=x_pos(max(lo,min(0,hi)))
        for t,(val,label) in enumerate(zip(tick_values,labels)):
            tick=x_pos(float(val))
            if gridlines=='major' or (gridlines=='subtle' and t in (0,len(tick_values)//2,len(tick_values)-1)):
                ops.append(_line(f'grid{t}',tick,top,tick,bottom,'#ECEDEF' if gridlines=='subtle' else '#D9DADD',1))
            ops.append(_text(f'axis-{t}',label,tick-tick_padding,bottom+5,2*tick_padding,axis_size*1.5,axis_size,axis_color,align='center',font=font))
        ops.extend([_line('x-axis',left,bottom,right,bottom,line_color,1),_line('zero-axis',base,top,base,bottom,line_color,1)])
        row_height=(bottom-top)/len(cats)
        overlap=spec.get('overlap',0)/100
        bar_height=row_height/(len(series)-(len(series)-1)*overlap+spec.get('gap_width',150)/100)
        step_between_bars=bar_height*(1-overlap)
        highlights=point_colors(spec,cats,series)
        for i,category in enumerate(cats):
            row_center=bottom-row_height*(i+.5)
            if category_position!='none' and i%label_interval==0:
                after=category_position=='high'
                cat_x=right+right_padding if after else left-left_padding-category_width
                ops.append(_text(f'cat-{i}',category,cat_x,row_center-axis_size*.75,category_width,axis_size*1.5,axis_size,axis_color,align='left' if after else 'right',font=font))
            for si,s in enumerate(series):
                vals=s.get('values',[])
                if i>=len(vals) or vals[i] is None:continue
                value=vals[i]
                name=s.get('name','Series')
                color=highlights.get(name,{}).get(str(category),palette[si%len(palette)])
                tip=x_pos(value)
                cy=row_center+(si-(len(series)-1)/2)*step_between_bars
                if tip!=base:
                    ops.append(_rect(f's{si}-bar{i}',min(base,tip),cy-bar_height/2,abs(tip-base),bar_height,color))
                if (category in selected.get(name,[]) if selected is not None else show_values):
                    label=format_value(value,number_format)
                    width=label_width(label,value_size)
                    positive=value>=0
                    start=tip+6 if positive else tip-width-6
                    position=spec.get('data_label_position')
                    if abs(tip-base)>=width+8:
                        if position=='center':start=(base+tip-width)/2
                        elif position=='inside_end':start=tip-width-4 if positive else tip+4
                        elif position=='inside_base':start=base+4 if positive else base-width-4
                    ops.append(_text(f'value-{si}-{i}',label,start,cy-value_size*.75,width,value_size*1.5,value_size,value_color,align='left' if positive else 'right',font=font))
        if legend:
            legend_x=left
            legend_y=y+H-axis_size*1.5-4
            for si,s in enumerate(series):
                name=s.get('name','Series')
                width=label_width(name,axis_size)
                ops.append(_rect(f'key-{si}',legend_x,legend_y+4,10,10,palette[si%len(palette)]))
                ops.append(_text(f'legend-{si}',name,legend_x+16,legend_y,width,axis_size*1.5,axis_size,spec.get('legend_color',axis_color),font=font))
                legend_x+=width+24
        return ops
    for t,(val,label) in enumerate(zip(tick_values,labels)):
        yy=plot_y+plot_h*(hi-float(val))/(hi-lo)
        if gridlines=='major' or (gridlines=='subtle' and t in (0,len(tick_values)//2,len(tick_values)-1)):
            color='#ECEDEF' if gridlines=='subtle' else '#D9DADD'
            ops.append(_line(f'grid{t}',plot_x,yy,plot_x+plot_w,yy,color,1))
        if nested_gaps:
            axis_size=spec.get('axis_font_size', 9)*4/3
            ops.append(_text(f'tick{t}',label,x,yy-11,max(1,plot_x-x-8),25,axis_size,spec.get('label_color','#666666'),align='right',font=spec.get('font','Microsoft YaHei')))
        else:
            ops.append(_text(f'tick{t}',label,x,yy-10,62,22,13,'#777777'))
    if nested_gaps:
        zero = plot_y+plot_h*hi/(hi-lo)
        ops.append(_line('zero-axis',plot_x,zero,plot_x+plot_w,zero,spec.get('axis_line_color','#B4B7BD'),1))
    if kind == "scatter":
        xlo, xhi, groups = scatter_domain(spec)
        xstep = spec.get("x_major_unit", (xhi-xlo)/4)
        label_color = spec.get("label_color", "#666666")
        x_position = lambda v: plot_x + plot_w*(v-xlo)/(xhi-xlo)
        for i in range(int((xhi-xlo)/xstep + 1e-9)+1):
            v, xx = xlo+i*xstep, x_position(xlo+i*xstep)
            ops.append(_text(f"x-tick-{i}", f"{v:g}", xx-24, plot_y+plot_h+9, 48, 24, 13, label_color, align="center"))
        ops.append(_line("x-axis", plot_x, plot_y+plot_h, plot_x+plot_w, plot_y+plot_h, "#C1CBD6", 1))
        for i, pairs in enumerate(groups):
            palette = spec.get("colors", colors)
            color = palette[i % len(palette)]
            pts = [[x_position(xv), plot_y+plot_h*(hi-yv)/(hi-lo)] for xv, yv in pairs]
            if spec.get("scatter_mode", "lines") == "lines" and len(pts) > 1:
                ops.append({"id":f"s{i}-line","kind":"path","points":pts,"color":color,"width":spec.get("line_width", 2),"fill":None})
            diameter = spec.get("marker_size", 6)*4/3
            if diameter:
                for j, (xx, yy) in enumerate(pts):
                    ops.append({"id":f"s{i}-p{j}","kind":"dot","x":xx-diameter/2,"y":yy-diameter/2,"w":diameter,"h":diameter,"color":color})
        return ops
    highlights=point_colors(spec,cats,series)
    for si,s in enumerate(series):
        color=spec.get('colors',colors)[si%len(spec.get('colors',colors))]
        if kind=='column':
            vals=s.get('values',[]); slot=plot_w/max(1,len(cats)); bw=min(58,slot*.62/max(1,len(series)))
            offset=(si-(len(series)-1)/2)*bw
            if nested_gaps:
                bw=slot/(1+nested_gaps[si]/100)
                offset=0
            for i,v in enumerate(vals):
                if v is None:continue
                xx=plot_x+slot*(i+.5)+offset; yy=plot_y+plot_h*(hi-v)/(hi-lo); base=plot_y+plot_h*(hi-0)/(hi-lo)
                point_color=highlights.get(s.get('name','Series'),{}).get(str(cats[i]),color)
                if not nested_gaps or v!=0:
                    ops.append({'id':f's{si}-bar{i}','kind':'rect','x':xx-bw/2,'y':min(yy,base),'w':bw,'h':abs(base-yy) if nested_gaps else max(2,abs(base-yy)),'color':point_color})
                if spec.get('data_labels'):ops.append(_text(f's{si}-label{i}',format_value(v,spec.get('data_label_number_format',spec.get('number_format'))),xx-35,yy-22,70,18,12,color,True))
        else:
            pts=[]
            for i,v in enumerate(s.get('values',[])):
                if v is None:continue
                px=plot_x+(plot_w*i/max(1,len(cats)-1));py=plot_y+plot_h*(hi-v)/(hi-lo);pts.append([px,py]);ops.append({'id':f's{si}-p{i}','kind':'dot','x':px-5,'y':py-5,'w':10,'h':10,'color':color})
            if len(pts)>1:ops.append({'id':f's{si}-line','kind':'path','points':pts,'color':color,'width':3,'fill':None})
    if spec.get('category_label_position') != 'none':
        for i in range(0,len(cats),label_interval):
            c=cats[i]
            cx=plot_x+plot_w*((i+.5)/len(cats) if kind=='column' else i/max(1,len(cats)-1))
            ops.append(_text(f'cat{i}',c,cx-35,plot_y+plot_h+12,70,24,13,'#666666',align='center'))
    return ops


def resolve_image_paths(deck, base_dir):
    """Return a copy with image paths relative to the input JSON, never the CWD."""
    from pathlib import Path
    import re
    result=copy.deepcopy(deck)
    for page in result.get('pages',[]):
        for item in page.get('components',[]):
            if item.get('type')!='image':continue
            raw=item.get('path')
            if not isinstance(raw,str) or not raw.strip():raise ValueError('image requires a local path')
            if raw.startswith(('//','\\\\')) or re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*://',raw) or raw.startswith('data:'):
                raise ValueError('image path must be a local file, not a URL or network path')
            path=Path(raw)
            item['path']=str((path if path.is_absolute() else Path(base_dir)/path).resolve())
            fragment=item.get('native_fragment')
            if fragment is not None:
                if not isinstance(fragment,dict):raise ValueError('native_fragment requires an object')
                raw=fragment.get('source_pptx')
                if not isinstance(raw,str) or not raw.strip():raise ValueError('native_fragment requires a local source_pptx')
                if raw.startswith(('//','\\\\')) or re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*://',raw) or raw.startswith('data:'):
                    raise ValueError('native_fragment source_pptx must be a local file')
                path=Path(raw)
                fragment['source_pptx']=str((path if path.is_absolute() else Path(base_dir)/path).resolve())
    return result


def image_op(item):
    """Embed validated raster bytes; pixels remain non-editable image content."""
    import base64, io
    from pathlib import Path
    from PIL import Image
    for key in ('x','y','w','h'):
        value=item.get(key)
        if not finite(value) or (key in ('w','h') and value<=0):
            raise ValueError('image requires finite x/y and positive w/h')
    path=Path(item['path'])
    if not path.is_file():raise FileNotFoundError('Image file not found: '+str(path))
    raw=path.read_bytes()
    try:
        with Image.open(io.BytesIO(raw)) as im:
            fmt=im.format; iw,ih=im.size; im.verify()
    except Exception as exc:
        raise ValueError('Invalid raster image: '+str(path)) from exc
    if fmt not in ('PNG','JPEG'):
        raise ValueError('Image format must be PNG or JPEG: '+str(fmt))
    fit=item.get('fit','stretch')
    if fit not in ('stretch','contain','cover'):raise ValueError('image fit must be stretch, contain or cover')
    frame_shape=item.get('frame_shape','rectangle')
    if frame_shape not in ('rectangle','ellipse'):
        raise ValueError('image frame_shape must be rectangle or ellipse')
    if frame_shape!='rectangle' and item.get('native_fragment'):
        raise ValueError('image frame_shape requires an ordinary editable picture')
    frame_border=item.get('frame_border')
    if frame_border is not None:
        color=frame_border.get('color') if isinstance(frame_border,dict) else None
        width=frame_border.get('width') if isinstance(frame_border,dict) else None
        if (not isinstance(color,str) or len(color)!=7 or color[0]!='#'
                or any(ch not in '0123456789abcdefABCDEF' for ch in color[1:])
                or not finite(width) or width<=0):
            raise ValueError('image frame_border requires a #RRGGBB color and positive width')
        if item.get('native_fragment'):
            raise ValueError('image frame_border requires an ordinary editable picture')
    focal=item.get('focal_point',[.5,.5])
    if 'focal_point' in item and fit!='cover':raise ValueError('image focal_point requires cover')
    if not isinstance(focal,(list,tuple)) or len(focal)!=2 or any(not finite(v) or not 0<=v<=1 for v in focal):
        raise ValueError('image focal_point requires two finite coordinates in [0,1]')
    if item.get('native_fragment') and fit!='stretch':raise ValueError('image fit is only supported for ordinary images, not native_fragment')
    x,y,w,h=(item[k] for k in ('x','y','w','h'))
    crop=[0.,0.,0.,0.]  # left, top, right, bottom: fractions of original pixels
    if fit=='contain':
        scale=min(w/iw,h/ih);nw,nh=iw*scale,ih*scale
        x+=(w-nw)/2;y+=(h-nh)/2;w,h=nw,nh
    elif fit=='cover':
        scale=max(w/iw,h/ih);rw,rh=iw*scale,ih*scale
        if not all(finite(v) and v>0 for v in (rw,rh)):
            raise ValueError('image cover geometry exceeds finite rendering range')
        visible_w,visible_h=w/rw,h/rh
        if not all(finite(v) and v>0 for v in (visible_w,visible_h)):
            raise ValueError('image cover leaves no representable visible area')
        # Keep the requested source point at frame center, clamped at image edges.
        left=max(0.,min(1-visible_w,focal[0]-visible_w/2))
        top=max(0.,min(1-visible_h,focal[1]-visible_h/2))
        crop=[left,top,max(0.,1-visible_w-left),max(0.,1-visible_h-top)]
        for first,last in ((crop[0],crop[2]),(crop[1],crop[3])):
            # SVG uses float remainders; PPTX srcRect rounds to 1/100000 units.
            if 1-first-last<=0 or 100000-round(first*100000)-round(last*100000)<=0:
                raise ValueError('image cover crop leaves no visible area at PPTX precision')
    if 'source_crop' in item:
        # Explicit fractions in original-pixel space, shared by SVG and PPTX.
        # Stretch is deliberate: cover/focal-point composition stays a separate route.
        if fit != 'stretch' or item.get('native_fragment'):
            raise ValueError('source_crop requires an ordinary image with fit=stretch')
        requested=item['source_crop']
        if not isinstance(requested,(list,tuple)) or len(requested)!=4 or any(not finite(v) or not 0<=v<1 for v in requested):
            raise ValueError('source_crop requires four finite fractions in [0,1)')
        for first,last in ((requested[0],requested[2]),(requested[1],requested[3])):
            if 1-first-last<=0 or 100000-round(first*100000)-round(last*100000)<=0:
                raise ValueError('source_crop leaves no visible area at PPTX precision')
        crop=list(requested)
    mime='image/png' if fmt=='PNG' else 'image/jpeg'
    return {'id':'image','kind':'image','path':str(path),'x':x,'y':y,
            'w':w,'h':h,'fit':fit,'crop':crop,'frame_shape':frame_shape,'frame_border':frame_border,
            'data_uri':'data:'+mime+';base64,'+base64.b64encode(raw).decode('ascii'),
            'alt':str(item.get('alt',''))}


def component(item):
    kind=item['type']; cid=item['id']
    if kind=='primitives':ops=copy.deepcopy(item['ops']);receipt={'renderer':'slide-master-primitives'}
    elif kind=='kpi':ops=_kpi(item['spec'],item.get('at',[0,0]),item.get('palette','#C8102E'));receipt={'renderer':'slide-master-kpi'}
    elif kind=='chart':
        from design_composition import style_chart_ops
        ops=style_chart_ops(_chart_ops(item['spec'],item.get('at',[0,0])),item['spec']);receipt={'renderer':'slide-master-chart-preview'}
    elif kind=='image':ops=[image_op(item)];receipt={'renderer':'slide-master-embedded-raster','pixel_editable':False}
    else:raise ValueError('Unsupported component route: '+str(kind))
    for i,op in enumerate(ops):
        if op.get('kind')=='path':path_commands(op)
        op['id']=f"{cid}--{op.get('id',i)}";op.setdefault('bold',False)
    return ops,receipt


def compile_page(page,size):
    ops=[];receipts=[];ids=set()
    for c in page['components']:
        if c['id'] in ids:raise ValueError('Duplicate component ID')
        ids.add(c['id']);batch,receipt=component(c);ops.extend(batch);receipts.append({'id':c['id'],**receipt})
    return {'id':page['id'],'title':page['title'],'background':page.get('background','#FFFFFF'),'width':size[0],'height':size[1],'ops':ops,'receipts':receipts,'logic':page.get('logic'),'evidence':page.get('evidence',[])}


def ppt_page(scene):
    # Compatibility projection only; the actual PPTX writer is scripts/native_pptx.py.
    return {'page_id':scene['id'],'width':scene['width'],'height':scene['height'],'background':scene['background'],'elements':scene['ops']}

















