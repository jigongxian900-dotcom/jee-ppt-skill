"""Bind a report's subject to its evidence and render truthful paired-row marks."""
from decimal import Decimal, InvalidOperation
from html import escape
from pathlib import Path
import argparse
import json

LIGHT = ("经营图像用真实环境光和哑光表面。除非明确有信息职责，不加全页体积光、镜头眩光、"
         "塑料高光、过度3D渲染或发光描边；不以大斜切条、孤立照片栏或重复卡片分区。")
def text(v):
    return isinstance(v,str) and bool(v.strip())
def need(ok, why):
    if not ok: raise ValueError(why)
def num(v):
    try: n=Decimal(str(v))
    except InvalidOperation as exc: raise ValueError("not a number") from exc
    need(n.is_finite(),"not a finite value");return n
def contract(brief):
    d=brief.get("visual_evidence_contract")
    if d is None:
        need(brief.get("visual_evidence_required") is not True,"missing visual evidence contract")
        return None
    need(isinstance(d,dict) and d.get("mode") in {"scene","evidence_only"},"declare visual evidence mode")
    if d["mode"]=="scene":
        need(all(text(d.get(k)) for k in ("subject","action","join","quiet_zone","reject_subject")),
             "scene must bind a real subject, action, continuous surface, quiet zone and misleading substitute")
        need(d["subject"].strip()!=d["reject_subject"].strip(),"reject_subject cannot be the intended subject")
    else:
        need(text(d.get("reason")),"evidence-only page needs an explicit reason")
        need(not any(k in d for k in ("subject","action","join","quiet_zone","reject_subject")),"evidence-only page cannot ask for a scene")
    if d.get("corow") is not None:
        c=d["corow"]
        if isinstance(c,dict) and "frame" in c: svg(c)
        else: rows(c)
    return d
def rows(spec):
    need(isinstance(spec,dict),"co-row must be structured")
    need(all(text(spec.get(k)) for k in ("prior","current","metric","measure")) and spec["prior"]!=spec["current"],"explicit distinct periods and two metrics required")
    for field in ("entity", "measure_note", "ratio_note"):
        need(field not in spec or text(spec[field]), f"{field} must be a nonempty label")
    derived=spec.get("measure_mode")=="complement_change"
    if "split_change" in spec:
        need(type(spec["split_change"]) is bool,"split_change must be boolean")
    if spec.get("split_change"):
        need(derived and text(spec.get("measure_note")),"split_change requires complement_change and a group heading")
    if derived:
        need(spec.get("label_mode")=="period_columns","derived changes need period_columns")
    scale=num(spec.get("measure_max",1) if derived else spec.get("measure_max"))
    need(scale>0,"secondary scale must start at zero and span a positive domain")
    rs=spec.get("rows")
    need(isinstance(rs,list) and len(rs)>=2,"use at least two comparison rows")
    if len(rs)>4: need("frame" in spec,"additional rows require a target frame and minimum text size")
    names=set(); result=[]
    for x in rs:
        need(isinstance(x,dict) and text(x.get("name")) and x["name"] not in names,"unique compared entities required")
        names.add(x["name"])
        pair=[]
        for k in ("prior","current"):
            z=x.get(k)
            need(isinstance(z,list) and len(z)==2 and all(type(i) is int for i in z) and 0<=z[0]<=z[1] and z[1]>0,
                 "observed metric requires numerator and nonzero denominator")
            pair.append((z[0],z[1],100*Decimal(z[0])/z[1]))
        if derived:
            v=Decimal(_remainder(pair[1])-_remainder(pair[0]))
            if "measure" in x:
                need(v==num(x["measure"]),"declared value conflicts with derived change")
            if "measure_max" in spec:
                need(abs(v)<=scale,"change exceeds declared absolute bound")
            else:
                scale=max(scale,abs(v))
        else:
            v=num(x.get("measure"))
            need(0<=v<=scale,"secondary metric out of domain")
        result.append((x["name"],*pair,v))
    need(spec.get("highlight") in names,"emphasis must identify a compared entity")
    return scale,result
