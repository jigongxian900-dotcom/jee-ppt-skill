"""Native editable PPTX writer owned by Slide Master. Requires python-pptx; no Skill/backend imports."""
from pathlib import Path
from copy import deepcopy
from text_baseline import is_single_line, effective_line_height
from text_runs import validated_runs, validated_text_effects
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION, XL_TICK_MARK, XL_MARKER_STYLE, XL_TICK_LABEL_POSITION
from pptx.chart.data import CategoryChartData, XyChartData
from pptx.oxml.ns import qn
import io, json, math
from engine import doughnut_hole_size, image_op, resolve_image_paths, path_commands, percent_bar_rows, point_colors, native_waterfall_data, native_waterfall_formulas, scatter_domain, vector_chart_output
from engine import category_label_interval, nested_column_gaps
from pptx.oxml.xmlchemy import OxmlElement

DPI=96
FONT='Microsoft YaHei'
WATERFALL_REL='urn:slide-master:native-waterfall:v1'


def waterfall_workbook(model):
    """Write source inputs and formula caches, without Excel or imported charts."""
    import xlsxwriter
    stream=io.BytesIO();wb=xlsxwriter.Workbook(stream,{'in_memory':True});ws=wb.add_worksheet('Sheet1')
    wb.set_calc_mode('auto');normal=wb.add_format({'num_format':'#,##0.000000'})
    edit=wb.add_format({'num_format':'#,##0.000000','bg_color':'#FFF2CC'})
    ws.write_row(0,0,['category','base','increase','decrease','total','input (edit yellow only)','cumulative'])
    ws.set_column('A:A',22);ws.set_column('B:G',24);ws.freeze_panes(1,1)
    formulas=native_waterfall_formulas(len(model['categories']))
    for i,category in enumerate(model['categories']):
        r=i+2;ws.write_string(i+1,0,category)
        for j,s in enumerate(model['series'],1):ws.write_formula(i+1,j,formulas[f'{chr(65+j)}{r}'],normal,s['values'][i])
        if i<len(model['inputs']):ws.write_number(i+1,5,model['inputs'][i],edit)
        else:ws.write_formula(i+1,5,formulas[f'F{r}'],normal,model['cumulative'][i])
        ws.write_formula(i+1,6,formulas[f'G{r}'],normal,model['cumulative'][i])
    ws.write('I1','Native stacked-column waterfall, not Office waterfall type')
    ws.write('I2','Edit yellow F cells; calculate/save Excel, then run chart_bindings.py on saved PPTX.')
    ws.write('I3','Cumulative values must remain nonnegative and inside the fixed value axis. Do not add rows or edit formulas.')
    wb.close();return stream.getvalue()


def _finish_waterfall(chart,model,spec):
    from copy import deepcopy
    from pptx.opc.package import Part
    from pptx.opc.packuri import PackURI
    chart.series[0].format.fill.background();chart.series[0].format.line.fill.background()
    decimals=spec.get('value_decimals',0);fmt='#,##0'+('.'+'0'*decimals if decimals else '')
    defaults=chart.plots[0]._element.find(qn('c:dLbls'))
    for i,ser in enumerate(chart.series):
        ser.format.line.fill.background()
        if not spec.get('data_labels', True):
            continue
        labels=OxmlElement('c:dLbls')
        if defaults is not None:
            for child in defaults:labels.append(deepcopy(child))
        for tag in ('numFmt','showVal'):
            for node in list(labels.findall(qn('c:'+tag))):labels.remove(node)
        num=OxmlElement('c:numFmt');num.set('formatCode',('+' if i==1 else '-' if i==2 else '')+fmt+';'+('-'+fmt)+';""');num.set('sourceLinked','0');labels.insert(0,num)
        show=OxmlElement('c:showVal');show.set('val','1' if i>0 and spec.get('data_labels',True) else '0')
        following=next((e for e in labels if e.tag in tuple(qn('c:'+t) for t in ('showCatName','showSerName','showPercent','showBubbleSize','separator','showLeaderLines','leaderLines','extLst'))),None)
        if following is None:labels.append(show)
        else:labels.insert(labels.index(following),show)
        if i==3 and spec.get('data_labels',True):
            # Endpoint zero is a real total. A page may place its own bound endpoint label.
            for index in (0,len(model['categories'])-1):
                label=OxmlElement('c:dLbl');idx=OxmlElement('c:idx');idx.set('val',str(index));label.append(idx)
                num=OxmlElement('c:numFmt');num.set('formatCode',fmt);num.set('sourceLinked','0');label.append(num)
                for tag in ('txPr','dLblPos'):
                    style=defaults.find(qn('c:'+tag)) if defaults is not None else None
                    if style is not None:label.append(deepcopy(style))
                option = 'show_start_label' if index == 0 else 'show_end_label'
                for tag,value in [('showLegendKey','0'),('showVal','1' if spec.get(option, True) else '0'),('showCatName','0'),('showSerName','0'),('showPercent','0'),('showBubbleSize','0')]:
                    show=OxmlElement('c:'+tag);show.set('val',value);label.append(show)
                labels.insert(0,label)
        following=ser._element.find(qn('c:cat'));ser._element.insert(ser._element.index(following),labels)
    chart.part.chart_workbook.update_from_xlsx_blob(waterfall_workbook(model))
    # A per-chart contract survives attaching/replacing normal text bindings.
    contract={'schema':'slide-master/native-waterfall/v1','categories':model['categories'],'route':'native-stacked-column','value_min':0}
    if 'value_max' in spec:contract['value_max']=spec['value_max']
    name=str(chart.part.partname).replace('.xml','-waterfall.json')
    part=Part(PackURI(name),'application/json',chart.part.package,json.dumps(contract,ensure_ascii=False).encode('utf8'))
    chart.part.relate_to(part,WATERFALL_REL)

