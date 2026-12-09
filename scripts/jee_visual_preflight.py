"""Typed, original scene/evidence preflight for a composed page."""
import math
from jee_composition_policy import rect,cross

def need(ok,msg):
    if not ok: raise ValueError(msg)
def words(s):
    return isinstance(s,str) and bool(s.strip())
def rgb(v):
    need(isinstance(v,list) and len(v)==3 and all(type(x) is int and 0<=x<=255 for x in v),"invalid sampled RGB")
    return v
def lum(v):
    v=[x/255 for x in rgb(v)]
    return sum(w*(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for w,x in zip((.2126,.7152,.0722),v))
def contrast(a,b):
    a,b=sorted((lum(a),lum(b)));return (b+.05)/(a+.05)
def inside(a,b):
    return a[0]>=b[0] and a[1]>=b[1] and a[2]<=b[2] and a[3]<=b[3]
def route_cards(r):
    import re
    if not isinstance(r,list) or not r: raise ValueError("registered visual assets are missing")
    named={}
    for x in r:
        need(isinstance(x,dict) and words(x.get("id")) and x["id"] not in named,"asset needs unique role ID")
        need(isinstance(x.get("sha256"),str) and re.fullmatch(r"[a-f0-9]{64}",x["sha256"]),
             "bind visual asset treatment to its actual digest")
        k,t=x.get("source_kind"),x.get("treatment")
        allowed={"evidence":{"embed_original","redraw_from_data"},"generated":{"bind_plate","alpha_object"},
                 "identity":{"embed_original"}}
        need(k in allowed and t in allowed[k],"asset treatment is not allowed for its evidence role")
        if t=="redraw_from_data":need(words(x.get("source_table")),"chart redraw must cite its fact source")
        named[x["id"]]=x
    return named

def spec(b):
    c=b.get("jee_visual_preflight")
    if c is None:
        need(b.get("jee_visual_preflight_required") is not True,"missing preflight plan")
        return None
    need(isinstance(c,dict) and c.get("scene_mode") in ("full_scene","evidence_only"),"select whether the page needs a scene")
    need(all(words(c.get(k)) for k in ("evidence_job","reading_order","handoff_type")),"name evidence job, reading order and handoff")
    need(c["handoff_type"] in ("visual_first","precision_restore"),"declared invalid handoff stage")
    regions=c.get("regions")
    need(isinstance(regions,list) and regions,"protect actual planned content in named boxes")
    used=set()
    for p in regions:
        need(isinstance(p,dict) and words(p.get("id")) and p["id"] not in used,
             "protected region IDs must be unique")
        used.add(p["id"])
        need(p.get("role") in ("title","notes","chart","table","threshold","action"),"unknown region role")
        rect(p["box"])
    if c["scene_mode"]=="full_scene":
        need(all(words(c.get(k)) for k in ("camera","natural_seam","action_object")),"name the shot, physical join and action object")
    if d:=c.get("quantitative"):
        need(isinstance(d,dict) and d.get("model") in ("comparison","movement","threshold","contribution","distribution","composition"),
             "name the evidence relationship before choosing chart")
        need(all(words(d.get(k)) for k in ("primary","highlight","scale_policy")),"chart needs primary mark, focus and scale")
    if (c.get("asset_routes_required") is True or "asset_routes" in c): route_cards(c.get("asset_routes"))
    return c
def clause(b):
    c=spec(b)
    if c is None:return ""
    out=["【构图、净区和证据预检】",
         f"证据负责：{c['evidence_job']}。阅读顺序：{c['reading_order']}。"]
    if c["scene_mode"]=="full_scene":
        out.append(f"主体动作：{c['action_object']}。镜头：{c['camera']}。实际自然过渡用「{c['natural_seam']}」，"
                   "不另盖一块亮白底、不用强光晕做拼贴。所有高对比实体边界（手、柱、带、窗框等）避开下述净区，背景在净区只留同现场的平静底面。")
    else:out.append("由图表、文字和底材组织版面，不用补一块场景插图。")
    out.append("净区在画幅内锁定，以下 x、y、宽、高均为归一化坐标，仅制作使用："+ "；".join(
        f"{p['id']} {p['role']}={p['box']}" for p in c["regions"])+"。")
    if d:=c.get("quantitative"):
        out.append(f"{d['model']}；主图用{d['primary']}；只对{d['highlight']}加强。尺度：{d['scale_policy']}。"
                   "端点直标贴近数据，避免重复大数字。一页比较不同量纲时各自保留可核参考；图标、背景与边框不承担数值。")
    if c["handoff_type"]=="precision_restore":out.append("还原时保留构图和相对体量，用源值重绘几何并去除底图残字。")
    return "\n".join(out)
def inspect(b,r):
    c=spec(b)
    if c is None:return
    w=r.get("jee_visual_regions")
    need(isinstance(w,dict),"no rendered visual region measurements")
    if (c.get("asset_routes_required") is True or "asset_routes" in c):
        a=route_cards(c.get("asset_routes"))
        need(w.get("asset_treatment_receipts")=={k:[v["sha256"],v["treatment"]] for k,v in a.items()},
             "render must use the registered assets and treatments")
    known={p["id"]:p for p in c["regions"]}
    result=w.get("observed")
    need(isinstance(result,dict) and result.keys()==known.keys(),"record every actual protected region")
    if c["scene_mode"]=="full_scene":
        s=w.get("scene_edges")
        need(isinstance(s,list) and isinstance(w.get("seam_observed"),str) and w["seam_observed"].strip(),
             "record observed scene join and scene intrusions")
        edges=[rect(x) for x in s]
    else:edges=[]
    for k,o in result.items():
        need(isinstance(o,dict),"invalid region observation")
        actual=rect(o.get("box"))
        need(inside(actual,rect(known[k]["box"])),"render escaped protected text or evidence slot: "+k)
        need(not any(cross(actual,e) for e in edges),"busy scene edge crosses protected content: "+k)
        bg=o.get("background_rgb")
        need(isinstance(bg,list) and len(bg)>=3,"use at least three rendered-background samples in the region: "+k)
        foreground=o.get("foreground_rgb")
        need(min(contrast(foreground,x) for x in bg)>=(3 if known[k]["role"]=="title" else 4.5),
             "low local contrast in protected content: "+k)
        spread=max(map(lum,bg))-min(map(lum,bg))
        need(spread<=.23,"background not quiet behind content: "+k)
    if c.get("quantitative"):
        need(w.get("label_to_mark_verified") is True and w.get("source_scale_verified") is True,
             "verify measured positions and label attachment on actual render")
    if (b.get("production_handoff") or {}).get("phase")=="derived":
        need(words(w.get("observable_new_view")) and w.get("same_framing") is False,
             "derived page lacks a new observable view")
    if c["handoff_type"]=="precision_restore":
        need(w.get("background_has_no_old_ink") is True and w.get("source_changed_and_reopened") is True,
             "precision handoff needs a clean plate and an actual saved/reopened edited copy")

