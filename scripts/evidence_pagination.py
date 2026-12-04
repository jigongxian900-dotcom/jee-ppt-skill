"""Measured, lossless pagination for nonnegative evidence rows; no auto shrinking."""
import math
from text_layout import wrap

def paginate(rows,*,label_width=590,font_size=26,body_height=480,line_height=1.4,gap=24,domain_max=200):
 if not isinstance(rows,list) or not rows:raise ValueError('Nonempty evidence rows required')
 if any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or v<=0 for v in [label_width,font_size,body_height,line_height,domain_max]):raise ValueError('Positive finite layout/domain required')
 if isinstance(gap,bool) or not isinstance(gap,(int,float)) or not math.isfinite(gap) or gap<0:raise ValueError('Finite nonnegative gap required')
 ids=[];planned=[]
 for i,row in enumerate(rows):
  if not isinstance(row,dict):raise ValueError('Row must be object')
  if 'value' not in row:raise ValueError('Each row must include value; unknown values must be explicit None')
  key=row.get('source_id');label=row.get('label');value=row.get('value')
  if not isinstance(key,str) or not key or key in ids:raise ValueError('Unique nonempty source_id required')
  if not isinstance(label,str) or not label.strip():raise ValueError('Full nonempty label required')
  if value is not None and (isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value) or not 0<=value<=domain_max):raise ValueError('Known value must be finite and inside shared domain; missing is None')
  ids.append(key);lines=wrap(label,label_width,font_size)
  if ''.join(lines)!=label.replace('\n',''):raise ValueError('Wrapping changed source characters; adjust width explicitly')
  height=max(70,len(lines)*font_size*line_height+gap)
  if height>body_height:raise ValueError('One full label cannot fit at requested size; enlarge body, do not shrink')
  planned.append({'source_id':key,'source_index':i,'label':label,'lines':lines,'value':value,'height':height,'font_size':font_size})
 pages=[];page=[];used=0
 for row in planned:
  if page and used+row['height']>body_height:pages.append(page);page=[];used=0
  page.append(dict(row,y_offset=used));used+=row['height']
 if page:pages.append(page)
 flat=[r['source_id'] for p in pages for r in p]
 if flat!=ids:raise RuntimeError('Pagination changed source order/membership')
 return {'pages':pages,'source_ids':ids,'source_count':len(rows),'missing_source_ids':[r['source_id'] for r in rows if r['value'] is None],'domain':[0,domain_max],'font_size':font_size,'label_width':label_width,'body_height':body_height,'scope':'source-regenerable editable shapes; not Excel-linked native charts'}




