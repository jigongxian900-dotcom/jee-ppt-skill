"""Opt-in native KPI cards. Explicit facts only; no inferred time series."""
import math,re
DEFAULT_THEME=dict(font='Microsoft YaHei',number_font='Georgia',ink='#4D1831',accent='#B52050',surface='#FAF7F0',muted='#776973',warning='#B52050',line='#DCCBD3')
ICONS=('wallet','receipt','users','target','bag','return','calendar','document','trend')
def finite(v):return isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v)
def theme_values(theme=None,palette=None):
 t=dict(DEFAULT_THEME)
 if isinstance(palette,str):t['accent']=palette
 elif isinstance(palette,dict):t.update({k:v for k,v in palette.items() if k in t})
 if theme is not None:
  if not isinstance(theme,dict) or set(theme)-set(t):raise ValueError('Unknown theme fields')
  t.update(theme)
 for k,v in t.items():
  if not isinstance(v,str) or not v.strip():raise ValueError('Theme fields must be nonempty strings')
  if k not in ('font','number_font') and not re.fullmatch(r'#[0-9a-fA-F]{6}',v):raise ValueError('Theme colors require #RRGGBB')
 return t
def text(i,s,x,y,w,h,size,color,font,bold=False):
 return dict(id=i,kind='text',text=str(s),x=x,y=y,w=w,h=h,size=size,color=color,font=font,bold=bold,line_height=1.12)
def rect(i,x,y,w,h,c):return dict(id=i,kind='rect',x=x,y=y,w=w,h=h,color=c)
def path(i,commands,c,width):return dict(id=i,kind='path',commands=commands,color=c,width=width,fill=None)
def rounded(i,x,y,w,h,r,fill,line=None,stroke=1):
 r=min(r,w/2,h/2);k=r*.55228475
 c=[['M',x+r,y],['L',x+w-r,y],['C',x+w-r+k,y,x+w,y+r-k,x+w,y+r],['L',x+w,y+h-r],['C',x+w,y+h-r+k,x+w-r+k,y+h,x+w-r,y+h],['L',x+r,y+h],['C',x+r-k,y+h,x,y+h-r+k,x,y+h-r],['L',x,y+r],['C',x,y+r-k,x+r-k,y,x+r,y],['Z']]
 o=path(i,c,line or fill,stroke if line else 0);o['fill']=fill
 return o
def label_ops(label,at,width=160,theme=None,tone='muted',id='label',style='plain',padding=8):
 t=theme_values(theme)
 if tone not in ('muted','accent','warning','ink') or style not in ('plain','filled','outline'):raise ValueError('Unsupported label tone/style')
 if not finite(width) or width<=0 or not finite(padding) or padding<0:raise ValueError('Positive label width and nonnegative padding required')
 if style=='plain':return [text(id,label,*at,width,25,16,t[tone],t['font'],tone!='muted')]
 if width<=padding*2:raise ValueError('Pill needs positive inner width')
 x,y=at
 return [rounded(id+'-pill',x,y,width,28,14,t[tone] if style=='filled' else t['surface'],None if style=='filled' else t[tone]),
         text(id,label,x+padding,y+3,width-padding*2,23,15,t['surface'] if style=='filled' else t[tone],t['font'],True)]
