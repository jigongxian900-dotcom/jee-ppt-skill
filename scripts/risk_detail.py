"""Optional measured risk detail view. Preserves coordinates and full overview on every page."""
import copy, math
from text_layout import wrap

def plan(spec):
    from engine import finite
    pts=spec.get('data',{}).get('points',[])
    if not isinstance(pts,list) or not pts: raise ValueError('risk detail requires nonempty points')
    W,H=spec.get('size',[1100,470]); f=spec.get('detail_font_size',18)
    if any(not finite(v) or v<=0 for v in (W,H,f)): raise ValueError('finite positive canvas/font required')
    if W<900 or H<420: raise ValueError('risk detail needs a larger frame or separate overview and detail pages')
    bounds=[]
    for key in ('x','y'):
        lo=spec.get(key+'_min'); hi=spec.get(key+'_max')
        if not finite(lo) or not finite(hi) or hi<=lo: raise ValueError('risk detail requires explicit finite increasing domains')
        bounds.append((lo,hi))
    for i,p in enumerate(pts):
        if not isinstance(p,dict): raise ValueError('point must be an object')
        if not finite(p.get('size')) or p['size']<0: raise ValueError('finite nonnegative size required')
        for k,(lo,hi) in zip(('x','y'),bounds):
            v=p.get(k)
            if v is not None and (not finite(v) or not lo<=v<=hi): raise ValueError('point outside finite domain: '+str(i))
    gutter=36; left=64; top=125; bottom=H-115
    rail_x=W*.57; rail_w=W-rail_x-24; plot_w=rail_x-left-gutter; plot_h=bottom-top
    if plot_w<240 or plot_h<180: raise ValueError('risk detail frame too small at requested font')
    name_width=rail_w*.52
    rows=[]
    for i,p in enumerate(pts):
        name=str(p.get('label') or ('Item '+str(i+1)))
        lines=wrap(name,name_width-16,f,bold=True)
        rh=max(2.8*f,(len(lines)+1.25)*f)
        if rh>plot_h-38: raise ValueError('label cannot fit one detail page; enlarge frame')
        rows.append({'index':i,'lines':lines,'height':rh})
    pages=[]; page=[]; used=0
    for r in rows:
        if page and used+r['height']>plot_h-38: pages.append(page); page=[]; used=0
        page.append(r); used+=r['height']
    if page: pages.append(page)
    coords=[]; max_size=max(p['size'] for p in pts) or 1
    max_r=min(28,plot_w/15,plot_h/9)
    for i,p in enumerate(pts):
        if p.get('x') is None or p.get('y') is None: continue
        xx=left+(p['x']-bounds[0][0])/(bounds[0][1]-bounds[0][0])*plot_w
        yy=bottom-(p['y']-bounds[1][0])/(bounds[1][1]-bounds[1][0])*plot_h
        coords.append((i,xx,yy,max_r*math.sqrt(p['size']/max_size)))
    collisions=[(a[0],b[0]) for j,a in enumerate(coords) for b in coords[j+1:] if math.hypot(a[1]-b[1],a[2]-b[2])<a[3]+b[3]+4]
    fixed=bool(collisions or any(p['size']==0 for p in pts))
    return dict(pages=pages,coords=coords,fixed=fixed,bounds=bounds,left=left,top=top,bottom=bottom,
                plot_w=plot_w,plot_h=plot_h,rail_x=rail_x,rail_w=rail_w,font=f,
                source_rows=len(pts),missing_rows=[i for i,p in enumerate(pts) if p.get('x') is None or p.get('y') is None])

def specs(spec):
    """Explicit paginator: callers must retain every returned chart/page."""
    p=plan(spec)
    return [dict(copy.deepcopy(spec),detail_page=i) for i in range(len(p['pages']))]