def rgb(value):
    s=str(value).lstrip('#')
    if len(s)!=6: raise ValueError(f'Expected #RRGGBB, got {value}')
    return RGBColor(int(s[0:2],16),int(s[2:4],16),int(s[4:6],16))
def I(v):return Inches(float(v)/DPI)
def set_font(run,size,color,bold=False,name=FONT,italic=False):
    run.font.name=name
    pr=run._r.get_or_add_rPr()
    pr.attrib.pop(qn('a:ea'),None)
    ea=pr.find(qn('a:ea'))
    if ea is None:ea=OxmlElement('a:ea');pr.append(ea)
    ea.set('typeface',name)
    run.font.size=Pt(float(size)*72/DPI);run.font.bold=bool(bold);run.font.italic=bool(italic);run.font.color.rgb=rgb(color)


def apply_text_effects(run, effects):
    props = run._r.get_or_add_rPr()

    def color_node(color):
        node = OxmlElement('a:srgbClr')
        node.set('val', color[1:].upper())
        return node

    tracking = effects.get('tracking', 0)
    if tracking:
        props.set('spc', str(round(tracking * 75)))
    outline = effects.get('outline')
    if outline:
        stroke = OxmlElement('a:ln')
        stroke.set('w', str(round(outline['width'] * 9525)))
        stroke.set('cap', 'rnd')
        fill = OxmlElement('a:solidFill')
        fill.append(color_node(outline['color']))
        stroke.append(fill)
        stroke.append(OxmlElement('a:round'))
        props.insert(0, stroke)
    if 'gradient' in effects:
        gradient = OxmlElement('a:gradFill')
        gradient.set('rotWithShape', '1')
        stops = OxmlElement('a:gsLst')
        for position, color in zip(('0', '100000'), effects['gradient']):
            stop = OxmlElement('a:gs')
            stop.set('pos', position)
            stop.append(color_node(color))
            stops.append(stop)
        gradient.append(stops)
        line = OxmlElement('a:lin')
        line.set('ang', '5400000')
        line.set('scaled', '1')
        gradient.append(line)
        props.replace(props.find(qn('a:solidFill')), gradient)


def add_text(slide,o):
    runs=validated_runs(o)
    effects=validated_text_effects(o)
    single=is_single_line(o)
    sh=slide.shapes.add_textbox(I(o['x']),I(o['y']),I(o['w']),I(o['h']));sh.name=o['id'];tf=sh.text_frame;tf.clear();tf.word_wrap=not single
    if runs is not None:tf.auto_size=MSO_AUTO_SIZE.NONE
    tf.margin_left=Pt(0);tf.margin_right=Pt(0);tf.margin_top=Pt(0);tf.margin_bottom=Pt(0);tf.vertical_anchor=MSO_ANCHOR.TOP
    for j,line in enumerate(str(o.get('text','')).split('\n')):
        p=tf.paragraphs[0] if j==0 else tf.add_paragraph();p.space_before=Pt(0);p.space_after=Pt(0);p.alignment={'center':PP_ALIGN.CENTER,'right':PP_ALIGN.RIGHT}.get(o.get('align','left'),PP_ALIGN.LEFT)
        p.line_spacing=effective_line_height(o)
        for spec in runs if runs is not None else [dict(text=line,color=o.get('color','#292929'),bold=o.get('bold',False),italic=o.get('italic',False))]:
            r=p.add_run();r.text=spec['text'];set_font(r,o.get('size',18),spec['color'],spec['bold'],o.get('font',FONT),spec['italic'])
            if effects:
                apply_text_effects(r, effects)
    return sh
def clear_effects(sh):
    # Explicit empty effects override the default Office theme shadow.
    sppr = sh._element.find(qn('p:spPr'))
    if sppr is not None:
        for node in list(sppr):
            if node.tag in (qn('a:effectLst'), qn('a:effectDag')):
                sppr.remove(node)
        sppr.append(OxmlElement('a:effectLst'))
    style = sh._element.find(qn('p:style'))
    if style is not None:
        effect_ref = style.find(qn('a:effectRef'))
        if effect_ref is not None:
            effect_ref.set('idx', '0')
    return sh


def apply_opacity(sh, opacity):
    if opacity is None:
        return
    value = float(opacity)
    if not math.isfinite(value) or not 0 <= value <= 1:
        raise ValueError('opacity must be between 0 and 1')
    for color in sh._element.findall('.//' + qn('a:srgbClr')):
        for alpha in list(color.findall(qn('a:alpha'))):
            color.remove(alpha)
        alpha = OxmlElement('a:alpha'); alpha.set('val', str(round(value * 100000)))
        color.append(alpha)