def _remainder(pair):
    return pair[1]-pair[0]

def complement_totals(spec):
    """Aggregate only disjoint categories. A zero or offsetting net has no simple share."""
    need(spec.get("measure_mode")=="complement_change","requires complement_change")
    need(spec.get("disjoint_rows") is True,"only aggregate disjoint categories")
    _,data=rows(spec)
    before=sum(_remainder(p) for _,p,_,_ in data)
    after=sum(_remainder(c) for _,_,c,_ in data)
    net=after-before
    highlight=next(int(v) for name,_,_,v in data if name==spec["highlight"])
    share=None
    if net and all(v*net>=0 for _,_,_,v in data):
        share=Decimal(highlight)*100/net
    return dict(prior=before,current=after,change=net,highlight=highlight,share=share)

def direction(brief):
    d=contract(brief)
    if d is None: return ""
    if d["mode"]=="scene":
        s=f"只用「{d['subject']}」执行「{d['action']}」，禁止误画成「{d['reject_subject']}」。同一画面的实际连接点：「{d['join']}」；证据净区：「{d['quiet_zone']}」。边缘连续进入版面，不另贴右侧照片。"
    else:
        s=f"本页由证据图组织全幅，不补照片或背景物件：{d['reason']}。"
    if z:=d.get("corow"):
        s+=f" 让图表做骨架：对象只命名一次，{z['prior']}和{z['current']}以共用百分比尺比较，同一对象同行接{z['measure']}的独立零基准。不同单位绝不共尺。净区留给从源数生成的精确共行图，场景不充当证据。观测值、条件情景与验证门槛分别呈现。"
        if z.get("label_mode")=="period_columns":
            s+="两期从左到右按时间分列。每列比率下面对齐本期的分子与分母，紧接一列百分点变化，末列独立条形直标量值。"
            if z.get("measure_mode")=="complement_change":
                s+="末列按各期分母扣除分子的余量计算变化。直标两期余量，正负变化沿同一零点分别向右、向左。"
                if z.get("split_change"):
                    s+="原值对与净变化分成横向两列，分组标题只写一次。比率、原值和变化用字阶区分。"
        elif z.get("label_mode")=="bound":
            s+="空心点代表前期，实心点代表后期。分数复用相同点形，短距离点错开高度，基线遇字留白。"
    return "【场景主体和证据骨架｜不上屏】\n"+s+LIGHT
def inspect(brief, review):
    d=contract(brief)
    if d is None: return
    r=review.get("visual_evidence_review")
    need(isinstance(r,dict) and all(text(r.get(k)) for k in ("first_fixation","evidence_location")),"inspect the rendered focus and evidence (not the prompt)")
    need(r.get("overshading") is False,"overdone lighting/material treatment has not passed")
    if d["mode"]=="scene":
        need(r.get("subject_match") is True and text(r.get("actual_join")) and r.get("pasted_panel") is False,
             "check the subject and continuous layout link on the actual render")
    if d.get("corow"):
        need(r.get("paired_rows") is True and r.get("observed_scenario_distinct") is True and text(r.get("scale_witness")),
             "verify paired rows, sources/scale and historical-vs-scenario separation")

def _width(label,size):
    """Budget for common CJK sans faces, including heavier Latin glyphs."""
    import unicodedata
    def em(ch):
        if unicodedata.combining(ch): return 0
        if unicodedata.east_asian_width(ch) in "WFA": return 1.08
        if ch in "0123456789": return .68
        if ch in " .,/": return .52
        if ch in "MW@%mw": return 1.12
        return .90 if ch.isascii() else 1.12
    return sum(em(c) for c in str(label))*size