def render(spec,at):
    from engine import _text,_line,_rect
    p=plan(spec)
    if len(p['pages'])>1 and 'detail_page' not in spec: raise ValueError('multiple detail pages required; emit every spec returned by risk_detail.specs')
    i=spec.get('detail_page',0)
    if type(i) is not int or not 0<=i<len(p['pages']): raise ValueError('invalid detail_page')
    pts=spec['data']['points']; W,H=spec.get('size',[1100,470]); ox,oy=at; f=p['font']; ops=[]
    primary=spec.get('palette',{}).get('primary','#C8102E'); ink='#24323C'; muted='#66717B'
    def T(id,text,x,y,w,h,size=f,color=ink,bold=False,align='left'):
        op=_text(id,text,ox+x,oy+y,w,h,size,color,bold,align);ops.append(op)
    def L(id,x1,y1,x2,y2,color='#BDC4CA',width=1):
        ops.append(_line(id,ox+x1,oy+y1,ox+x2,oy+y2,color,width))
    def D(id,x,y,r,color,opacity=1):
        ops.append(dict(id=id,kind='dot',x=ox+x-r,y=oy+y-r,w=r*2,h=r*2,color=color,opacity=opacity))
    T('risk-title',spec.get('title',''),12,8,W-24,36,24,ink,True)
    disclosure='总览固定点不编码大小；红点对应本页明细，灰点为其余；重合点需查明细' if p['fixed'] else '气泡面积编码大小；本页明细对应红色点'
    T('risk-disclosure',disclosure,12,48,W-24,30,16,muted)
    left,top,bottom,pw,ph=(p[k] for k in ('left','top','bottom','plot_w','plot_h'))
    L('risk-xaxis',left,bottom,left+pw,bottom); L('risk-yaxis',left,top,left,bottom)
    for axis,(lo,hi) in zip(('x','y'),p['bounds']):
        for k in range(5):
            v=lo+(hi-lo)*k/4
            if axis=='x':
                xx=left+pw*k/4;L('risk-xtick'+str(k),xx,bottom,xx,bottom+5)
                T('risk-xval'+str(k),f'{v:g}',xx-35,bottom+8,70,25,15,muted,False,'center')
            else:
                yy=bottom-ph*k/4; L('risk-ytick'+str(k),left-5,yy,left,yy)
                T('risk-yval'+str(k),f'{v:g}',0,yy-12,left-10,26,15,muted,False,'right')
    T('risk-xlabel',spec.get('x_label','X'),left,bottom+40,pw,26,17,ink,False,'center')
    T('risk-ylabel',spec.get('y_label','Y'),left,top-33,pw,28,17,ink)
    selected={r['index'] for r in p['pages'][i]}
    groups={}
    for j,xx,yy,r in p['coords']: groups.setdefault((xx,yy),[]).append((j,r))
    for g,((xx,yy),items) in enumerate(groups.items()):
        active=any(j in selected for j,_ in items)
        radius=4 if p['fixed'] else max(r for _,r in items)
        D('risk-point'+str(g),xx,yy,radius,primary if active else '#B8C0C6',.75)

    rx=p['rail_x']; rw=p['rail_w']; namew=rw*.52; valw=(rw-namew)/3
    headers=[spec.get('detail_name_label','对象'),spec.get('x_label','X'),spec.get('y_label','Y'),spec.get('size_label','大小')]
    for k,h in enumerate(headers):
        xx=rx if k==0 else rx+namew+(k-1)*valw; ww=namew if k==0 else valw
        lines=wrap(h,ww-8,14)
        if len(lines)>2: raise ValueError('detail header too long; use concise labels with units')
        T('risk-head'+str(k),'\n'.join(lines),xx,top-8,ww-8,38,14,muted,True)
    yy=top+38
    for row in p['pages'][i]:
        j=row['index'];d=pts[j];rh=row['height']
        L('risk-rule'+str(j),rx,yy+rh-8,rx+rw,yy+rh-8,'#E1E5E8')
        T('risk-name'+str(j),'\n'.join(row['lines']),rx,yy,namew-16,rh-10,f,ink,True)
        for k,key in enumerate(('x','y','size')):
            val=d.get(key);txt='—' if val is None else f'{val:g}'
            if len(wrap(txt,valw-8,f))>1: raise ValueError('value too wide; use a suitable unit or wider frame')
            T('risk-value'+str(j)+'-'+key,txt,rx+namew+k*valw,yy,valw-8,rh-10,f,ink)
        yy+=rh
    missing=f"；{len(p['missing_rows'])}项缺坐标，仅保留明细" if p['missing_rows'] else ''
    T('risk-page',f"完整总览 {len(pts)} 项 / 明细 {i+1} of {len(p['pages'])}"+missing,12,H-35,W-24,26,15,muted)
    return ops



