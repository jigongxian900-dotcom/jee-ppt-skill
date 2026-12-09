"""Bind editorial evidence, numerical encoding, and the business scene."""
from math import isfinite
from l5_evidence import need, label, measured_value
from decimal import Decimal, InvalidOperation, localcontext
import re

_OPERATORS = {"+", "−", "×", "÷"}
_RELATIONS = {"=", ">", "<", "≥", "≤"}
_NUM = re.compile(r"[+−-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?\Z")

def _decimal(token):
    need(isinstance(token, str) and len(token) <= 40 and bool(_NUM.fullmatch(token)), "invalid frozen numeric glyph")
    return Decimal(token.replace(",", "").replace("−", "-"))

def _expression(block):
    e=block.get("expression")
    text_fields(e,("verbatim","unit","kind"),"freeze equation or threshold, unit, and printed line")
    need(e["kind"] in {"calculation","threshold"}, "unknown evidence expression kind")
    parts=e.get("tokens")
    need(isinstance(parts,list) and 3<=len(parts)<=19 and all(isinstance(v,str) for v in parts),"freeze ordered terms and operator glyphs")
    need(e["verbatim"] in block["copy"] and e["unit"] in e["verbatim"], "expression and unit must appear in frozen evidence")
    pattern=r"(?<![0-9.,])"+r".*?".join(re.escape(v) for v in parts)+r"(?![0-9.,])"
    need(bool(re.search(pattern,e["verbatim"])), "printed expression must show the frozen tokens in order")
    extracted=re.findall(r"[0-9][0-9,.]*|[+−×÷=<>≥≤]", e["verbatim"])
    # Strict single line: no extra operators or quantities hiding between the declared tokens.
    expected=[x for v in parts for x in re.findall(r"[0-9][0-9,.]*|[+−×÷=<>≥≤]",v)]
    need(extracted==expected, "unexpected number or operator in printed expression")
    _decimal(parts[-1])
    if e["kind"]=="threshold":
        need(len(parts)==3 and label(parts[0]) and parts[1] in _RELATIONS-{"="},"threshold must name metric then direction and limit")
        return e
    need(len(parts)>=5 and len(parts)%2==1 and parts[-2]=="=" and all(op in _OPERATORS for op in parts[1:-2:2]), "calculation needs ordered terms and one final equals sign")
    vals=[_decimal(t) for t in parts[0:-2:2]]
    try:
        with localcontext() as ctx:
            ctx.prec=64
            buckets=[]
            v=vals[0]
            sign=1
            for op,x in zip(parts[1:-2:2],vals[1:]):
                if op=="×": v*=x
                elif op=="÷": v/=x
                else:
                    buckets.append(sign*v)
                    sign=1 if op=="+" else -1
                    v=x
            raw=sum(buckets,sign*v)
            result=_decimal(parts[-1])
            quantum=Decimal(1).scaleb(result.as_tuple().exponent)
            need(raw.quantize(quantum)==result,"printed result contradicts frozen calculation")
    except (ArithmeticError,InvalidOperation) as exc:
        raise ValueError("invalid or unrepresentable frozen calculation") from exc
    return e


MODES = {"direct", "measured", "relation"}
FORM = {"bar", "waterfall", "dumbbell", "bullet", "line", "dot", "scatter", "stacked_bar", "heatmap"}

def num(v):
    return type(v) in (int, float) and isfinite(v)

def text_fields(record, keys, message):
    need(isinstance(record, dict) and all(label(record.get(k)) for k in keys),message)

def plan(brief):
    spec = brief.get("evidence_display")
    if spec is None:
        need(brief.get("evidence_display_required") is not True, "missing display plan before generation")
        return None
    text_fields(spec, ("audience_action", "nonclaim", "visual_first"), "state decision, prohibited inference and first read")
    blocks=spec.get("blocks")
    need(isinstance(blocks,list) and bool(blocks),"no evidence blocks")
    frozen=brief.get("on_slide",[])
    l5={p["id"]:p for p in (brief.get("l5_evidence") or {}).get("panels",[])}
    seen=set()
    expressions=set()
    for b in blocks:
        text_fields(b, ("id","question","copy","placement"), "incomplete evidence block")
        mode=b.get("mode")
        need(mode in MODES and b["id"] not in seen, "invalid mode or repeated evidence block")
        need(b["copy"] in frozen, "evidence must use frozen on-slide copy")
        seen.add(b["id"])
        if "expression" in b:
            _expression(b)
            expressions.add(b["id"])
        existing=l5.get(b["id"],{}).get("form")
        if mode!="measured":
            need(existing not in FORM, "direct or relation evidence conflicts with a proportional L5 form")
            need("axis" not in b and "marks" not in b, "non-measured evidence cannot quietly keep a scale")
            continue
        axis=b.get("axis")
        vals=b.get("marks")
        need(isinstance(axis,list) and len(axis)==2 and all(num(x) for x in axis) and axis[0]<axis[1],"freeze an ascending numeric scale")
        need(isinstance(vals,dict) and len(vals)>=2 and all(label(k) and num(v) and axis[0]<=v<=axis[1] for k,v in vals.items()),"freeze visible mark values")
        tol=b.get("tolerance")
        need(num(tol) and 0<tol<=.03*(axis[1]-axis[0]),"lock the proportional tolerance before generation")
        if "threshold" in b:
            need(num(b["threshold"]) and axis[0]<b["threshold"]<axis[1],"invalid reference threshold")
    required=spec.get("required_expression_ids", [])
    need(isinstance(required,list) and all(label(x) for x in required)
         and len(set(required))==len(required) and set(required)<=expressions,"missing declared critical calculation or threshold")
    need(not l5 or set(l5)==seen, "audit every L5 evidence block, not just the hero")
    need(spec["visual_first"] in seen, "first read must point to a real evidence block")
    s=spec.get("scene")
    text_fields(s, ("place","object","operation","material","light","seam","evidence_id","counterfactual","source_mode"), "missing scene logic or source")
    need(s["evidence_id"] in seen and s["source_mode"] in {"original","reconstructed","illustrative"},"scene must support a registered block and state its provenance")
    return spec