def add_command_path(slide, commands):
    # Control-point bounds contain Bezier curves. Use EMU local coordinates so
    # there is no sampled approximation and each control point survives export.
    points=[(I(c[i]),I(c[i+1])) for c in commands for i in range(1,len(c),2)]
    left=min(p[0] for p in points);top=min(p[1] for p in points)
    width=max(1,max(p[0] for p in points)-left);height=max(1,max(p[1] for p in points)-top)
    sh=slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,left,top,width,height)
    sppr=sh._element.find(qn('p:spPr'))
    old=sppr.find(qn('a:prstGeom'));sppr.remove(old)
    geom=OxmlElement('a:custGeom')
    for name in ('avLst','gdLst','ahLst','cxnLst'):geom.append(OxmlElement('a:'+name))
    rect=OxmlElement('a:rect')
    for key,val in [('l','0'),('t','0'),('r','r'),('b','b')]:rect.set(key,val)
    geom.append(rect);paths=OxmlElement('a:pathLst');path=OxmlElement('a:path')
    path.set('w',str(width));path.set('h',str(height))
    tags={'M':'moveTo','L':'lnTo','C':'cubicBezTo','Q':'quadBezTo','Z':'close'}
    for c in commands:
        node=OxmlElement('a:'+tags[c[0]])
        for i in range(1,len(c),2):
            pt=OxmlElement('a:pt');pt.set('x',str(I(c[i])-left));pt.set('y',str(I(c[i+1])-top));node.append(pt)
        path.append(node)
    paths.append(path);geom.append(paths);sppr.insert(1,geom)
    return sh


def add_primitive(slide,o):
    k=o['kind']
    if k=='text':return add_text(slide,o)
    if k=='rect':
        sh=slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,I(o['x']),I(o['y']),I(o['w']),I(o['h']));sh.name=o['id'];sh.fill.solid();sh.fill.fore_color.rgb=rgb(o.get('color','#FFFFFF'));sh.line.fill.background();clear_effects(sh);apply_opacity(sh,o.get('opacity'));return sh
    if k=='dot':
        sh=slide.shapes.add_shape(MSO_SHAPE.OVAL,I(o['x']),I(o['y']),I(o['w']),I(o['h']));sh.name=o['id'];sh.fill.solid();sh.fill.fore_color.rgb=rgb(o.get('color','#C8102E'));sh.line.fill.background();clear_effects(sh);apply_opacity(sh,o.get('opacity'));return sh
    if k=='path':
        commands=path_commands(o)
        if commands is not None:
            sh=add_command_path(slide,commands)
        else:
            pts=o.get('points',[])
            if len(pts)<2:return None
            # Preserve the legacy point-list route exactly.
            fb=slide.shapes.build_freeform(pts[0][0],pts[0][1],scale=I(1))
            fb.add_line_segments(pts[1:],close=bool(o.get('fill')))
            sh=fb.convert_to_shape()
        sh.name=o['id']
        if o.get('fill'):
            sh.fill.solid();sh.fill.fore_color.rgb=rgb(o['fill'])
        else:
            sh.fill.background()
        width = float(o.get('width', 2))
        if width:
            sh.line.color.rgb=rgb(o.get('color','#333333'))
            sh.line.width=Pt(width*72/DPI)
        else:
            sh.line.fill.background()
        ln=sh._element.find(qn('p:spPr')).find(qn('a:ln'))
        for join in list(ln):
            if join.tag in (qn('a:miter'),qn('a:bevel'),qn('a:round')):ln.remove(join)
        ln.append(OxmlElement('a:round'))
        clear_effects(sh);apply_opacity(sh,o.get('opacity'))
        return sh
    raise ValueError('Unsupported primitive kind: '+str(k))

def _chart_options(spec):
    """Validate explicit presentation controls before creating a chart object."""
    def number(key,lo=None,hi=None,integer=False):
        if key not in spec:return
        v=spec[key]
        if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v):raise ValueError(f'{key} must be a finite number')
        if (lo is not None and v<lo) or (hi is not None and v>hi) or (integer and int(v)!=v):raise ValueError(f'{key} is outside its allowed range')
    for key in ('legend','transparent_background'):
        if key in spec and not isinstance(spec[key],bool):raise ValueError(f'{key} must be boolean')
    for key in ('value_min','value_max'):number(key)
    for key in ('value_major_unit','data_label_size','line_width'):number(key,0.01)
    number('marker_size',0,72,True)
    if 0<spec.get('marker_size',6)<2:raise ValueError('marker_size must be 0 or 2..72')
    number('gap_width',0,500,True);number('overlap',-100,100,True)
    if 'value_min' in spec and 'value_max' in spec and spec['value_max']<=spec['value_min']:raise ValueError('value_max must exceed value_min')
    for key in ('number_format','data_label_number_format'):
        if key in spec and (not isinstance(spec[key],str) or not spec[key]):raise ValueError(f'{key} must be a non-empty string')
    positions={'above','below','best_fit','center','inside_base','inside_end','left','outside_end','right'}
    if 'data_label_position' in spec and spec['data_label_position'] not in positions:raise ValueError('Unsupported data_label_position')
    if 'category_label_position' in spec and spec['category_label_position'] not in ('low','high','next_to_axis','none'):raise ValueError('Unsupported category_label_position')
    if 'plot_area' in spec:
        box=spec['plot_area']
        if not isinstance(box,dict) or set(box)!={'x','y','w','h'}:raise ValueError('plot_area requires x,y,w,h')
        if any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) for v in box.values()):raise ValueError('plot_area coordinates must be finite numbers')
        if not (0<=box['x']<1 and 0<=box['y']<1 and 0<box['w']<=1 and 0<box['h']<=1 and box['x']+box['w']<=1.0000001 and box['y']+box['h']<=1.0000001):raise ValueError('plot_area must fit normalized chart bounds')