def semantic_icon_ops(name,at,size=24,color='#4D1831',stroke=1.6):
 if name not in ICONS:raise ValueError('Unknown semantic icon: '+str(name))
 if not finite(size) or size<=0 or not finite(stroke) or stroke<=0:raise ValueError('Positive icon size/stroke required')
 if len(at)!=2 or any(not finite(v) for v in at):raise ValueError('Finite icon position required')
 if not re.fullmatch(r'#[0-9a-fA-F]{6}',color):raise ValueError('Icon color requires #RRGGBB')
 # All geometry authored on one 24-unit grid, no glyph/image fallback.
 shapes={
 'calendar':[[['M',3,5],['L',21,5],['L',21,21],['L',3,21],['Z']],[['M',3,10],['L',21,10]],[['M',7,2],['L',7,7]],[['M',17,2],['L',17,7]],[['M',7,14],['L',10,14]],[['M',14,14],['L',17,14]],[['M',7,18],['L',10,18]]],
 'document':[[['M',5,2],['L',15,2],['L',20,7],['L',20,22],['L',5,22],['Z']],[['M',15,2],['L',15,7],['L',20,7]],[['M',8,11],['L',16,11]],[['M',8,15],['L',16,15]],[['M',8,19],['L',13,19]]],
 'trend':[[['M',3,3],['L',3,21],['L',22,21]],[['M',6,16],['L',11,11],['L',15,14],['L',21,6]],[['M',16,6],['L',21,6],['L',21,11]]],
 'wallet':[[['M',3,6],['L',20,6],['L',20,20],['L',3,20],['Z']],[['M',3,6],['L',17,3],['L',17,6]],[['M',20,11],['L',14,11],['L',14,16],['L',20,16]]],
 'receipt':[[['M',5,3],['L',8,5],['L',11,3],['L',14,5],['L',17,3],['L',19,5],['L',19,21],['L',16,19],['L',13,21],['L',10,19],['L',7,21],['L',5,19],['Z']],[['M',8,9],['L',16,9]],[['M',8,13],['L',16,13]]],
 'users':[[['M',3,21],['L',3,18],['C',3,13,15,13,15,18],['L',15,21]],[['M',16,14],['C',21,14,22,16,22,20]],[['M',16,5],['C',21,5,21,11,16,11]]],
 'target':[[['M',12,12],['L',21,3]],[['M',16,3],['L',21,3],['L',21,8]]],
 'bag':[[['M',4,8],['L',20,8],['L',21,21],['L',3,21],['Z']],[['M',8,8],['L',8,6],['C',8,1,16,1,16,6],['L',16,8]]],
 'return':[[['M',3,7],['L',14,7],['C',23,7,23,19,14,19],['L',7,19]],[['M',8,2],['L',3,7],['L',8,12]]]}
 if name=='users':shapes[name]=shapes[name]+[[['M',13,7],['C',13,12.3,5,12.3,5,7],['C',5,1.7,13,1.7,13,7],['Z']]]
 if name=='target':
  for r in (9,5):
   k=r*.55228475;cx=cy=12
   shapes[name]=shapes[name]+[[['M',cx+r,cy],['C',cx+r,cy+k,cx+k,cy+r,cx,cy+r],['C',cx-k,cy+r,cx-r,cy+k,cx-r,cy],['C',cx-r,cy-k,cx-k,cy-r,cx,cy-r],['C',cx+k,cy-r,cx+r,cy-k,cx+r,cy],['Z']]]
 out=[];s=size/24
 for n,commands in enumerate(shapes[name]):
  scaled=[]
  for cmd in commands:
   scaled.append([cmd[0]]+[at[j%2]+v*s for j,v in enumerate(cmd[1:])])
  out.append(path('icon-'+name+'-'+str(n),scaled,color,stroke*s))
 return out
