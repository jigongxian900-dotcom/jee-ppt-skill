"""Tie a computed decision to the image evidence, including visible proof."""
import re
from decimal import ROUND_CEILING, ROUND_FLOOR
from draft_direction import decimal, require_texts
from l5_evidence import need, label, compact

def integer(v):
    need(type(v) is int and v>=0,"expected non-negative integer count")
    return v

def clean(s):
    return compact(s).replace("−","-").replace("＋","+").replace("％","%")

def atom(value):
    return format(value.normalize(),"f") if hasattr(value,"normalize") else str(value)

def visible_number(n,text):
    return re.search(r"(?<![\d.])"+re.escape(atom(n))+r"(?![\d.])",clean(text)) is not None

def contract(brief):
    d=brief.get("decision_scene")
    if d is None:
        need(brief.get("decision_scene_required") is not True,"decision scene is required before generation")
        return None
    need(isinstance(d,dict) and d.get("stage") in {"diagnose","test"},"decision scene stage must be diagnose or test")
    require_texts(d,("key","entity","panel","proof_copy","source","metric","material","physical_anchor","layout_join","read_loss"))
    need(d["proof_copy"] in brief.get("on_slide",[]) and compact(d["entity"]) in compact(d["proof_copy"]),
         "decision entity and computed proof must be frozen on the same visible line")
    l5=brief.get("l5_evidence") or {}
    panels={p["id"]:p for p in l5.get("panels",[])}
    want={"risk","scenario","process","relationship","capacity"} if d["stage"]=="test" else {"risk","attribution","baseline","relationship"}
    need(d["panel"] in panels and panels[d["panel"]]["role"] in want,"decision must point to a matching evidence panel")
    s=d.get("stats")
    need(isinstance(s,dict),"missing decision input numbers")
    n=integer(s.get("eligible"))
    rate=decimal(s.get("rate"))
    need(n>0 and 0<=rate<=1,"invalid rate or sample size")
    line=clean(d["proof_copy"])
    need(re.search(r"(?<![\d.])"+re.escape(atom(rate*100))+r"%(?![\d.])",line) is not None,"direct label must include the exact rate")
    if d["stage"]=="diagnose":
        actual=integer(s.get("actual"))
        need(actual<=n,"numerator exceeds denominator")
        gap=actual-n*rate
        need(gap<0,"selected entity must have a verified shortfall")
        need("-"+atom(abs(gap)) in line or "少"+atom(abs(gap)) in line,"direct label must distinguish the signed shortfall")
    else:
        op=s.get("operator")
        need(op in {">=",">"},"choose explicit threshold comparison")
        need((("≥" if op==">=" else ">")+atom(rate*100)+"%") in line or (op+atom(rate*100)+"%") in line,"visible threshold operator does not match")
        need(op==">=" or rate<1,"strictly exceeding 100% is impossible")
        cutoff=int((n*rate).to_integral_value(rounding=ROUND_CEILING)) if op==">=" else int((n*rate).to_integral_value(rounding=ROUND_FLOOR))+1
        need(visible_number(n,line) and visible_number(cutoff,line),"show both sample denominator and minimum integer successes")
        need(s.get("status")=="pending" and any(x in line for x in ("待验证","未执行","待复核","待观测")),"a planned test cannot read like a completed result")
    return d

def validate_pairs(briefs):
    opened={}
    for b in briefs:
        d=contract(b)
        if not d: continue
        key=d["key"]
        if d["stage"]=="diagnose":
            need(key not in opened,"duplicate decision diagnosis")
            opened[key]=d
        else:
            other=opened.pop(key,None)
            need(other and all(other[k]==d[k] for k in ("entity","metric")),"pilot must inherit the diagnosed entity and metric")
    need(not opened,"diagnosis has no follow-up test page")

def prompt(brief):
    d=contract(brief)
    if not d:return ""
    return ("【决策证据决定构图｜不上屏】先让读者找到这条已核算的原文：「"+d["proof_copy"]+
            "」。它必须直贴到对应图形，不能只藏在小字。以"+d["material"]+"的"+d["physical_anchor"]+
            "作为这个证据的实际读图入口："+d["layout_join"]+"。移除它会失去："+d["read_loss"]+
            "。不另做右侧配图块。可读数字只用逐字文案；实物纹理不承担数量比例，等值图形等长，不用色条暗示未定义的尺度。")

def check_render(brief, review):
    d=contract(brief)
    if d is None:return
    w=review.get("decision_scene_witness")
    need(isinstance(w,dict),"record observed decision proof and evidence-bearing visual")
    require_texts(w,("proof_copy","proof_location","anchor_location","reader_loss","fit_observation"))
    need(clean(w["proof_copy"])==clean(d["proof_copy"]),"visible decision label missing or changed")
    need(w.get("anchor_resolves") is True and w.get("geometry_unambiguous") is True,"visual anchor or geometry misleads the reader")