def _chart_layout_and_background(chart,spec):
    plot=chart._chartSpace.chart.plotArea
    if 'plot_area' in spec:
        layout=plot.find(qn('c:layout'))
        if layout is None:layout=OxmlElement('c:layout');plot.insert(0,layout)
        for node in list(layout):layout.remove(node)
        manual=OxmlElement('c:manualLayout')
        # Inner target specifies the data rectangle, excluding axis labels.
        for tag,val in [('layoutTarget','inner'),('xMode','factor'),('yMode','factor'),('wMode','factor'),('hMode','factor')]:
            e=OxmlElement('c:'+tag);e.set('val',val);manual.append(e)
        for tag in ('x','y','w','h'):
            e=OxmlElement('c:'+tag);e.set('val',str(spec['plot_area'][tag]));manual.append(e)
        layout.append(manual)
    if spec.get('transparent_background',True):
        for parent in (chart._chartSpace,plot):
            sp=parent.find(qn('c:spPr'))
            if sp is None:
                sp=OxmlElement('c:spPr')
                successors=(('c:txPr','c:externalData','c:printSettings','c:userShapes','c:extLst') if parent is chart._chartSpace else ('c:extLst',))
                first=next((n for n in parent if n.tag in tuple(qn(t) for t in successors)),None)
                if first is None:parent.append(sp)
                else:parent.insert(parent.index(first),sp)
            for node in list(sp):
                if node.tag in (qn('a:noFill'),qn('a:solidFill'),qn('a:gradFill'),qn('a:pattFill'),qn('a:blipFill'),qn('a:ln')):sp.remove(node)
            sp.append(OxmlElement('a:noFill'));line=OxmlElement('a:ln');line.append(OxmlElement('a:noFill'));sp.append(line)


def _nest_column_plots(chart, gaps):
    """Keep both series in the same workbook and on the same pair of axes."""
    rear = chart.plots[0]
    rear.gap_width = gaps[0]
    rear.overlap = 100
    rear_element = rear._element
    front_element = deepcopy(rear_element)
    rear_element.remove(rear_element.findall(qn('c:ser'))[1])
    front_element.remove(front_element.findall(qn('c:ser'))[0])
    front_element.find(qn('c:gapWidth')).set('val', str(int(gaps[1])))
    rear_element.addnext(front_element)


