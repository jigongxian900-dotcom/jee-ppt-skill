"""Semantic plan and measured quantitative review for high-density first drafts."""
import json
import math

POLICY = "l5_evidence_v1"
ROLE = {"trend", "baseline", "share", "attribution", "cohort", "risk", "scenario", "capacity", "process", "relationship"}
CHART_TASKS = {"actual_vs_target_gap": {"bullet","bar"}, "period_amount": {"bar"}, "time_path": {"line","dot"}, "two_peer_values": {"dumbbell","bar","dot"}}
FORMS = {"line", "bar", "dot", "scatter", "waterfall", "dumbbell", "heatmap", "matrix", "diagram", "stacked_bar", "bullet"}
# Claim semantics deliberately separate current composition from contribution to change.
SUPPORT = {"gap":{"baseline","capacity","risk"},"growth":{"trend","baseline","attribution"}, "driver":{"attribution","relationship"},
           "share":{"share"}, "risk":{"risk","capacity","scenario"}, "choice":{"scenario","risk","capacity"}}
OPS = {"<":lambda a,b:a<b, "<=":lambda a,b:a<=b, ">":lambda a,b:a>b, ">=":lambda a,b:a>=b}

def need(ok, msg):
    if not ok:
        raise ValueError("L5: "+msg)

def label(v):
    return isinstance(v,str) and bool(v.strip())

def number(v):
    return type(v) in (int,float) and math.isfinite(v)

def compact(v):
    return "".join(v.split()).casefold()

def shared_rows(spec, panels):
    """One physical figure can encode several readings for every subject."""
    group=spec.get("shared_rows")
    if "shared_rows" not in spec:
        return None
    need(isinstance(group,dict),"shared_rows must be a mapping")
    by_id={p["id"]:p for p in panels}
    lead=group.get("lead")
    need(label(lead) and lead in by_id and by_id[lead]["form"]!="diagram","name the quantitative lead")
    subjects=group.get("subjects")
    need(isinstance(subjects,list) and len(subjects)>=2 and all(map(label,subjects)) and
         len(set(map(compact,subjects)))==len(subjects),"need distinct subjects in reading order")
    fields=group.get("fields")
    need(isinstance(fields,dict) and len(fields)>=3 and all(map(label,fields)) and
         len(set(map(compact,fields)))==len(fields),"need distinct comparison fields")
    for name,col in fields.items():
        need(isinstance(col,dict) and label(col.get("unit")),"field needs a unit: "+name)
        values=col.get("values")
        need(isinstance(values,dict) and set(values)==set(subjects) and all(number(v) for v in values.values()),
             "readings must match subjects by name: "+name)
    focus=group.get("focus")
    need(label(focus) and focus in fields,"focus needs a visible field")
    pair=group.get("difference")
    if "difference" in group or by_id[lead].get("read_task")=="actual_vs_target_gap":
        need(isinstance(pair,list) and len(pair)==2 and all(label(k) and k in fields for k in pair)
             and len({*pair,focus})==3,"declare actual and reference fields for the difference")
        a,b=pair
        need(len({fields[k]["unit"] for k in (a,b,focus)})==1,"difference needs common units")
        x,y,d=(fields[k]["values"] for k in (a,b,focus))
        for s in subjects:
            need(math.isclose(x[s]-y[s],d[s],abs_tol=1e-9,rel_tol=1e-12),"wrong focal difference for "+s)
    return group