def direction(brief):
    s=plan(brief)
    if not s:return ""
    rows=["【证据呈现与实景组织｜不上屏】","先让读者看到："+s["visual_first"]+"。行动："+s["audience_action"]+"。不得暗示："+s["nonclaim"]+"。"]
    for b in s["blocks"]:
        lead="证据「"+b["copy"]+"」，放在"+b["placement"]+"。"
        mode=b["mode"]
        if mode=="direct":
            lead+="用对齐的实物签或并列字阶直标；禁止进度条、填充长度、面积、物件大小或伪刻度表达这些数。"
        elif mode=="relation":
            lead+="用有含义的对象和连接关系。允许分组或指向，不用箭头暗示未验证的同批流失或因果，不把照片厚度当数。"
        else:
            axis,ms=b["axis"],b["marks"]
            lead+=f"共同量尺 {axis[0]} 到 {axis[1]}，各标点："+ "；".join(f"{k}: {v}" for k,v in ms.items())+"。采用可测等距锚，能读出正负方向。"
        if "expression" in b:
            e=b["expression"]
            lead+="原样单独显示「"+e["verbatim"]+"」；顺序："+ " → ".join(e["tokens"])+"。不换运算符、比较方向或单位，不用对称摆放代替算式。"
        if b.get("operating_boundary") is True:
            lead+="这是行动边界，必须进主读图区，不能藏在票据、道具或脚注里。"
        rows.append(lead)
    a=s["scene"]
    rows.append("场所："+a["place"]+"；对象："+a["object"]+"；可在画面识别的动作："+a["operation"]+"；材质/光："+a["material"]+"、"+a["light"]+"。用"+a["seam"]+"把场景边界接到证据，不另贴一块照片。若拿掉会损失："+a["counterfactual"]+"。")
    if a["source_mode"]!="original":
        rows.append("本场景只用于说明关系；不冒充真实拍摄证据、不造品牌标识、屏幕数字或内部标签。")
    return "\n".join(rows)

def inspect(brief,review):
    s=plan(brief)
    if not s:return
    proof=review.get("evidence_display_review")
    need(isinstance(proof,dict) and isinstance(proof.get("blocks"),dict),"inspect the actual original and half-width first read")
    need(proof.get("first_seen")==s["visual_first"],"first read points to the wrong evidence")
    text_fields(proof.get("scene"),("object_location","operation_seen","seam_seen","loss_if_removed"),"scene review must identify actual visible object, operation and junction")
    need(proof["scene"].get("evidence_id")==s["scene"]["evidence_id"] and proof["scene"].get("supports_relation") is True,"scene does not visibly carry the promised evidence relation")
    need(proof.get("unfrozen_labels")==[],"unfrozen visible facts or production instruction leaked")
    need(set(proof["blocks"])=={b["id"] for b in s["blocks"]},"one or more evidence blocks were not inspected")
    for b in s["blocks"]:
        w=proof["blocks"][b["id"]]
        text_fields(w,("location","observed_copy"),"record actual evidence location and copy")
        if "expression" in b:
            o=w.get("observed_expression")
            text_fields(o,("location","verbatim","unit"),"missing independent readback of printed expression")
            e=b["expression"]
            need(o["verbatim"]==e["verbatim"] and o.get("tokens")==e["tokens"] and o["unit"]==e["unit"],"printed equation, direction, term order or unit changed")
        if b.get("operating_boundary") is True:
            need(w.get("main_read_area") is True and w.get("half_width_readable") is True,
                 "operating boundary missing from the readable main area")
        need(w["observed_copy"]==b["copy"],"visible evidence copy changed")
        if b["mode"]!="measured":
            need(w.get("looks_proportional") is False,"an unverified mark implies a numerical scale")
            if b["mode"]=="relation":
                need(w.get("misleading_flow") is False,"scene or connection implies unsupported flow")
            continue
        ends=w.get("axis_pixels")
        marks=w.get("mark_pixels")
        need(isinstance(ends,list) and len(ends)==2 and all(num(x) for x in ends) and ends[0]!=ends[1],"observe both physical scale anchors")
        need(isinstance(marks,dict) and set(marks)==set(b["marks"]) and all(num(p) for p in marks.values()),"measure every declared endpoint")
        a,z=tuple(zip(ends,b["axis"]))
        if "threshold" in b:
            need(num(w.get("threshold_pixel")),"measure the actual threshold position")
            th=measured_value(a,z,w["threshold_pixel"])
            need(abs(th-b["threshold"])<=b["tolerance"],"threshold is misplaced in the actual image")
        for k,v in b["marks"].items():
            got=measured_value(a,z,marks[k])
            need(abs(got-v)<=b["tolerance"],f"measured endpoint differs: {k} {got:g} vs {v:g}")
            if "threshold" in b and v!=b["threshold"]:
                need((got-th)*(v-b["threshold"])>0,f"wrong threshold side: {k}")