def add_chart(slide,comp,px,py,pw,ph):
    spec=comp['spec'];waterfall=None;original=spec
    label_interval=category_label_interval(spec)
    nested_gaps = nested_column_gaps(spec)
    percent_stack='grouping' in spec
    if percent_stack:percent_bar_rows(spec)
    if spec.get('kind')=='waterfall':
        waterfall=native_waterfall_data(spec)
        colors=spec.get('waterfall_colors',{})
        if not isinstance(colors,dict) or set(colors)-{'increase','decrease','total'}:raise ValueError('waterfall_colors supports increase, decrease and total')
        spec={**spec,'kind':'column','data':waterfall,'legend':False,'overlap':100,'value_min':0,
              'data_labels':spec.get('data_labels',True),'data_label_position':spec.get('data_label_position','center'),
              'data_label_color':spec.get('data_label_color','#233847'),
              'colors':['#FFFFFF',colors.get('increase','#B4D1C4'),colors.get('decrease','#E7B5AE'),colors.get('total','#DEE7E8')]}
        for color in spec['colors']:rgb(color)
    data=spec.get('data',{});kind=spec.get('kind');cats=data.get('categories',data.get('periods',[]));series=data.get('series',[])
    highlights=point_colors(spec,cats,series)
    if kind=='table_chart':
        if spec.get('presentation') == 'compact':
            from engine import compact_table_marks, compact_table_model
            model = compact_table_model(spec)
            values = model['values']
            shape = slide.shapes.add_table(len(values), len(values[0]), I(px), I(py), I(pw), I(ph))
            shape.name = comp['id']
            table = shape.table
            table.first_row = False
            table.horz_banding = False
            for col, width in zip(table.columns, model['widths']):
                col.width = I(width)
            for j, row in enumerate(values):
                table.rows[j].height = I(model['row_height'])
                for i, value in enumerate(row):
                    cell = table.cell(j, i)
                    cell.text = value
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = rgb(model['fills'][j])
                    cell.margin_top = cell.margin_bottom = I(0)
                    pad = model['bar_pads'][j] if i == model['signed_index'] else 0
                    cell.margin_left = I(2)
                    cell.margin_right = I(2+pad)
                    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                    paragraph = cell.text_frame.paragraphs[0]
                    paragraph.alignment = PP_ALIGN.RIGHT if pad else PP_ALIGN.CENTER
                    for run in paragraph.runs:
                        set_font(run, model['font_size'], model['colors'][j][i], j in model['bold_rows'] or i==0, model['font'])
            for op in compact_table_marks(model,px,py,comp['id']):
                add_primitive(slide,op)
            return shape
        cols=data.get('columns',[]);rows=data.get('rows',[]);ncol=len(cols)+1;nrow=len(rows)+1
        if not cols:raise ValueError('table_chart requires columns')
        table=slide.shapes.add_table(nrow,ncol,I(px),I(py),I(pw),I(ph)).table
        table.columns[0].width=I(pw*.22)
        for j,c in enumerate(cols):table.columns[j+1].width=I(pw*.78/max(1,len(cols)))
        headers=['']+[c.get('label',c.get('id','')) for c in cols]
        for j,v in enumerate(headers):
            cell=table.cell(0,j);cell.text=str(v);cell.fill.solid();cell.fill.fore_color.rgb=rgb('#FBECEF')
            for p in cell.text_frame.paragraphs:
                for r in p.runs:set_font(r,15,'#861A32',True)
        for i,row in enumerate(rows,1):
            vals=[row.get('name','')]
            for c in cols:
                v=row.get('values',{}).get(c.get('id'));vals.append('—' if v is None else (' / '.join('—' if z is None else str(z) for z in v) if isinstance(v,list) else str(v)))
            for j,v in enumerate(vals):
                cell=table.cell(i,j);cell.text=str(v);cell.fill.solid();cell.fill.fore_color.rgb=rgb('#FFFFFF' if i%2 else '#F7F7F7')
                for p in cell.text_frame.paragraphs:
                    for r in p.runs:set_font(r,14,'#292929',j==0)
        table.name=comp['id'];return table
    if kind not in ('line','bar','column','pie','doughnut','area','scatter'):
        raise ValueError(f'Unsupported native chart kind: {kind}')
    selected_labels=spec.get('data_label_points')
    if 'data_label_points' in spec:
        if kind=='scatter':raise ValueError('data_label_points requires category data')
        names=[s.get('name','Series') for s in series]
        if not isinstance(selected_labels,dict):raise ValueError('data_label_points must map series names to category lists')
        if len(set(names))!=len(names) or len(set(cats))!=len(cats):raise ValueError('data_label_points requires unique series and categories')
        if spec.get('data_labels') is False:raise ValueError('data_label_points conflicts with data_labels=False')
        for name,points in selected_labels.items():
            if name not in names or not isinstance(points,list):raise ValueError('Unknown series or invalid category list in data_label_points')
            values=series[names.index(name)].get('values',[])
            for point in points:
                if point not in cats:raise ValueError('Unknown category in data_label_points')
                idx=cats.index(point)
                if idx>=len(values) or values[idx] is None:raise ValueError('Cannot label a missing value')
    _chart_options(spec)
    if kind not in ('bar','column') and any(k in spec for k in ('gap_width','overlap')):raise ValueError('gap_width and overlap require a bar or column chart')
    if "category_order" in spec and (kind != "bar" or spec["category_order"] != "top_down"):
        raise ValueError("category_order is only supported as top_down for horizontal bars")
    if kind in ('pie','doughnut') and any(k in spec for k in ('value_min','value_max','value_major_unit','number_format')):raise ValueError('Value-axis options require a chart with axes')
    if kind not in ('line','scatter','area') and any(k in spec for k in ('line_width','marker_size')):raise ValueError('line_width and marker_size require line, scatter or area')
    gridlines=spec.get('gridlines','none')
    if gridlines not in ('none','subtle','major'):
        raise ValueError("gridlines must be one of: none, subtle, major")
    if kind=='scatter':
        _, _, groups = scatter_domain(spec)
        xy=XyChartData()
        for s, pairs in zip(series, groups, strict=True):
            sr=xy.add_series(s['name'])
            for x,y in pairs:
                sr.add_data_point(float(x),float(y))
        markers_only = spec.get("scatter_mode") == "markers"
        chart_type = XL_CHART_TYPE.XY_SCATTER if markers_only else XL_CHART_TYPE.XY_SCATTER_LINES_NO_MARKERS
        chart_shape=slide.shapes.add_chart(chart_type,I(px),I(py),I(pw),I(ph),xy);chart_shape.name=comp['id'];chart=chart_shape.chart
        if markers_only:
            chart.plots[0]._element.find(qn("c:scatterStyle")).set("val", "marker")
    else:
        cd=CategoryChartData();cd.categories=cats
        for s in series:cd.add_series(s.get('name','Series'),tuple(s.get('values',[])))
        chart_type={'line':XL_CHART_TYPE.LINE_MARKERS,'bar':XL_CHART_TYPE.BAR_CLUSTERED,'column':XL_CHART_TYPE.COLUMN_CLUSTERED,'pie':XL_CHART_TYPE.PIE,'doughnut':XL_CHART_TYPE.DOUGHNUT,'area':XL_CHART_TYPE.AREA}[kind]
        if waterfall is not None:chart_type=XL_CHART_TYPE.COLUMN_STACKED
        if percent_stack:chart_type=XL_CHART_TYPE.BAR_STACKED_100
        chart_shape=slide.shapes.add_chart(chart_type,I(px),I(py),I(pw),I(ph),cd);chart_shape.name=comp['id'];chart=chart_shape.chart
    chart.has_title=bool(spec.get('title')); 
    if 'hole_size' in spec:
        percent = doughnut_hole_size(spec)
        container = chart.plots[0]._element
        hole = container.find(qn('c:holeSize'))
        if hole is None:
            hole = OxmlElement('c:holeSize')
            extension = container.find(qn('c:extLst'))
            if extension is None:
                container.append(hole)
            else:
                container.insert(container.index(extension), hole)
        hole.set('val', str(percent))
    if chart.has_title:
        chart.chart_title.text_frame.text=spec['title']
        for para in chart.chart_title.text_frame.paragraphs:
            for run in para.runs:set_font(run,spec.get('title_size',18),spec.get('title_color','#292929'),True,spec.get('font',FONT))
    chart.has_legend=spec.get('legend',not percent_stack and (len(series)>1 or kind in ('pie','doughnut')))
    if chart.has_legend:chart.legend.position=XL_LEGEND_POSITION.BOTTOM;chart.legend.include_in_layout=False
    if kind not in ('pie','doughnut'):
        # Editorial default: no gridlines. Only add restrained guides when the chart brief explicitly asks for them.
        chart.value_axis.has_major_gridlines=gridlines in ('subtle','major')
        if gridlines=='subtle':
            chart.value_axis.major_gridlines.format.line.color.rgb=rgb('#ECEDEF')
            chart.value_axis.major_gridlines.format.line.width=Pt(0.5)
        elif gridlines=='major':
            chart.value_axis.major_gridlines.format.line.color.rgb=rgb('#D9DADD')
            chart.value_axis.major_gridlines.format.line.width=Pt(0.75)
        chart.value_axis.tick_labels.font.name=spec.get('font',FONT);chart.value_axis.tick_labels.font.size=Pt(spec.get('axis_font_size',9));chart.value_axis.tick_labels.font.color.rgb=rgb(spec.get('label_color','#444444'));chart.value_axis.tick_labels.number_format=spec.get('number_format','#,##0')
        chart.category_axis.tick_labels.font.name=spec.get('font',FONT);chart.category_axis.tick_labels.font.size=Pt(spec.get('axis_font_size',9));chart.category_axis.tick_labels.font.color.rgb=rgb(spec.get('label_color','#444444'))
        if 'category_label_position' in spec:chart.category_axis.tick_label_position=getattr(XL_TICK_LABEL_POSITION,spec['category_label_position'].upper())
        if label_interval>1:
            skip=OxmlElement('c:tickLblSkip')
            skip.set('val',str(label_interval))
            chart.category_axis._element.insert_element_before(skip,'c:tickMarkSkip','c:noMultiLvlLbl','c:extLst')
        if kind=='bar' and spec.get("category_order") == "top_down":
            scaling=chart.category_axis._element.find(qn("c:scaling"))
            orientation=scaling.find(qn("c:orientation"))
            if orientation is None:
                orientation=OxmlElement("c:orientation")
                scaling.insert_element_before(orientation,"c:max","c:min","c:extLst")
            orientation.set("val","maxMin")
            # c:catAx crosses controls the bar baseline on the value axis.
            # Move the value-axis line to the last category without moving zero.
            crossings=chart.value_axis._element.find(qn("c:crosses"))
            if crossings is not None:
                crossings.set("val","max")
        if kind=='bar':
            chart.value_axis.minimum_scale=min(0,min((v for s in series for v in s.get('values',[]) if v is not None),default=0))
        elif kind=='column':
            chart.value_axis.minimum_scale=0
        for key,attr in [('value_min','minimum_scale'),('value_max','maximum_scale'),('value_major_unit','major_unit')]:
            if key in spec:setattr(chart.value_axis,attr,spec[key])
        if kind == "scatter":
            for key, attr in (("x_min", "minimum_scale"), ("x_max", "maximum_scale"), ("x_major_unit", "major_unit")):
                if key in spec:
                    setattr(chart.category_axis, attr, spec[key])
        chart.value_axis.has_minor_gridlines=False
        chart.category_axis.has_major_gridlines=False
        chart.category_axis.has_minor_gridlines=False
        # Keep axis labels, remove decorative tick marks by default.
        chart.value_axis.major_tick_mark=XL_TICK_MARK.NONE
        chart.value_axis.minor_tick_mark=XL_TICK_MARK.NONE
        chart.category_axis.major_tick_mark=XL_TICK_MARK.NONE
        chart.category_axis.minor_tick_mark=XL_TICK_MARK.NONE
        if 'axis_line_color' in spec:
            for axis in (chart.value_axis, chart.category_axis):
                axis.format.line.color.rgb = rgb(spec['axis_line_color'])
    if chart.has_legend:
        chart.legend.font.name=spec.get('font',FONT);chart.legend.font.size=Pt(spec.get('legend_font_size',8));chart.legend.font.color.rgb=rgb(spec.get('legend_color',spec.get('label_color','#444444')))
    if spec.get('data_labels',False) or selected_labels is not None:
        chart.plots[0].has_data_labels=True
        labels=chart.plots[0].data_labels
        labels.show_value=True
        labels.font.name=spec.get('font',FONT);labels.font.size=Pt(spec.get('data_label_size',9));labels.font.color.rgb=rgb(spec.get('data_label_color',spec.get('label_color','#444444')))
        if 'data_label_number_format' in spec:labels.number_format=spec['data_label_number_format'];labels.number_format_is_linked=False
        if 'data_label_position' in spec:labels.position=getattr(XL_LABEL_POSITION,spec['data_label_position'].upper())
    if selected_labels is not None:
        # Native labels inherit plot typography; hide unselected points per series.
        for i,ser in enumerate(chart.series):
            labels=OxmlElement('c:dLbls')
            chosen=selected_labels.get(series[i].get('name','Series'),[])
            for j,category in enumerate(cats):
                label=OxmlElement('c:dLbl')
                idx=OxmlElement('c:idx');idx.set('val',str(j));label.append(idx)
                if category not in chosen:
                    delete=OxmlElement('c:delete');delete.set('val','1');label.append(delete)
                if category in chosen:
                    for tag,value in [('showLegendKey','0'),('showVal','1'),('showCatName','0'),('showSerName','0'),('showPercent','0'),('showBubbleSize','0')]:
                        show=OxmlElement('c:'+tag);show.set('val',value);label.append(show)
                labels.append(label)
            # Office does not inherit showVal/formatting from plot dLbls once a
            # series dLbls exists. Copy its explicit defaults after point overrides.
            defaults=chart.plots[0]._element.find(qn('c:dLbls'))
            for child in defaults:
                if child.tag!=qn('c:dLbl'):labels.append(deepcopy(child))
            # CT_*Ser places dLbls before trendline, error bars, and data references.
            successors=('trendline','errBars','cat','val','xVal','yVal','smooth','shape','extLst')
            following=next((e for e in ser._element if e.tag in tuple(qn('c:'+t) for t in successors)),None)
            if following is None:ser._element.append(labels)
            else:ser._element.insert(ser._element.index(following),labels)
    for i,s in enumerate(chart.series):
        colors=spec.get('colors',['#861A32','#C8102E','#F2A9B7','#6F7075'])
        color=colors[i%len(colors)]
        if kind in ('line','scatter','area'):
            if kind == "scatter" and markers_only:
                s.format.line.fill.background()
            else:
                s.format.line.color.rgb=rgb(color)
            if kind in ('line','scatter'):
                if spec.get('marker_size',6)==0:s.marker.style=XL_MARKER_STYLE.NONE
                else:
                    s.marker.style=2;s.marker.size=spec.get('marker_size',6);s.marker.format.fill.solid();s.marker.format.fill.fore_color.rgb=rgb(color);s.marker.format.line.color.rgb=rgb(color)
            if 'line_width' in spec:s.format.line.width=Pt(spec['line_width'])
        elif kind in ('bar','column'):
            s.format.fill.solid();s.format.fill.fore_color.rgb=rgb(color)
            s.invert_if_negative=False
            for j,category in enumerate(cats):
                highlight=highlights.get(series[i].get('name','Series'),{}).get(str(category))
                if highlight:
                    point = s.points[j]
                    point.format.fill.solid();point.format.fill.fore_color.rgb=rgb(highlight);point.format.line.fill.background()
                    # PowerPoint otherwise enables inversion on explicitly styled points.
                    invert = OxmlElement('c:invertIfNegative')
                    invert.set('val', '0')
                    s._element.get_or_add_dPt_for_point(j).insert(1, invert)
        elif kind in ('pie','doughnut'):
            for j,point in enumerate(s.points):
                point.format.fill.solid();point.format.fill.fore_color.rgb=rgb(colors[j%len(colors)])
    if kind in ('bar','column'):
        if 'gap_width' in spec:chart.plots[0].gap_width=spec['gap_width']
        if 'overlap' in spec:chart.plots[0].overlap=spec['overlap']
        if percent_stack:
            chart.plots[0].overlap=100
            chart.category_axis.visible=False
            chart.value_axis.visible=False
    _chart_layout_and_background(chart,spec)
    if nested_gaps:
        _nest_column_plots(chart, nested_gaps)
    # python-pptx's font.name sets Latin only; prevent theme CJK substitutions
    # in axes, legends and native data labels while preserving explicit runs.
    for pr in chart._chartSpace.iter(qn('a:defRPr')):
        ea=pr.find(qn('a:ea'))
        if ea is None:ea=OxmlElement('a:ea');pr.append(ea)
        ea.set('typeface',spec.get('font',FONT))
    if waterfall is not None:_finish_waterfall(chart,waterfall,original)
    return chart