def check_plan(spec, screen):
    need(isinstance(spec,dict) and spec.get("policy")==POLICY,"unknown or malformed plan")
    need(isinstance(screen,list) and screen and all(label(x) for x in screen),"missing frozen on-screen copy")
    panels=spec.get("panels")
    need(isinstance(panels,list) and panels and (len(panels)>=3 or "shared_rows" in spec),"declare shared rows or distinct actual evidence")
    ids={}; fingerprints=set(); questions=set(); losses=set()
    contract=spec.get("encoding",{})
    need(isinstance(contract,dict),"encoding map must be an object")
    for dimension, mapping in contract.items():
        need(label(dimension) and isinstance(mapping,dict) and mapping and all(label(k) and label(v) for k,v in mapping.items()),"invalid deck encoding")
        need(len(set(map(compact,mapping.values())))==len(mapping),"legend keys must be distinguishable")
    for p in panels:
        need(isinstance(p,dict),"panel must be an object")
        need(all(label(p.get(k)) for k in ("id","question","loss","source","metric","basis","unit")),"panel lacks question, hide-test result or source scope")
        pid=p["id"]
        need(pid not in ids and p.get("role") in ROLE and p.get("form") in FORMS,"invalid panel id, role or form")
        need(compact(p["question"]) not in questions and compact(p["loss"]) not in losses,"repeated reader question or evidence")
        fp=tuple(compact(p[k]) for k in ("source","metric","basis"))+(p["role"],)
        need(fp not in fingerprints,"restyling the same evidence does not add density")
        if "read_task" in p:
            task=p.get("read_task")
            need(label(task) and task in CHART_TASKS and p["form"] in CHART_TASKS[task],"choose chart by reader task, not only numerical scale")
            if task=="actual_vs_target_gap" and p["form"]=="bar":
                need(p.get("direct_gap") is True,"an actual/target bar must visibly expose the gap; prefer a bullet chart")
        if p["role"]=="scenario":
            need(p["form"] in {"bar","dot","matrix","dumbbell"},"discrete scenarios must not imply a continuous trend")
        local_encoding=p.get("encoding",{})
        need(isinstance(local_encoding,dict),"panel encoding must be an object")
        for d,m in local_encoding.items():
            need(d in contract and isinstance(m,dict) and m and all(k in contract[d] and contract[d][k]==v for k,v in m.items()),"panel legend drifts from deck encoding")
        ids[pid]=p; fingerprints.add(fp); questions.add(compact(p["question"])); losses.add(compact(p["loss"]))
    shared_rows(spec,panels)
    claims=spec.get("claims")
    need(isinstance(claims,list) and claims,"declare evidence for every substantive title clause")
    for claim in claims:
        need(isinstance(claim,dict) and label(claim.get("clause")) and claim["clause"] in screen[0],"claim not an exact clause of the title")
        kind=claim.get("kind")
        need(kind in SUPPORT,"unknown assertion type")
        refs=claim.get("panels")
        need(isinstance(refs,list) and bool(refs) and all(label(k) and k in ids for k in refs),"claim must cite a panel on this page")
        need(any(ids[k]["role"] in SUPPORT[kind] for k in refs),"wrong evidence role for title claim")
    decision=spec.get("decision")
    if decision is not None:
        need(isinstance(decision,dict),"invalid decision contract")
        need(any(p["role"]=="scenario" for p in panels),"a decision needs comparable scenario evidence")
        for k in ("threshold_copy","blocked_copy","review_copy"):
            need(label(decision.get(k)) and decision[k] in screen,"required decision limit, rejection or review scope missing verbatim")
        scope=decision.get("review_scope")
        need(isinstance(scope,list) and scope and all(label(e) and e in decision["review_copy"] for e in scope),"review entities missing from frozen action")
        need(not any(w in decision["review_copy"] for w in ("任一线路","全网","所有线路")) or any(w in scope for w in ("任一线路","全网","所有线路")),"closed review scope widened")
        op=decision.get("operator")
        need(op in OPS and number(decision.get("limit")) and number(decision.get("blocked_value")),"invalid threshold and excluded scenario reading")
        need(not OPS[op](decision["blocked_value"],decision["limit"]),"the supposedly blocked scenario actually passes the threshold")
    return panels

def compile_l5(brief):
    spec=brief.get("l5_evidence")
    if spec is None:
        need(brief.get("density_level")!="L5","formal L5 must declare a page evidence plan")
        return ""
    panels=check_plan(spec,brief.get("on_slide"))
    rows=["【L5证据与读图合同】只画本页真正回答不同问题的图；素材、图标、数值卡不计证据。"]
    if group:=spec.get("shared_rows"):
        lead=group["lead"]
        fields=group["fields"]
        focus=group["focus"]
        rows.append(f"以「{focus}」组织主图 {lead}。对象只排一次，同一行读完相关数值与例外。"
                    "让题字、主图与结论顺着这组差异展开。场景退到读数之外，空白留给比较。")
        if pair:=group.get("difference"):
            rows.append(f"主图的差额按「{pair[0]}」减「{pair[1]}」计算，正负共用零线。")
        rows.append("共行顺序（仅排版）："+"、".join(group["subjects"])+"。"
                    "字段与单位："+"，".join(f"{k}（{col['unit']}）" for k,col in fields.items())+"。")
    for p in panels:
        rows.append(f"{p['id']}｜{p['form']}｜{p['question']}｜单位：{p['unit']}；口径：{p['basis']}。遮住即失去：{p['loss']}。")
    rows.extend(f"标题「{c['clause']}」只由本页 {'、'.join(c['panels'])} 证明。" for c in spec["claims"])
    for d,m in spec.get("encoding",{}).items():
        rows.append(f"{d} 固定区分："+ "；".join(f"{k}={v}" for k,v in m.items())+"。图例与实际点形必须一致。")
    if decision:=spec.get("decision"):
        rows.append("离散方案用共享顺序对齐；统一度量用同尺度，不用折线串联三案。保留禁止或未通过的方案、触发条件与复核范围，不扩写责任主体。")
    return "\n".join(rows)

def measured_value(anchor_a,anchor_b,mark):
    """Map measured screen coordinates to a linear value, including descending pixel axes."""
    pa,va=anchor_a; pb,vb=anchor_b
    need(all(number(x) for x in (pa,va,pb,vb,mark)) and pa!=pb and va!=vb,"bad axis anchors")
    return va+(vb-va)*(mark-pa)/(pb-pa)

def review_measurement(check):
    """Fail a claim-relevant boundary crossing even if globally 'within 5% of axis'."""
    got=measured_value(check["axis_a"],check["axis_b"],check["mark"])
    expected=check["expected"]; tolerance=check["tolerance"]
    need(number(expected) and number(tolerance) and tolerance>0,"invalid predeclared measurement tolerance")
    if abs(got-expected)>tolerance:
        return False,got
    if "boundary" in check:
        b=check["boundary"]; op=check.get("operator","<=")
        need(number(b) and op in OPS,"invalid decision boundary")
        if OPS[op](got,b)!=OPS[op](expected,b):
            return False,got
    return True,got