def microchart_kind(spec):
 """Select only evidence-backed geometry. Explicit incompatible requests fail."""
 choice=spec.get('microchart','auto')
 if choice not in ('auto','bullet','paired','sparkline','donut','none'):raise ValueError('Unknown microchart')
 if choice=='none':return 'none'
 comparison=spec.get('comparison','none');v=spec.get('value')
 seq=spec.get('sequence')
 if seq is not None:
  if not isinstance(seq,dict) or seq.get('ordered') is not True:raise ValueError('sequence requires ordered=true')
  labels=seq.get('labels');values=seq.get('values')
  if not isinstance(labels,list) or not isinstance(values,list) or len(values)<2 or len(labels)!=len(values):raise ValueError('sequence needs equal labels/values and at least two observations')
  if any(not isinstance(z,str) or not z.strip() for z in labels) or len(set(labels))!=len(labels):raise ValueError('sequence labels must be unique nonempty strings')
  if any(not finite(z) for z in values):raise ValueError('sequence values must be finite; missing points cannot be interpolated')
 if 'total' in spec and (not finite(spec['total']) or spec['total']<=0):raise ValueError('total must be positive finite')
 target=spec.get('target');baseline=spec.get('baseline')
 bullet=comparison=='target' and finite(v) and finite(target) and v>=0 and target>=0 and max(v,target)>0
 paired=comparison=='baseline' and finite(v) and finite(baseline) and v>=0 and baseline>=0 and max(v,baseline)>0
 total=spec.get('total')
 if total is None and comparison=='target' and spec.get('direction','higher')=='higher':total=target
 donut=finite(v) and finite(total) and total>0 and 0<=v<=total
 if choice=='auto':
  if comparison=='target':return 'bullet' if bullet else 'none'
  if comparison=='baseline':return 'paired' if paired else 'none'
  if seq is not None:return 'sparkline'
  return 'donut' if donut else 'none'
 valid={'bullet':bullet,'paired':paired,'sparkline':seq is not None,'donut':donut}
 if not valid[choice]:raise ValueError('Insufficient or incompatible data for '+choice)
 return choice

def small_visual_ops(spec,kind,box,t):
 """Native paths/text only. Sequence order is caller-declared, not inferred."""
 x,y,w,h=box;ops=[]
 if kind=='sparkline':
  seq=spec['sequence'];vals=seq['values'];labels=seq['labels']
  lo=min(0,min(vals));hi=max(0,max(vals))
  if hi==lo:hi=lo+1
  pts=[[x+i*w/(len(vals)-1),y+h-(v-lo)/(hi-lo)*h] for i,v in enumerate(vals)]
  zero=y+h-(0-lo)/(hi-lo)*h
  ops.append(path('sequence-zero',[['M',x,zero],['L',x+w,zero]],t['line'],1))
  ops.append(path('sequence-line',[['M',*pts[0]]]+[['L',*p] for p in pts[1:]],t['accent'],2))
  for i,(xx,yy) in enumerate(pts):ops.append(dict(id='sequence-point-'+str(i),kind='dot',x=xx-2,y=yy-2,w=4,h=4,color=t['accent']))
 elif kind=='donut':
  v=spec['value'];total=spec.get('total',spec.get('target'));ratio=v/total
  r=h/2;inner=r*.6;cx=x+r;cy=y+r
  def pt(rad,a):return [cx+rad*math.cos(a),cy+rad*math.sin(a)]
  def arc(rad,a,b):
   count=max(1,math.ceil(abs(b-a)/(math.pi/4)));c=[]
   for j in range(count):
    u=a+(b-a)*j/count;z=a+(b-a)*(j+1)/count;k=4/3*math.tan((z-u)/4)
    p=pt(rad,u);q=pt(rad,z)
    c.append(['C',p[0]-k*rad*math.sin(u),p[1]+k*rad*math.cos(u),q[0]+k*rad*math.sin(z),q[1]-k*rad*math.cos(z),*q])
   return c
  a=-math.pi/2
  for i,(fraction,col) in enumerate(((ratio,t['accent']),(1-ratio,t['line']))):
   b=a+fraction*math.tau
   if fraction>0:
    commands=[['M',*pt(r,a)]]+arc(r,a,b)+[['L',*pt(inner,b)]]+arc(inner,b,a)+[['Z']]
    op=path('donut-sector-'+str(i),commands,col,0);op['fill']=col;ops.append(op)
   a=b
  if not (spec.get('unit')=='%' and total==100):ops.append(text('part-total',f'{v:g} / {total:g}',x+h+14,y+2,w-h-14,25,18,t['ink'],t['number_font']))
  ops.append(text('part-percent',f'{ratio*100:.1f}%',x+h+14,y+25,w-h-14,24,15,t['muted'],t['number_font']))
 return ops

