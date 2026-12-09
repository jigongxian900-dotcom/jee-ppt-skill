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
    if d.get("corow") is not None: rows(d["corow"])
    return d
def rows(spec):
    need(isinstance(spec,dict),"co-row must be structured")
    need(all(text(spec.get(k)) for k in ("prior","current","metric","measure")) and spec["prior"]!=spec["current"],"explicit distinct periods and two metrics required")
    scale=num(spec.get("measure_max"))
    need(scale>0,"secondary scale must start at zero and span a positive domain")
    rs=spec.get("rows")
    need(isinstance(rs,list) and len(rs) in range(2,5),"use two through four rows for this evidence figure")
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
        v=num(x.get("measure"))
        need(0<=v<=scale,"secondary metric out of domain")
        result.append((x["name"],*pair,v))
    need(spec.get("highlight") in names,"emphasis must identify a compared entity")
    return scale,result
def direction(brief):
    d=contract(brief)
    if d is None: return ""
    if d["mode"]=="scene":
        s=f"只用「{d['subject']}」执行「{d['action']}」，禁止误画成「{d['reject_subject']}」。同一画面的实际连接点：「{d['join']}」；证据净区：「{d['quiet_zone']}」。边缘连续进入版面，不另贴右侧照片。"
    else:
        s=f"本页由证据图组织全幅，不补照片或背景物件：{d['reason']}。"
    if z:=d.get("corow"):
        s+=f" 让图表做骨架：对象只命名一次，{z['prior']}和{z['current']}以共用百分比尺比较，同一对象同行接{z['measure']}的独立零基准。不同单位绝不共尺。净区留给从源数生成的精确共行图，场景不充当证据。观测值、条件情景与验证门槛分别呈现。"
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

def svg(spec):
    scale,rs=rows(spec); w=1080; h=146+len(rs)*90
    bound=spec.get('label_mode')=='bound'
    left,right=(224,635) if bound else (167,690)
    def q(x): return escape(str(x))
    def f(x): return f"{x:.3f}"
    def rgba(c): return c
    s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{q(spec["metric"])}与{q(spec["measure"])}共行对照">',
       '<g font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="#20332f">']
    def txt(x,y,v,size=19,fill="#20332f",weight=500,anchor="start"):
        s.append(f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{q(v)}</text>')
    def line(a,b,c,d,color="#d5d9d4",thick=1):
        s.append(f'<line x1="{f(a)}" y1="{f(b)}" x2="{f(c)}" y2="{f(d)}" stroke="{color}" stroke-width="{thick}"/>')
    txt(0,31,"对象",21,weight=700)
    txt(167,31,spec["metric"],23,weight=700)
    txt(764,31,spec["measure"],23,weight=700)
    txt(167,63,spec["prior"]+" → "+spec["current"],17)
    txt(764,63,"共用零点",17)
    for i,(name,p,c,m) in enumerate(rs):
        y=107+i*90; accent="#9a431c" if name==spec["highlight"] else "#435c54"
        txt(0,y+10,name,29,accent,700)
        line(left,y+6,right,y+6); line(764,y+6,1000,y+6)
        pos=lambda v:left+(right-left)*float(v)/100
        xp,xc=pos(p[2]),pos(c[2])
        line(xp,y+6,xc,y+6,accent,4)
        s.append(f'<circle cx="{f(xp)}" cy="{y+6}" r="6" fill="#fafaf7" stroke="{accent}" stroke-width="2"/><circle cx="{f(xc)}" cy="{y+6}" r="7" fill="{accent}"/>')
        # Keep previous/current exact labels in fixed columns even if they share a point.
        read=lambda z:f"{z[0]}/{z[1]}（{float(z[2]):.1f}".rstrip("0").rstrip(".")+"%）"
        if bound:
            pct=lambda z:(f"{float(z[2]):.1f}".rstrip("0").rstrip("."))+"%"
            if xp==xc:
                txt(xp,y-9,pct(c),18,accent,700,"middle")
            elif xp<xc:
                txt(xp-11,y+12,pct(p),17,accent,500,"end")
                txt(xc+11,y+12,pct(c),19,accent,700)
            else:
                txt(xp+11,y+12,pct(p),17,accent)
                txt(xc-11,y+12,pct(c),19,accent,700,"end")
            txt(left,y+34,f"{p[0]}/{p[1]} → {c[0]}/{c[1]}",16)
        else:
            txt(167,y+36,read(p),17); txt(431,y+36,read(c),17,accent,700)
        width=236*float(m/scale)
        s.append(f'<rect x="764" y="{y-2}" width="{f(width)}" height="16" fill="{accent}"/>')
        txt(min(1032,774+width),y+12,format(m.normalize(),"f"),22,accent,700)
        line(0,y+54,1055,y+54)
    txt(left,h-13,"0%",15); txt(right-(33 if not bound else 0),h-13,"100%",15,anchor="end" if bound else "start");txt(764,h-13,"0",15);txt(977,h-13,format(scale.normalize(),"f"),15)
    return "".join(s)+"</g></svg>\n"
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("json",type=Path);p.add_argument("svg",type=Path);a=p.parse_args()
    a.svg.write_text(svg(json.loads(a.json.read_text(encoding="utf-8-sig"))),encoding="utf-8")

