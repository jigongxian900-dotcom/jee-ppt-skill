"""Candidate composition: positive growth, baseline plus increment, diagnostic columns.
Not a general PPT template. No negative increments, no automatic pagination.
"""
import math
from decimal import Decimal

def tick_label(index, step):
 value=Decimal(str(step))*index
 places=max(0,-Decimal(str(step)).normalize().as_tuple().exponent)
 return f'{value:,.{places}f}'

from text_layout import measure

def compose(spec):
 rows=spec['rows']; n=len(rows); font=spec.get('font','Microsoft YaHei')
 if not 2<=n<=6: raise ValueError('This composition supports 2..6 rows; split the comparison or choose a denser composition')
 names=[r['name'] for r in rows]
 if len(set(names))!=n: raise ValueError('Unique category names required')
 for r in rows:
  for k in ['previous','current','metric']:
   v=r[k]
   if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v): raise ValueError('Finite numeric '+k+' required')
  if r['previous']<=0 or r['current']<r['previous']: raise ValueError('Positive baseline and nonnegative change required; route declines elsewhere')
 rows=sorted(rows,key=lambda r:r['current']-r['previous'],reverse=True)
 emphasis=spec.get('emphasis_n',2)
 if type(emphasis)!=int or not 1<=emphasis<=n: raise ValueError('Valid emphasis_n required')
 total=sum(r['current']-r['previous'] for r in rows)
 if total<=0: raise ValueError('Positive total change required for contribution')
 top=sum(r['current']-r['previous'] for r in rows[:emphasis]);share=top/total*100
 theme=dict(accent='#CE173B',ink='#25272D',muted='#6B707A',base='#E7E9ED',secondary='#737B89',background='#FFFFFF')
 theme.update(spec.get('theme',{})); accent=theme['accent'];ink=theme['ink'];muted=theme['muted'];base=theme['base'];secondary=theme['secondary'];A=[]
 def t(i,s,x,y,w,h,z=24,c=None,bold=False,align='left'):
  if measure(str(s),z,font,bold)>w-2: raise ValueError('Text needs wider composition: '+i)
  A.append(dict(id=i,kind='text',text=str(s),x=x,y=y,w=w,h=h,size=z,color=c or ink,bold=bold,font=font,align=align,line_height=1.12))
 def rect(i,x,y,w,h,c): A.append(dict(id=i,kind='rect',x=x,y=y,w=w,h=h,color=c))
 def line(i,x,y,x2,y2): A.append(dict(id=i,kind='path',commands=[['M',x,y],['L',x2,y2]],fill=None,color=base,width=1))
 digits=spec.get('digits',2)
 if type(digits)!=int or not 0<=digits<=3: raise ValueError('digits must be 0..3')
 fmt=lambda v:f'{v:,.{digits}f}'
 t('eyebrow',spec['eyebrow'],64,40,800,36,22,accent,True)
 t('period',spec['period'],930,42,606,36,20,muted,False,'right')
 t('title',spec['title'],64,103,1110,80,46,ink,True)
 t('deck',f"前{emphasis}项贡献合计 {fmt(top)}{spec['unit']}",68,194,1060,45,27,muted)
 t('hero',f'{share:.1f}%',1190,104,346,96,66,accent,True,'right')
 t('herolab',spec['contribution_label'],1160,207,376,36,21,muted,False,'right')
 line('headerline',64,270,1536,270)
 t('charttitle',spec['chart_title'],64,302,360,44,28,ink,True)
 t('unit',spec['unit'],64,349,220,34,20,muted)
 rect('leg-base',440,315,22,16,base);t('leg-base-text',spec['baseline_label'],474,304,175,38,21,muted)
 rect('leg-change',664,315,22,16,accent);t('leg-change-text',f'增量（强调色突出前{emphasis}项）',698,304,350,38,19,muted)
 t('nowhead',spec['current_label'],990,304,190,39,23,muted,False,'right')
 t('growhead',spec['growth_label'],1220,304,150,39,23,muted,False,'right')
 t('metrichead',spec['metric_label'],1380,304,156,39,23,muted,False,'right')
 maxval=max(r['current'] for r in rows); raw=maxval/4;power=10**math.floor(math.log10(raw));step=next(s*power for s in [1,2,2.5,5,10] if s*power>=raw);limit=math.ceil(maxval/step)*step
 x0=288;plotw=672;scale=plotw/limit
 for j in range(round(limit/step)+1):
  v=j*step;t('tick'+str(j),tick_label(j,step),x0+v*scale-45,357,90,30,18,muted,False,'center')
 gap=376/max(n-1,3)
 for i,r in enumerate(rows):
  y=419+i*gap;delta=r['current']-r['previous'];col=accent if i<emphasis else secondary
  t(f'name{i}',r['name'],64,y-2,210,44,26,ink,i<emphasis)
  rect(f'previous{i}',x0,y+6,r['previous']*scale,30,base)
  if delta:rect(f'delta{i}',x0+r['previous']*scale,y+6,delta*scale,30,col)
  label='+'+fmt(delta); labelw=max(140,measure(label,21,font,True)+12);center=x0+(r['previous']+delta/2)*scale
  center=min(x0+plotw-labelw/2,max(x0+labelw/2,center))
  t(f'delta-label{i}',label,center-labelw/2,y-30,labelw,31,21,col,True,'center')
  t(f'current{i}',fmt(r['current']),984,y-1,196,44,29,ink,True,'right')
  t(f'growth{i}',f"+{delta/r['previous']*100:.1f}%",1200,y,170,44,27,col,True,'right')
  t(f'metric{i}',spec['metric_format'].format(r['metric']),1380,y,156,44,27,ink,False,'right')
  if i<n-1:line(f'rowrule{i}',64,y+min(64,gap-36),1536,y+min(64,gap-36))
 line('footrule',64,842,1536,842)
 t('total',spec['total_label']+' '+fmt(total)+spec['unit'],64,860,650,34,22,ink,True)
 t('foot',spec['footnote'],760,860,776,34,19,muted,False,'right')
 return dict(id=spec['id'],title=spec['title'],background=theme['background'],source_ids=[spec['source_id']],components=[dict(id='native-evidence',type='primitives',ops=A)]),dict(total_change=total,top_change=top,contribution=share,scale_max=limit,rows=rows)

