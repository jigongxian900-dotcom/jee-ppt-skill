"""Separate the brand's role in a report from identity creation."""
from l5_evidence import need, label

def strings(d, keys, msg):
    need(isinstance(d,dict) and all(label(d.get(k)) for k in keys),msg)

def plan(brief):
    b=brief.get("brand_strategy")
    if b is None:
        need(brief.get("brand_strategy_required") is not True,"missing brand strategy for a brand-first brief")
        return None
    strings(b,("mode","identity_state","decision","first_read"),"state brand role, status, decision and first read")
    need(b["mode"] in {"accent","identity"} and b["identity_state"] in {"existing","proposed"},"unknown brand role or provenance")
    if b["identity_state"]=="existing":
        need(isinstance(brief.get("brand_audit"),dict),"existing identity requires linked same-market source audit")
    else:
        need(brief.get("brand_identity") is None and brief.get("brand_audit") is None,"proposed identity cannot impersonate a verified original")
    if b["mode"]=="accent":
        strings(b,("accent_job","protect"),"brand accent needs a job and an explicit protected read zone")
        need(b.get("calls_attention_to_brand") is False,"brand is not allowed to lead a working report")
        return b
    strings(b,("audience","occasion","positioning","business_basis","rejected_direction","validation"),"freeze audience, need, non-generic choice and validation")
    cues=b.get("cues")
    need(isinstance(cues,dict) and len(cues)>=2 and all(label(x) for x in cues),"at least two recognizable identity cues are required")
    for v in cues.values():
        strings(v,("form","role","basis"),"every identity cue needs visible form, meaning and provenance")
    navy=b.get("touchpoints")
    need(isinstance(navy,dict) and len(navy)>=2 and b.get("current_touchpoint") in navy and all(label(x) for x in navy),"identity must transfer across at least two named touchpoints")
    shared=set(cues)
    tasks=set()
    for t in navy.values():
        strings(t,("visual_task","adaptation"),"touchpoint must change design with a reader or user action")
        ids=t.get("uses")
        need(isinstance(ids,list) and all(isinstance(k,str) and k in cues for k in ids) and len(set(ids))==len(ids),"touchpoint must use only frozen identity cues")
        shared.intersection_update(ids)
        tasks.add(t["visual_task"].strip())
    need(len(shared)>=2 and len(tasks)>=2,"copying the same design or losing identity is not cross-touchpoint transfer")
    structure=b.get("structure_checks",{})
    need(isinstance(structure,dict) and all(label(k) for k in structure),"invalid registered product structure checks")
    for s in structure.values():
        strings(s,("component","basis"),"structure needs a named sourced component")
        need(type(s.get("count")) is int and s["count"]>=0,"visual structural count must be an exact non-negative integer")
    return b

def direction(brief):
    b=plan(brief)
    if not b:return ""
    if b["mode"]=="accent":
        return f"【品牌为汇报服务｜不上屏】先读：{b['first_read']}；品牌只用于：{b['accent_job']}；保持净区：{b['protect']}。不要做营销主视觉或让品牌色更改图例语义。"
    t=b["touchpoints"][b["current_touchpoint"]]
    cues="；".join(f"{v['form']}用于{v['role']}（{v['basis']}）" for k,v in b["cues"].items() if k in t["uses"])
    status="提案概念，画面不得暗示上市、官方身份或已验证功效" if b["identity_state"]=="proposed" else "沿用有来源的识别；标志和实物结构不得用生成替代"
    structure=b.get("structure_checks",{})
    boundary=("；从原图看得到并逐件可数："+ "，".join(f"{v['component']}恰好{v['count']}（{v['basis']}）" for v in structure.values())) if structure else ""
    return f"【品牌识别系统｜不上屏】{status}。定位：{b['positioning']}。本触点任务：{t['visual_task']}；保留线索：{cues}；变化：{t['adaptation']}。不采用：{b['rejected_direction']}。{boundary}"

def inspect(brief, review):
    b=plan(brief)
    if not b:return
    w=review.get("brand_strategy_review")
    strings(w,("first_seen","location"),"record the actual first read and its location")
    need(w["first_seen"]==b["first_read"],"brand or decoration displaced the intended first read")
    if b["mode"]=="accent":
        need(w.get("content_leads") is True and w.get("data_conflict") is False,"brand accent overwhelmed the content or conflicts with data")
        return
    need(w.get("logo_hidden_inspected") is True and w.get("no_unsupported_claim") is True,"inspect recognition without the mark and do not present imagined brand claims as evidence")
    expected=b["touchpoints"][b["current_touchpoint"]]["uses"]
    v=w.get("cue_locations")
    need(isinstance(v,dict) and set(v)==set(expected) and all(label(v[x]) for x in expected),"identify every intended visible cue on the actual image")
    structure=b.get("structure_checks",{})
    if structure:
        observed=w.get("observed_structure")
        need(isinstance(observed,dict) and set(observed)==set(structure),"inspect every frozen structural component on the actual image")
        for k,v in structure.items():
            row=observed[k]
            strings(row,("location",),"point to the actual structure")
            need(row.get("visible") is True and type(row.get("count")) is int and row["count"]==v["count"],
                 f"product structure differs or cannot be counted: {v['component']}")
