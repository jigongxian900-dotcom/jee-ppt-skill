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

RELATIONS = {
    "comparison": "让同一对象的读数沿比较轴相遇。共用类别锚点，将差额放在两端之间或行尾。条长从零量起。",
    "movement": "让时间贯穿画幅。沿时间轴保持真实间距，在转折处贴上对应时间和原值。缺测处断开。",
    "threshold": "用贯穿可比对象的基准线组织画面。把门槛与单位写在线旁，恰好压线的对象按原判定条件处理。",
    "contribution": "让总量的起点和终点统领画幅。各项沿同一数轴展开，正负方向明确，抵消项也保留。",
    "distribution": "让频数或密度轮廓成为主形，标明区间和分组规则。尾部与最密处都留读值空间。",
    "composition": "先看清整体及分母，再沿共同基线比较重点部分。分组完整且互斥时才拼成整体。",
}

LAYOUT_FAMILIES = {
    'hero_statement': '主图和一句主张',
    'detail_read': '特写与就近标注',
    'scene_sequence': '动作或镜头顺序',
    'comparison_grid': '同尺比较',
    'evidence_map': '数据、关系或证据展开',
    'decision_surface': '决定与下一步',
    'reader_reference': '自读查证',
}


def signature(c):
    if 'visual_signature' not in c:
        return None
    v = c['visual_signature']
    need(isinstance(v, dict), 'visual_signature must be an object')
    need(all(words(v.get(k)) for k in ('id', 'invariant', 'appearance', 'visual_job')),
         'Give the invariant, how this page expresses it and what that expression does')
    need(v.get('layout_family') in LAYOUT_FAMILIES, 'name the page layout family by its reading task')
    if 'comparison_repeat' in v:
        r = v['comparison_repeat']
        need(isinstance(r, dict) and set(r) == {'group', 'shared_feature'}
             and all(words(x) for x in r.values()),
             'Repeat requires a named comparison group and specific common scale or original grid')
    return v


def check_signatures(briefs):
    values = [signature(b.get('jee_visual_preflight') or {}) for b in briefs]
    if not any(values):
        return False
    need(all(values), 'Carry the same declared visual signature across the complete series')
    need(len({(v['id'].strip(), v['invariant'].strip()) for v in values}) == 1,
         'The series changed its locked visual invariant')
    for prev, cur in zip(values, values[1:]):
        if prev['layout_family'] != cur['layout_family']:
            continue
        repeated = prev.get('comparison_repeat')
        need(prev['layout_family'] != 'hero_statement' and repeated and repeated == cur.get('comparison_repeat'),
             'Adjacent pages reused the same layout family without a matched same-layout comparison justification')
    return True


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
        need(isinstance(d,dict) and isinstance(d.get("model"), str) and d["model"] in RELATIONS,
             "name the evidence relationship before choosing chart")
        need(all(words(d.get(k)) for k in ("primary","highlight","scale_policy")),"chart needs primary mark, focus and scale")
    if (c.get("asset_routes_required") is True or "asset_routes" in c): route_cards(c.get("asset_routes"))
    signature(c)
    return c
def clause(b):
    c=spec(b)
    if c is None:return ""
    out=["【构图、净区和证据预检】", "画面要讲清：" + c['evidence_job'].strip()]
    if c['reading_order'].strip() != b.get("reading"):
        out.append("阅读顺序：" + c['reading_order'].strip())
    if c["scene_mode"]=="full_scene":
        out.append(f"主体动作：{c['action_object']}。镜头：{c['camera']}。"
                   f"让「{c['natural_seam']}」把现场和读数连在一起。轮廓在文字前收住，留出同一材质的安静底面。")
    else:out.append("由图表、字形和留白组织整页。")
    out.append("净区在画幅内锁定，以下 x、y、宽、高均为归一化坐标，仅制作使用："+ "；".join(
        f"{p['id']} {p['role']}={p['box']}" for p in c["regions"])+"。")
    if d:=c.get("quantitative"):
        out.extend([RELATIONS[d["model"]], "主图：" + d['primary'],
                    "突出：" + d['highlight'], "尺度：" + d['scale_policy'],
                    "把对象名和读数贴在相应图形旁，沿比较方向留白。各量纲独立定尺。"
                    "若有插画，只借它组织视线，数量和长短由数据图形表达。"])
    roles={r["role"] for r in c["regions"]}
    if "table" in roles:
        out.append("把能改变判断的那一行当视觉中心。让读者沿行查依据、沿列比差异。"
                   "列宽按最长表头和带符号读数确定，数值按小数点或末位对齐，表头与数据共轴。"
                   "留出合计与个别对象的层次，让例外即使在缩小时也能认出。")
    if c.get("quantitative") or roles & {"table","chart"} or b.get("reading_mode")=="report":
        out.append("用主图的走向安排题字与空白。沿图就近读出比较对象、范围和例外。"
                   "拥挤时先收小陪衬，保留正负号、单位和完整标签。")
    if c["scene_mode"]=="full_scene" and not c.get("quantitative"):
        out.append("让主体动作直接表现这页的变化。把辨识度留给动作发生的细节。")
    if c.get("quantitative") or any(ch.isdigit() for line in b.get("on_slide",[]) for ch in line):
        out.append("有读数时，数字与紧随的单位作为一组同排。按字形边缘留小空隙，显著小于到下一组的留白。"
                   "缩小单位字号时仍贴合数字，避免单位单独换行或漂到旁边。")
    if roles & {"action","threshold"} or any(
            token in line for line in b.get("on_slide", []) for token in ("达到","达标","才","若","否则","至少","超过")):
        out.append("条件与行动连读，多个门槛同级近排，保留且或关系。用字重和行距让条件与背景说明分层。")
    if v := signature(c):
        out.append(f"沿用整套可识别的设计特征「{v['invariant']}」，"
                   f"本页让它表现为「{v['appearance']}」，实际负责「{v['visual_job']}」。"
                   f"这页按「{LAYOUT_FAMILIES[v['layout_family']]}」组织读序。让本页关系决定主体轮廓、位置或连接。把关键标注落在变化处，遮住结论仍能读出关系。")
    if c["handoff_type"]=="precision_restore":out.append("还原时保留构图和相对体量，用源值重绘几何并去除底图残字。")
    return "\n".join(out)