def build(deck,output):
    from design_composition import expand_design
    deck=expand_design(deck)
    prs=Presentation();w,h=deck['size'];prs.slide_width=I(w);prs.slide_height=I(h)
    if deck.get("reconstruction_lock_sha256"):
        prs.core_properties.identifier = deck["reconstruction_lock_sha256"]
    if 'office_theme' in deck:
        from office_theme import apply_office_theme
        apply_office_theme(prs, deck['office_theme'])
    fragment_receipts=[];fragment_styles=[];native_waterfalls=[]
    for page_index,page in enumerate(deck['pages'],1):
        sl=prs.slides.add_slide(prs.slide_layouts[6]);sl.background.fill.solid();sl.background.fill.fore_color.rgb=rgb(page.get('background','#FFFFFF'))
        sl._element.find(qn('p:cSld')).set('name',page.get('id',f'page-{page_index:02}'))
        for comp in page['components']:
            typ=comp['type']
            if typ=='primitives':
                for op in comp['ops']:add_primitive(sl,op)
            elif typ=='kpi':
                # KPI primitives are compiled by Slide Master's own engine.
                from engine import component
                ops,_=component(comp)
                for op in ops:add_primitive(sl,op)
            elif typ=='chart':
                x,y=comp.get('at',[0,0]); kind=comp.get('spec',{}).get('kind')
                if 'native_waterfall' in comp.get('spec',{}) and type(comp['spec']['native_waterfall']) is not bool:raise ValueError('native_waterfall must be boolean')
                if comp.get('spec',{}).get('native_waterfall') and kind!='waterfall':raise ValueError('native_waterfall requires waterfall kind')
                if vector_chart_output(comp['spec']):
                    from engine import component
                    ops,_=component(comp)
                    for op in ops:add_primitive(sl,op)
                else:
                    size=comp.get('spec',{}).get('size',[w*.82,h*.72]) if kind=='waterfall' else [w*.82,h*.72]
                    add_chart(sl,comp,x,y,comp.get('spec',{}).get('width',size[0]),comp.get('spec',{}).get('height',size[1]))
                    if kind=='waterfall':native_waterfalls.append({'page_id':page.get('id',f'page-{page_index:02}'),'component_id':comp['id'],'route':'native-stacked-column','office_waterfall_type':False,'input_range':f'Sheet1!F2:F{len(comp["spec"]["data"]["changes"])+2}','text_refresh':'chart_bindings.py','office_edit_verification':'not_run'})
            elif typ=='image':
                im=image_op(comp)  # Shared geometry and crop with SVG output.
                if comp.get('native_fragment'):
                    from native_fragment import import_fragment
                    spec={**comp['native_fragment'],'box':[comp['x'],comp['y'],comp['w'],comp['h']],'name_prefix':comp['id']+'--'}
                    fragment_receipts.append({'page_id':page['id'],'component_id':comp['id'],**import_fragment(sl,spec)})
                    if comp['native_fragment'].get('chart_style'):fragment_styles.append({'page_id':page['id'],'component_id':comp['id'],'style':comp['native_fragment']['chart_style']})
                else:
                    sh=sl.shapes.add_picture(comp['path'],I(im['x']),I(im['y']),I(im['w']),I(im['h']));sh.name=comp['id']
                    sh.crop_left,sh.crop_top,sh.crop_right,sh.crop_bottom=im['crop']
                    if im['frame_shape']=='ellipse':
                        sh._pic.spPr.prstGeom.set('prst','ellipse')
                    border=im['frame_border']
                    if border:
                        sh.line.color.rgb=rgb(border['color'])
                        sh.line.width=I(border['width'])
            else:raise ValueError('Unsupported component type: '+str(typ))
        if page.get('notes'):
            sl.notes_slide.notes_text_frame.text=str(page['notes'])
    output=Path(output);output.parent.mkdir(parents=True,exist_ok=True);prs.save(output)
    if fragment_styles:
        from fragment_chart_style import restyle_imported_charts
        (output.parent/'imported-chart-style.json').write_text(json.dumps(restyle_imported_charts(output,fragment_styles),ensure_ascii=False,indent=2),encoding='utf-8')
    if fragment_receipts:(output.parent/'native-fragments.json').write_text(json.dumps(fragment_receipts,ensure_ascii=False,indent=2),encoding='utf-8')
    return {'pptx':str(output),'slides':len(prs.slides),'route':'slide-master-internal-python-pptx','editable':'native text/shapes/tables/charts where component kind supports them; object-specific limits remain declared',**({'native_waterfalls':native_waterfalls} if native_waterfalls else {})}

def main():
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('input');ap.add_argument('--out',required=True);a=ap.parse_args()
    from design_composition import expand_design
    from content_review import audit_copy
    from layer_contract import audit_layers
    deck=expand_design(resolve_image_paths(json.loads(Path(a.input).read_text(encoding='utf-8-sig')),Path(a.input).resolve().parent))
    if deck.get('bindings') or deck.get('chart_bindings'):
        from chart_bindings import apply_initial_bindings
        deck=apply_initial_bindings(deck)
    report=audit_copy(deck)
    if report['status']=='fail':raise ValueError('Content contract failed: '+json.dumps(report['findings'],ensure_ascii=False))
    result=build(deck,a.out)
    if deck.get('bindings') or deck.get('chart_bindings'):
        from chart_bindings import attach_bindings
        attach_bindings(a.out,deck=deck)
    layers=audit_layers(deck,a.out)
    if layers['status']=='fail':raise ValueError('Saved layer contract failed: '+json.dumps(layers['findings'],ensure_ascii=False))
    print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':main()