def _fit(label,size,span,minimum=16,wrap=False):
    """Exhaust single-line sizes, then balance two lines or refuse."""
    for pt in range(size,minimum-1,-1):
        if _width(label,pt)<=span: return pt,[label]
    if wrap:
        for pt in range(size,minimum-1,-1):
            if _width(label,pt)>2*span: continue
            cuts=[(max(_width(label[:i],pt),_width(label[i:],pt)),i)
                  for i in range(1,len(label))]
            # Avoid breaking a word when an intervening space will fit.
            valid=[(width,i) for width,i in cuts if width<=span]
            if valid:
                words=[c for c in valid if label[c[1]-1].isspace()]
                _,i=min(words or valid)
                return pt,[label[:i].rstrip(),label[i:].lstrip()]
    raise ValueError("label exceeds available column; use shorter units, split the page or use a table")

def _plain(d):
    if not d:
        return "0"
    need(abs(d.adjusted())<=24,"measure exceeds printable range; change its unit")
    result=format(d,"f")
    return result.rstrip("0").rstrip(".") if "." in result else result

def _period_columns(spec,scale,rs):
    """Keep time left-to-right, compare ratio and numerator on the same vertical."""
    ink="#12373a"; quiet="#486164"; accent="#a63d19"; grid="#b7c9c6"
    split=spec.get("split_change") is True
    w,step,head=(1320,108,104) if split else (1200,101,89)
    h=head+len(rs)*step+8
    entity=spec.get("entity","对象")
    lead=max(150,min(260,int(max(_width(n,26) for n,*_ in rs))+38))
    derived=spec.get("measure_mode")=="complement_change"
    start=833 if derived else 859
    if split:
        start=1040
        split_at=795
        raw_center=(split_at+start)/2
    col=((split_at if split else start)-lead)/3
    cx=[lead+(j+.5)*col for j in range(3)]
    values=[_plain(m) for *_,m in rs]
    span=min(255,w-start-max(_width(v,28) for v in values)-30)
    span=max(125,span)
    note=spec.get("measure_note","前期 → 后期" if derived else spec["current"])
    if derived:
        values=[("+" if m>0 else "−" if m<0 else "")+_plain(abs(m)) for *_,m in rs]
        lo=min([Decimal(0)]+[m for *_,m in rs])
        hi=max([Decimal(0)]+[m for *_,m in rs])
        if "measure_max" in spec:
            if lo<0: lo=-scale
            if hi>0: hi=scale
        gutter=max(_width(v,26) for v in values)+18
        left=start+(gutter if lo<0 else 0)
        right=w-6-(gutter if hi>0 or not lo else 0)
        need(right-left>=85,"signed change needs wider columns or shorter units")
        unit=(right-left)/float(hi-lo or 1)
        zero=left-float(lo)*unit
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(spec["metric"])}分期对照及{escape(spec["measure"])}">',
         '<g font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif" style="font-variant-numeric:tabular-nums">']
    def label(x,y,t,size,space,color=ink,weight=500,anchor="middle"):
        pt,_=_fit(t,size,space,17)
        out.append(f'<text x="{x:.2f}" y="{y}" fill="{color}" font-size="{pt}" font-weight="{weight}" text-anchor="{anchor}">{escape(t)}</text>')
    def rule(y,color=grid):
        out.append(f'<line x1="5" x2="{w-5}" y1="{y}" y2="{y}" stroke="{color}" stroke-width="1.5"/>')
    label(6,80 if split else 58,entity,24,lead-28,ink,700 if not split else 500,"start")
    projection=spec.get("projection") is True
    precise=bool(spec.get("ratio_note"))
    top,bottom=(25,23 if projection else 21) if precise else (21,24)
    secondary=ink if projection else quiet
    subweight=700 if projection else 500
    if split:
        # Label each group once. Keep period readings and the two change columns distinct.
        rate=spec["metric"]+("　·　"+spec["ratio_note"] if precise else "")
        label((lead+split_at)/2,29,rate,24,split_at-lead-28,ink,700)
        label((split_at+w)/2,29,note,24,w-split_at-26,ink,700)
        for a,b in ((lead+4,split_at-21),(split_at+20,w-6)):
            out.append(f'<line x1="{a}" x2="{b}" y1="46" y2="46" stroke="{grid}" stroke-width="1.5"/>')
        for x,t in zip(cx,(spec["prior"],spec["current"],"变化（百分点）")):
            label(x,81,t,24,col-16,ink,500)
        label(raw_center,81,"前期 → 后期",24,start-split_at-18,ink,500)
        label(start,81,spec["measure"],24,w-start-12,ink,500,"start")
    else:
        for j,period in enumerate(("prior","current")):
            label(cx[j],28,spec[period],top,col-16,ink if precise else quiet,700 if precise else 500)
            label(cx[j],66,spec.get("ratio_note",spec["metric"]),bottom,col-14,
                  secondary if precise else ink,subweight if precise else 700)
        if precise:
            label(cx[2],28,"变化（百分点）",24,col-16,ink,700)
            label(cx[2],66,"后期 − 前期" if projection else "后期率 − 前期率",bottom,col-16,secondary,subweight)
            label(start,28,spec["measure"],24,w-start-12,ink,700,"start")
            label(start,66,note,bottom,w-start-12,secondary,subweight,"start")
        else:
            label(cx[2],28,"后期 − 前期",20,col-20,quiet)
            label(cx[2],66,"变化（百分点）",24,col-20,ink,700)
            label(start,28,note,21,w-start-12,quiet,500,"start")
            label(start,66,spec["measure"],24,w-start-12,ink,700,"start")
    rule(head,ink)
    def fmt(value):
        return f"{value:.1f}".rstrip("0").rstrip(".")
    for i,(n,p,c,m) in enumerate(rs):
        y=head+i*step
        chosen=n==spec["highlight"]
        color=accent if chosen else ink
        size,parts=_fit(n,27,lead-25,19,True)
        for k,t in enumerate(parts):
            label(6,y+60+(k-(len(parts)-1)/2)*(size+13),t,size,lead-25,color,700,"start")
        for j,z in enumerate([p,c]):
            label(cx[j],y+42 if projection else y+43,fmt(z[2])+"%",31,col-20,color,700 if j or (projection and not split) else 500)
            label(cx[j],y+(84 if split else 81 if projection else 79),f"{z[0]} / {z[1]}",23 if projection else 21,col-20,secondary,500 if split else subweight)
        change=c[2]-p[2]
        delta=("+" if change>0 else "−" if change<0 else "")+fmt(abs(change))
        if change and not round(change,1):
            delta="增幅 < 0.1" if change>0 else "降幅 < 0.1"
        label(cx[2],y+60,delta,31,col-20,color,700)
        if derived:
            end=zero+float(m)*unit
            direction=-1 if m<0 or (m==0 and lo<0 and hi==0) else 1
            base=y+(42 if split else 22)
            out.append(f'<rect x="{min(zero,end):.3f}" y="{base}" width="{abs(end-zero):.3f}" height="20" fill="{accent if chosen else quiet}"/>')
            if lo<0:
                out.append(f'<rect x="{zero-0.75:.3f}" y="{base-6}" width="1.5" height="32" fill="{quiet}"/>')
            label(end+direction*12,base+20,values[i],26,gutter-14,color,700,"end" if direction<0 else "start")
            pair=f"{_remainder(p)} → {_remainder(c)}"
            if split:
                label(raw_center,y+61,pair,25,start-split_at-22,ink,500)
            else:
                label(start,y+81,pair,23,w-start-8,secondary,subweight,"start")
        else:
            width=span*float(m/scale)
            out.append(f'<rect x="{start}" y="{y+40}" width="{width:.3f}" height="21" fill="{accent if chosen else quiet}"/>')
            label(start+width+14,y+60,values[i],28,w-start-span-22,color,700,"start")
        rule(y+step)
    return "".join(out)+"</g></svg>\n"

