"""Pre-production decisions: link the argument and embed visual cues in evidence."""
from decimal import Decimal, InvalidOperation
from l5_evidence import compact, label, need

def require_texts(spec, keys):
    for key in keys:
        need(label(spec.get(key)), "draft direction requires " + key)

def decimal(value):
    need(type(value) in (int, str), "use an exact decimal string or integer")
    try:
        value = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError("invalid exact decimal") from exc
    need(value.is_finite(), "non-finite source or benchmark")
    return value

def analyze(brief):
    spec = brief.get("analytical_direction")
    if spec is None:
        return ""
    need(isinstance(spec,dict), "analytical_direction must be an object")
    require_texts(spec, ("audience_decision","incoming_question","finding","outgoing_question","alternative","decision_impact"))
    need(spec["finding"] in brief.get("on_slide",[]), "analytical finding must be frozen on screen")
    need(compact(spec["incoming_question"]) != compact(spec["outgoing_question"]), "a page must move the argument forward")
    ids = {p["id"] for p in (brief.get("l5_evidence") or {}).get("panels",[])}
    proof = spec.get("proof")
    need(isinstance(proof,list) and all(label(x) and x in ids for x in proof) and len(set(proof)) >= 2,
         "bind distinct panels to the analytical finding")
    case = spec.get("contribution")
    if case is not None:
        need(isinstance(case,dict) and case.get("kind") in {"baseline_delta","benchmark_residual"}, "name the exact contribution question")
        require_texts(case, ("period","scope","unit"))
        rows = case.get("rows")
        need(isinstance(rows,list) and len(rows)>=2 and all(isinstance(x,dict) and label(x.get("entity")) for x in rows), "contribution needs source rows")
        need(len({compact(x["entity"]) for x in rows})==len(rows),"contribution repeats an entity")
        kind=case["kind"]
        if kind=="benchmark_residual":
            rate=decimal(case.get("rate"))
            need(0<=rate<=1,"benchmark must be a fraction")
        for row in rows:
            actual=decimal(row.get("actual"))
            if kind=="baseline_delta":
                value=actual-decimal(row.get("prior"))
            else:
                base=decimal(row.get("population"))
                need(0<=actual<=base and base>0,"invalid numerator or denominator")
                value=actual-base*rate
            need(value==decimal(row.get("result")), "contribution sign or amount is inconsistent: "+row["entity"])
        need(sum(decimal(x["result"]) for x in rows)==decimal(case.get("total")), "contribution does not reconcile")
    return ("【版面上的论证次序｜不上屏】先回应："+spec["incoming_question"]+
            "。让首要证据给出已冻结的判断，再让对照回答："+spec["alternative"]+
            "。最后在证据旁体现它如何改变决策："+spec["decision_impact"]+
            "。给下一页留下的问题："+spec["outgoing_question"]+"。不新增文案、结论或数字。")

def validate_sequence(briefs):
    directions=[b.get("analytical_direction") for b in briefs]
    for left,right in zip(directions,directions[1:]):
        if left is not None and right is not None:
            need(compact(left["outgoing_question"])==compact(right["incoming_question"]),
                 "next page does not answer the previous page's open question")

def visual(brief):
    spec=brief.get("visual_grammar")
    if spec is None:
        return ""
    need(isinstance(spec,dict),"visual_grammar must be an object")
    require_texts(spec,("surface","ink","accent","light","material","scene_join","page_variation"))
    mode=spec.get("icon_mode")
    need(mode in {"embedded","none"},"choose embedded cues or an explicit no-icon route")
    rows=spec.get("icons",[])
    need(isinstance(rows,list),"icons must be a list")
    if mode=="none":
        need(not rows and label(spec.get("no_icon_reason")),"no-icon route needs a reason and no cues")
    else:
        need(1<=len(rows)<=5,"use only purposeful visual cues")
    roles={"identity","step","status","chart_symbol"}
    placements={"on_object","at_step","at_label","data_anchor"}
    seen=set()
    for row in rows:
        need(isinstance(row,dict),"invalid icon")
        require_texts(row,("meaning","form","anchor","loss"))
        need(row.get("role") in roles and row.get("placement") in placements,"icons must be embedded at an evidence anchor")
        need((row["role"]=="chart_symbol")== (row["placement"]=="data_anchor"),"only chart symbols occupy quantitative anchors")
        key=compact(row["meaning"])
        need(key not in seen,"one meaning must not be illustrated twice")
        seen.add(key)
    cues="；".join(f'{r["meaning"]}用{r["form"]}，贴住{r["anchor"]}' for r in rows)
    return ("【整页视觉语言｜不上屏】底材："+spec["surface"]+"；墨色："+spec["ink"]+"；强调："+spec["accent"]+
            "。材质："+spec["material"]+"；光线："+spec["light"]+"。场景如何与内容接上："+spec["scene_join"]+
            "。本页相对前页："+spec["page_variation"]+"。"+
            ("图标只承担既定识别或读数："+cues+"。统一轮廓和重量，图点按锚点读数，不加独立图标卡。" if cues else
             "不额外画图标："+spec["no_icon_reason"]+"。"))
