"""Compile signed changes to existing slide-master primitives; no causal claims.

The returned component can be inserted into page.components then built normally.
Values must share a unit/period/denominator; caller owns that semantic check.
"""
import math
from text_layout import measure


def contribution_component(rows, *, component_id='contribution', at=(0, 0),
                           size=(900, 400), unit='', font_size=22,
                           positive='#B52E36', negative='#69737D'):
    if not rows or len(rows) > 12:
        raise ValueError('Provide 1..12 rows; split larger comparisons.')
    x, y = map(float, at)
    w, h = map(float, size)
    if not all(math.isfinite(n) for n in (x,y,w,h,font_size)) or font_size < 12:
        raise ValueError('Finite geometry and font_size >= 12 required.')
    if x < 0 or y < 0 or w < 500 or h < len(rows)*font_size*2.7:
        raise ValueError('Insufficient chart space; do not silently shrink text.')
    labels=[]; values=[]
    def text_width(s):
        return measure(s,font_size,'Microsoft YaHei',True)
    for row in rows:
        label=row['label']; value=row['value']
        if not isinstance(label,str) or not label.strip() or '\n' in label:
            raise ValueError('Nonempty single-line labels required.')
        if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value):
            raise ValueError('Changes must be finite numbers, not strings/bools.')
        labels.append(label);values.append(float(value))
    if len(set(labels)) != len(labels):
        raise ValueError('Duplicate labels are ambiguous.')
    formatted=[('+' if v>0 else '')+format(v,'.6g')+((' '+unit) if unit else '') for v in values]
    label_w=max(text_width(t) for t in labels)+18
    number_w=max(text_width(t) for t in formatted)+12
    plot_left=x+label_w+number_w+12
    plot_right=x+w-number_w-12
    if plot_right-plot_left < 160:
        raise ValueError('Labels consume plot space; enlarge chart or shorten labels explicitly.')
    low=min(0,min(values));high=max(0,max(values)); span=high-low
    if not math.isfinite(span):
        raise ValueError('Numeric range overflows; rescale input units explicitly.')
    scale=(plot_right-plot_left)/span if span else 0
    if not math.isfinite(scale):
        raise ValueError('Numeric scale overflows; rescale input units explicitly.')
    zero=plot_left-low*scale if span else (plot_left+plot_right)/2
    step=h/len(rows);ops=[]
    def text(i,t,xx,yy,ww,align='left',color='#24272D',bold=False):
        ops.append(dict(id=i,kind='text',text=t,x=xx,y=yy,w=ww,h=font_size*1.6,
                        size=font_size,color=color,bold=bold,align=align))
    ops.append(dict(id='zero',kind='rect',x=zero,y=y,w=1,h=h,color='#8F989F'))
    for i,(label,v,num) in enumerate(zip(labels,values,formatted)):
        cy=y+(i+.5)*step
        text(f'label-{i}',label,x,cy-font_size*.8,label_w-12)
        end=zero+v*scale
        if v:
            ops.append(dict(id=f'bar-{i}',kind='rect',x=min(zero,end),y=cy-font_size*.45,
                            w=abs(v)*scale,h=font_size*.9,color=positive if v>0 else negative))
        # Negative numbers sit beyond the negative endpoint, never across zero.
        text(f'value-{i}',num,end-number_w-10 if v<0 else end+10,
             cy-font_size*.8,number_w,'right' if v<0 else 'left',positive if v>0 else negative,True)
    return {'id':component_id,'type':'primitives','ops':ops,
            'contribution_metadata':{'values':values,'net_change':math.fsum(values),
            'unit':unit,'domain':[low,high],'zero_x':zero,'scale':scale,
            'all_zero':span==0,'data_editable':False,'source_regenerable':True}}