def svg(spec):
    """Fit the actual figure, including wrapped headers, at the requested reading size."""
    drawing = _draw_rows(spec)
    if "frame" not in spec:
        return drawing
    from xml.etree import ElementTree as ET
    frame=spec["frame"]
    keys=("width","height","min_text")
    need(isinstance(frame, dict) and all(k in frame and num(frame[k])>0 for k in keys),
         "frame needs positive width, height and min_text in target pixels")
    width,height,floor=(num(frame[k]) for k in keys)
    tree=ET.fromstring(drawing)
    zoom=min(width/num(tree.get("width")),height/num(tree.get("height")))
    smallest=min(num(el.get("font-size")) for el in tree.findall(".//{*}text"))
    need(smallest*zoom>=floor,
         f"smallest label would be {smallest*zoom:.2f}px, below {floor}px. Enlarge the plot or separate detail.")
    return drawing

def _draw_rows(spec):
    scale,rs=rows(spec)
    if spec.get("label_mode")=="period_columns":
        return _period_columns(spec,scale,rs)
    bound=spec.get("label_mode")=="bound"
    ink="#14383b"; quiet="#4e6769"; accent="#aa3e19"; grid="#c2cecb"
    axis=spec.get("entity","对象")
    w=1080
    high=max(_width(n,25) for n,*_ in rs)
    # Preserve ordinary legacy geometry. Both columns adapt before drawing any mark.
    start= max(167,min(271,int(high)+32))
    end=690
    bstart=764
    left,right=(start+84,666) if bound else (start,end)
    numbers=[_plain(m) for *_,m in rs]
    max_width=max(_width(v,22) for v in numbers)
    barwidth=min(236, w-bstart-21-int(max_width))
    if barwidth<115: barwidth=115
    namefits=[_fit(n,25,start-27,18,True) for n,*_ in rs]
    pairs=[f"○ {p[0]}/{p[1]}    ● {c[0]}/{c[1]}" for n,p,c,m in rs]
    pct=lambda z: f"{z[2]:.1f}".rstrip("0").rstrip(".")+"%"
    legend="○ "+spec["prior"]+"     ● "+spec["current"]
    heads=[(6,axis,start-29),(start,spec["metric"],bstart-start-26),(bstart,spec["measure"],w-bstart-10)]
    headings=[(x,*_fit(t,23,lim,18,True)) for x,t,lim in heads]
    head=82+30*max(len(lines)-1 for _,_,lines in headings)
    step=102
    h=head+len(rs)*step+39
    s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(spec["metric"])}与{escape(spec["measure"])}共行对照">',
       f'<g font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif" style="font-variant-numeric:tabular-nums;white-space:pre">']
    def txt(x,y,v,size=18,fill=ink,weight=500,anchor="start"):
        s.append(f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(v))}</text>')
    def line(a,b,c,d,color=grid,thick=1):
        s.append(f'<line x1="{a:.3f}" y1="{b}" x2="{c:.3f}" y2="{d}" stroke="{color}" stroke-width="{thick}"/>')
    for x,size,labels in headings:
        for j,t in enumerate(labels): txt(x,head-53-30*(len(labels)-1-j),t,size,ink,700)
    txt(start,head-20,legend,_fit(legend,17,bstart-start-26)[0],quiet)
    unit=spec.get("measure_note","各行从零起算")
    txt(bstart,head-20,unit,_fit(unit,17,w-bstart-10)[0],quiet)
    line(6,head,w-6,head,ink,1.5)
    for i,(name,p,c,m) in enumerate(rs):
        y=head+i*step+35
        color=accent if name==spec["highlight"] else quiet
        size,names=namefits[i]
        for j,n in enumerate(names):
            txt(6,y+18+(j-(len(names)-1)/2)*(size+13),n,size,color,700)
        pos=lambda v: left+(right-left)*float(v)/100
        xp,xc=pos(p[2]),pos(c[2])
        if not bound:
            line(left,y,right,y,grid,2)
        else:
            # Clip the baseline on both sides of the data labels.
            lo,hi=sorted((xp,xc))
            if lo-left>88: line(left,y,lo-84,y,grid,2)
            if right-hi>88: line(hi+84,y,right,y,grid,2)
        stagger=8 if 0<abs(xp-xc)<17 else 0
        line(xp,y-stagger,xc,y+stagger,color,4)
        # A concentric ring keeps both observations visible at an exact tie.
        r=10 if xp==xc else 6
        s.append(f'<circle cx="{xp:.3f}" cy="{y-stagger}" r="{r}" fill="#fff" stroke="{color}" stroke-width="2.5"/><circle cx="{xc:.3f}" cy="{y+stagger}" r="7" fill="{color}"/>')
        if bound:
            if xp==xc:
                txt(xc+16,y+7,pct(c),19,color,700)
            else:
                sign=1 if xc>=xp else -1
                txt(xp-14*sign,y+7-stagger,pct(p),18,color,500,"end" if sign>0 else "start")
                txt(xc+14*sign,y+7+stagger,pct(c),19,color,700,"start" if sign>0 else "end")
            txt(start,y+43,pairs[i],_fit(pairs[i],17,bstart-start-25)[0],quiet)
        else:
            for j,z in enumerate([p,c]):
                read=f"{z[0]}/{z[1]}（{pct(z)}）"
                col=(bstart-start-10)//2
                txt(start+col*j,y+35,read,_fit(read,17,col-12)[0],color,700 if j else 500)
        width=barwidth*float(m/scale)
        s.append(f'<rect x="{bstart}" y="{y-1}" width="{width:.3f}" height="18" fill="{color}"/>')
        value=numbers[i]
        txt(bstart+width+11,y+16,value,_fit(value,22,w-bstart-barwidth-18)[0],color,700)
        line(6,y+step-35,w-6,y+step-35)
    txt(left,h-12,"0%",16,quiet); txt(right,h-12,"100%",16,quiet,500,"end")
    txt(bstart,h-12,"0",16,quiet)
    maximum=_plain(scale)
    txt(bstart+barwidth,h-12,maximum,_fit(maximum,16,barwidth-26)[0],quiet,500,"end")
    return "".join(s)+"</g></svg>\n"

