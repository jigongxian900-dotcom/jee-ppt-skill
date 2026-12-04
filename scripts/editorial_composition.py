"""Small native composition tools, not fixed slide templates or taste scoring.

Preserves text rather than silently shrinking. Image anchors are supplied by a
human/vision inspection and mapped through contain-fit geometry. No automatic
object recognition or engineering inference is claimed.
"""
from pathlib import Path
import math
from PIL import Image

def _box(b):
 if len(b)!=4 or not all(isinstance(v,(int,float))and not isinstance(v,bool)and math.isfinite(v)for v in b)or min(b[2:])<=0:raise ValueError('finite positive box required')
 return list(b)

def type_block(id,text,box,*,size=32,color='#172033',bold=False,font='Microsoft YaHei',align='left',line_height=1.7):
 """Explicit lines with a conservative height budget; never change content/size.

Width is not auto-guaranteed; actual font/layout validation remains required.
"""
 x,y,w,h=_box(box)
 if not isinstance(text,str)or not text:raise ValueError('text required')
 if not math.isfinite(size)or size<=0 or not math.isfinite(line_height)or line_height<1.6:raise ValueError('positive size and line height >=1.6 required')
 required=len(text.split('\n'))*size*line_height
 if h+1e-8<required:raise ValueError(f'{id}: requires {required:g}px height, got {h:g}; enlarge/recompose, no shrinking')
 return dict(id=id,kind='text',text=text,x=x,y=y,w=w,h=h,size=size,color=color,bold=bold,font=font,align=align)

def image_landmarks(id,path,box,landmarks,*,color='#63738B',width=2,source_crop=None):
 """Return contain-fit image plus native leaders; anchors are original-image UV.

Each landmark has id, anchor=[u,v], label_box and text, and must cite an inspected
source. Leaders terminate at a user-chosen label edge, never inside its text.
"""
 x,y,w,h=_box(box);path=Path(path)
 with Image.open(path) as im:iw,ih=im.size
 crop=source_crop or [0,0,0,0]
 if len(crop)!=4 or any(not isinstance(v,(int,float))or not math.isfinite(v)or not 0<=v<1 for v in crop)or crop[0]+crop[2]>=1 or crop[1]+crop[3]>=1:raise ValueError('invalid crop')
 vl,vt,vr,vb=crop;cw,ch=iw*(1-vl-vr),ih*(1-vt-vb)
 scale=min(w/cw,h/ch);nw,nh=cw*scale,ch*scale;ox=x+(w-nw)/2;oy=y+(h-nh)/2
 image=dict(id=id,type='image',path=str(path),x=ox,y=oy,w=nw,h=nh,fit='stretch',alt='Source-inspected visual with editable annotations')
 if source_crop:image['source_crop']=list(source_crop)
 ops=[];receipt=[]
 for item in landmarks:
  if not item.get('source'):raise ValueError('landmark needs inspected source')
  u,v=item['anchor']
  if not all(isinstance(q,(int,float))and math.isfinite(q)and 0<=q<=1 for q in (u,v)):raise ValueError('anchor outside source image')
  lx,ly,lw,lh=_box(item['label_box']);edge=item.get('edge','right')
  if edge not in ('left','right','top','bottom'):raise ValueError('invalid label edge')
  if not vl<=u<=1-vr or not vt<=v<=1-vb:raise ValueError('anchor excluded by crop')
  ax,ay=ox+(u-vl)/(1-vl-vr)*nw,oy+(v-vt)/(1-vt-vb)*nh
  target={'left':(lx,ly+lh/2),'right':(lx+lw,ly+lh/2),'top':(lx+lw/2,ly),'bottom':(lx+lw/2,ly+lh)}[edge]
  if lx<=ax<=lx+lw and ly<=ay<=ly+lh:raise ValueError('label obscures anchor')
  commands=[['M',ax,ay]]+[ ['L',*q] for q in item.get('via',[])]+[['L',*target]]
  ops.append(dict(id=item['id']+'-leader',kind='path',commands=commands,fill=None,color=color,width=width))
  ops.append(type_block(item['id'],item['text'],item['label_box'],size=item.get('size',26),color=item.get('color',color),bold=item.get('bold',False)))
  receipt.append(dict(id=item['id'],source=item['source'],source_anchor=[u,v],effective_anchor=[ax,ay],effective_image_box=[ox,oy,nw,nh]))
 return image,ops,receipt

def purchase_rows(rows,*,box,columns=(.20,.42,.38),font='Microsoft YaHei',ink='#172033',muted='#5E6877',accent='#2E5AC4'):
 """Explicit question → sourced answer → practical implication; no invented advice.

Missing evidence errors instead of dressing an empty feature list as buying help.
Author decides content and visual fit; no completeness score is inferred.
"""
 x,y,w,h=_box(box)
 if not rows or len(columns)!=3 or any(q<=0 for q in columns)or abs(sum(columns)-1)>1e-8:raise ValueError('rows and three positive column shares required')
 rh=h/len(rows);ops=[]
 for i,r in enumerate(rows):
  if not all(r.get(k)for k in ('question','answer','implication','source')):raise ValueError('purchase row needs question, answer, implication, source')
  xx=x
  for j,key in enumerate(('question','answer','implication')):
   ww=w*columns[j];ops.append(type_block(f'purchase-{i}-{key}',r[key],[xx,y+i*rh+18,ww-25,rh-30],size=r.get('size',26),font=font,color=accent if j==0 else ink if j==1 else muted,bold=j==0));xx+=ww
  ops.append(dict(id=f'purchase-line-{i}',kind='path',commands=[['M',x,y+(i+1)*rh],['L',x+w,y+(i+1)*rh]],fill=None,color='#D8DFE8',width=1))
 return ops