def sequence_clause(briefs, current):
    """Use narrative order even when a middle page was generated as the visual anchor."""
    need(len(briefs) >= 2, "Provide the complete sequence in reading order")
    check_signatures(briefs)
    ids, claims, shots, identities = [], [], [], []
    for b in briefs:
        c = spec(b)
        need(c and b.get("visual_route") == "whole_slide_v1", "Every page needs whole-slide preflight")
        sid = b.get("id") or b.get("page_id")
        need(words(sid) and sid not in ids, "Use distinct slide IDs in sequence")
        ids.append(sid)
        claim = b.get("takeaway")
        need(words(claim) and claim.strip() not in claims, "Give every page a distinct takeaway")
        claims.append(claim.strip())
        composition = b.get("visual_composition") or {}
        need(words(composition.get("focal_point")), "Locate the visual focus on every page")
        shot = (c.get("camera", ""), c.get("action_object", ""), composition.get("alignment"),
                composition.get("layers"), tuple((r["role"], tuple(r["box"])) for r in c["regions"]))
        if shots and shot == shots[-1]:
            need(words(c.get("repeat_for_comparison")),
                 f"{sid}: adjacent pages repeat a composition without a comparison reason")
        shots.append(shot)
        identities.append(c.get("series_identity") or b.get("style"))
    need(all(words(v) for v in identities) and len(set(identities)) == 1,
         "Keep a shared style or set the same series_identity for every shot")
    sid = current.get("id") or current.get("page_id")
    need(sid in ids and briefs[ids.index(sid)] == current, "Sequence changed the current page")
    index = ids.index(sid)
    c = spec(current)
    prior = briefs[index - 1]["jee_visual_preflight"] if index else None
    lead = ("从开场直接建立核心判断。" if not prior else
            "延续上一景的观察对象与视觉身份。" +
            ("保留相同构图便于对照，依据是" + c["repeat_for_comparison"] + "。"
             if shots[index] == shots[index - 1] else
             f"从「{prior.get('camera') or '证据全貌'}」转到「{c.get('camera') or '证据细读'}」，改变观察距离或证据组织。"))
    identity = "共用的主体和排印特征为" + c["series_identity"] + "。" if c.get("series_identity") else ""
    return ("【连续构图指引，说明不上屏】\n" + identity + lead +
            "同一对象保持外形、比例和材质。沿用字阶、光向及强调色含义。"
            "只突出「" + current["visual_composition"]["focal_point"] + "」。" +
            ("让读数与实际动作接续。承接关系靠画面表达，不另写串场问句。" if index + 1 < len(ids) else
             "最后把判断、必要条件和下一步放在同一视线内。"))


def compare_directions(a, b):
    """Reject a color-only variant before spending another generation."""
    for key in ("on_slide", "takeaway", "aspect", "reading_mode", "chart", "chart_precision"):
        need(a.get(key) == b.get(key), "Two directions must use identical content and measurements")
    first, second = spec(a), spec(b)
    need(first and second and first.get("quantitative") == second.get("quantitative"),
         "Two directions require the same evidence relationship")
    def composition(page, plan):
        art = page.get("visual_composition") or {}
        return (art.get("focal_point"), plan.get("camera"), art.get("alignment"),
                [(r["role"], r["box"]) for r in plan["regions"]])
    need(composition(a, first) != composition(b, second),
         "Color-only alternative: change focus, shot, alignment or evidence placement")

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
    if v := signature(c):
        actual = w.get("visual_signature")
        need(isinstance(actual, dict) and actual.get("id") == v["id"]
             and actual.get("layout_family") == v["layout_family"]
             and words(actual.get("observed_feature")) and words(actual.get("observed_reading")),
             "Record the observed invariant and changed layout on the actual rendering")
        rect(actual.get("anchor_box"))
    if c["handoff_type"]=="precision_restore":
        need(w.get("background_has_no_old_ink") is True and w.get("source_changed_and_reopened") is True,
             "precision handoff needs a clean plate and an actual saved/reopened edited copy")