def render_card(spec,at,palette=None):
 if len(at)!=2 or any(not finite(v) for v in at):raise ValueError('Finite card position required')
 period=spec.get('target_period','closed')
 if period not in ('open','closed'):raise ValueError('target_period must be open or closed')
 micro=microchart_kind(spec)
 w=spec.get('width',480);h=spec.get('height',320)
 if not finite(w) or not finite(h) or w<360 or h<300:raise ValueError('Card requires width>=360 height>=300')
 variant=spec.get('variant','standard');direction=spec.get('direction','higher');comparison=spec.get('comparison','none')
 if variant not in ('standard','hero') or direction not in ('higher','lower') or comparison not in ('none','target','baseline'):raise ValueError('Invalid KPI variant/direction/comparison')
 for key in ('value','target','baseline'):
  if spec.get(key) is not None and not finite(spec[key]):raise ValueError(key+' must be finite or missing')
 for key in ('title','display_value','unit','note','delta_label','reference_label'):
  if key in spec and not isinstance(spec[key],str):raise ValueError(key+' must be text')
 t=theme_values(spec.get('theme'),palette);x,y=at;value=spec.get('value');ref=spec.get(comparison) if comparison!='none' else None
 icon=spec.get('icon')
 ops=[rounded('surface',x,y,w,h,14,t['surface'],t['line'])]
 if icon is not None:
  ops.append(rounded('icon-badge',x+24,y+19,48,48,12,t['surface'],t['line']))
  ops+=semantic_icon_ops(icon,(x+32,y+27),32,t['accent'])
 title_x=x+88 if icon is not None else x+26
 ops.append(text('title',spec.get('title','指标'),title_x,y+27,w-(title_x-x)-((140 if period=='open' else 110) if comparison=='target' and value is not None and ref is not None else 24),40,26 if variant=='hero' and w>=700 else 22,t['ink'],t['font'],True))
 if value is not None and 'display_value' in spec:
  from decimal import Decimal
  shown=spec['display_value'].strip()
  if not re.fullmatch(r'[+-]?(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)(?:\.[0-9]+)?',shown):
   raise ValueError('display_value requires a plain numeric value with optional thousands commas')
  clean=shown.replace(',','');places=len(clean.split('.')[1]) if '.' in clean else 0
  tolerance=Decimal(1).scaleb(-places)/2
  if abs(Decimal(clean)-Decimal(str(value)))>tolerance:
   raise ValueError('display_value disagrees with value at its displayed precision')
 display='—' if value is None else spec.get('display_value',f'{value:g}')
 unit=spec.get('unit','') if value is not None else ''
 value_size=90 if variant=='hero' and w>=700 else 60 if variant=='hero' else 50
 value_zone=w*.53-40 if variant=='hero' and w>=700 else w-52
 unit_width=max(40,len(unit)*20+8) if unit else 0
 from text_layout import measure
 measured=measure(display,value_size,t['number_font'],True)
 # Office TextRange bounds exceed Pillow advance for Georgia; reserve 8% plus 12px.
 value_width=measured*1.08+12
 if value_width+unit_width+5>value_zone:
  raise ValueError('KPI value and unit require a wider card or shorter explicit display_value')
 ops.append(text('value',display,x+26,y+75,value_width,118 if variant=='hero' and w>=700 else 96,value_size,t['ink'],t['number_font'],True))
 if unit:ops.append(text('unit',unit,x+26+value_width+5,y+75+value_size*.55,unit_width,35,20,t['ink'],t['font']))
 if spec.get('delta_label'):ops+=label_ops(spec['delta_label'],(x+26,y+196 if variant=='hero' and w>=700 else y+151),w-52,t,'muted','delta')
 if comparison=='none':status='未提供比较基准'
 elif value is None:status='数据缺失，暂不判断'
 elif ref is None:status='未提供'+('目标' if comparison=='target' else '基准')
 elif comparison=='target':
  met=value>=ref if direction=='higher' else value<=ref
  status=spec.get('reference_label','目标')+(' ≥ ' if direction=='higher' else ' ≤ ')+f'{ref:g}'+spec.get('unit','')
 else:status=spec.get('reference_label','基准')+' '+f'{ref:g}'+spec.get('unit','')
 wide=variant=='hero' and w>=700
 compare_x=x+w*.57 if wide else x+26
 compare_w=w*.43-26 if wide else w-52
 attainment=micro in ('bullet','none') and wide and comparison=='target' and direction=='higher' and value is not None and ref is not None and ref>0 and value>=0
 compare_y=y+139 if attainment else y+90 if wide else y+h-112
 if attainment:
  ops.append(text('attainment',f'{value/ref*100:.1f}%',compare_x,y+72,compare_w,61,42,t['ink'],t['number_font'],True))
  ops.append(text('attainment-label','目标达成率',compare_x,y+119,compare_w,25,15,t['muted'],t['font']))
  difference=value-ref
  ops.append(text('target-difference',('超出目标 ' if difference>=0 else '距目标 ')+f'{abs(difference):g}'+spec.get('unit',''),compare_x,y+222,compare_w,31,18,t['muted'],t['font']))
 if micro=='sparkline':
  seq=spec['sequence']
  status=seq['labels'][0]+' → '+seq['labels'][-1]+' · '+f"{seq['values'][0]:g} → {seq['values'][-1]:g}"
 elif micro=='donut':
  status=spec.get('reference_label','部分 / 整体' if 'total' in spec else '目标达成')
 if comparison=='target' and value is not None and ref is not None:
  badge=('已完成目标' if met else '尚未完成') if period=='open' else ('达标' if met else '未达标')
  badge_width=100 if period=='open' else 70
  ops+=label_ops(badge,(x+w-24-badge_width,y+27),badge_width,t,'accent' if met else 'muted' if period=='open' else 'warning','status',style='filled')
  ops+=label_ops(status,(compare_x,compare_y),compare_w,t,'muted','comparison-label')
 else:ops+=label_ops(status,(compare_x,compare_y),compare_w,t,'muted','comparison-label')
 # Common zero; max(actual, reference) plus headroom, never cap actual to target.
 if micro in ('bullet','paired'):
  left=compare_x;top=compare_y+43;track=compare_w;scale=max(value,ref)*1.12
  if micro=='paired':
   # Two actual bars, same origin/scale; baseline is not a target marker.
   label_width=64;left+=label_width;track-=label_width
   ops.append(text('actual-key','当前',compare_x,top-5,60,22,14,t['muted'],t['font']))
   ops.append(text('baseline-key',spec.get('reference_label','基准')[:4],compare_x,top+14,60,22,14,t['muted'],t['font']))
   for key,v,yy,col in [('actual',value,top,t['accent']),('baseline',ref,top+19,t['muted'])]:
    ops.append(rect(key+'-track',left,yy,track,10,t['line']))
    if v>0:ops.append(rect(key+'-bar',left,yy,track*v/scale,10,col))
  else:
   ops.append(rect('zero-track',left,top,track,14 if wide else 10,t['line']))
   if value>0:ops.append(rect('actual-bar',left,top,track*value/scale,14 if wide else 10,t['accent']))
   xx=left+track*ref/scale
   ops.append(path('reference-mark',[['M',xx,top-5],['L',xx,top+(19 if wide else 15)]],t['ink'],1.5))
 elif micro in ('sparkline','donut'):
  micro_height=64 if micro=='donut' and not spec.get('note') else 42
  ops+=small_visual_ops(spec,micro,(compare_x,compare_y+32,compare_w,micro_height),t)
 elif comparison!='none' and value is not None and ref is not None and (value<0 or ref<0):
  ops+=label_ops('含负值：仅显示数值对照',(x+26,y+h-74),w-52,t,'muted','negative-note')
 if spec.get('note'):ops.append(text('note',spec['note'],x+26,y+h-29,w-52,23,14,t['muted'],t['font']))
 for op in ops:op['id']=str(spec.get('id','kpi'))+'--'+op['id']
 return ops