def check_bar_scanline(rgb, *, origin, pixels_per_unit, bars):
    """Check a horizontal slice of the final raster against zero-based linear bars.

    rgb is a scanline cropped to the plot, bars is [(RGB, signed_value), ...].
    For each series use a different opaque solid colour. No image dependency.
    """
    origin,scale=float(num(origin)),float(num(pixels_per_unit))
    need(0 <= origin <= len(rgb) and scale>0 and bars, "invalid plot calibration")
    def colour(c):
        return isinstance(c,(tuple,list)) and len(c)==3 and all(type(k)==int and 0<=k<=255 for k in c)
    def close(c,d): return max(abs(x-y) for x,y in zip(c,d)) <= 12
    need(all(colour(c) for c in rgb),"expected RGB pixels")
    observed=[]
    for i,(paint,value) in enumerate(bars):
        need(colour(paint) and not any(close(paint,q[0]) for q in bars[:i]),"need distinct RGB fills")
        delta=scale*float(num(value))
        a,b=sorted((origin,origin+delta))
        need(0<=a<=b<=len(rgb),"bar exceeds plot")
        hits=[j for j,c in enumerate(rgb) if close(paint,c)]
        if delta==0:
            need(len(hits)<=2 and all(abs(j-origin)<=2 for j in hits),"unexpected nonzero bar")
            observed.append(0)
            continue
        need(b-a>=5,"increase raster resolution")
        need(hits and abs(hits[0]-a)<=2 and abs(hits[-1]+1-b)<=2 and
             hits[-1]-hits[0]+1-len(hits)<=1,"wrong bar side, length or continuity")
        observed.append((1 if delta>0 else -1)*(hits[-1]-hits[0]+1))
    return observed

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("json",type=Path);p.add_argument("svg",type=Path);a=p.parse_args()
    a.svg.write_text(svg(json.loads(a.json.read_text(encoding="utf-8-sig"))),encoding="utf-8")
