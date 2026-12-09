"""Source-decimal waterfall topology and independent, actual-image geometry proof."""
from fractions import Fraction
from decimal import Decimal, localcontext
import unicodedata
from l5_evidence import label, measured_value, need, number

POLICY="waterfall_steps_v1"

def exact(x):
    need(number(x),"waterfall source values must be finite numbers")
    return Fraction(str(x))

def waterfall_contract(brief):
    spec=brief.get("waterfall_geometry")
    if spec is None:return None
    need(isinstance(spec,dict) and spec.get("policy")==POLICY,"invalid waterfall geometry policy")
    need(label(spec.get("source_ref")) and label(spec.get("unit")),"freeze source provenance and a shared unit")
    initial,steps,final=spec.get("initial"),spec.get("steps"),spec.get("final")
    need(isinstance(steps,list) and steps,"freeze ordered signed source movements")
    parts=[initial,*steps,final]; ids=set()
    for row in parts:
        need(isinstance(row,dict) and label(row.get("id")) and label(row.get("label")),"source row needs ID and visible label")
        need(row["id"] not in ids,"duplicate waterfall row")
        ids.add(row["id"])
    v=exact(initial.get("value"))
    topology=[(initial["id"],Fraction(0),v)]
    for row in steps:
        next_value=v+exact(row.get("delta"))
        topology.append((row["id"],v,next_value))
        v=next_value
    need(v==exact(final.get("value")),"source waterfall does not close exactly; do not invent an adjustment")
    topology.append((final["id"],Fraction(0),v))
    anchors=spec.get("scale_anchors")
    need(isinstance(anchors,dict) and len(anchors)==3 and all(label(k) and k not in ids for k in anchors),"declare three independent scale anchors, not bar endpoints")
    av=sorted(map(exact,anchors.values()))
    need(av[0]<av[1]<av[2] and av[0]<=min(x for _,a,b in topology for x in (a,b))
         and max(x for _,a,b in topology for x in (a,b))<=av[2],"independent scale must cover all cumulative states and zero")
    span,small=spec.get("planned_plot_px"),spec.get("min_step_px",6)
    need(number(span) and 0<span<=4096 and number(small) and 4<=small<=24,"freeze a plausible data-axis pixel budget and minimum step")
    tol,rel=spec.get("position_tolerance"),spec.get("relative_delta_tolerance",0.25)
    need(number(tol) and 0<tol<=0.05*float(av[-1]-av[0]) and number(rel) and 0<rel<=.25,"freeze common scale and tighter per-delta tolerance")
    mode=spec.get("mode")
    need(mode in ("proportional","direct_labels"),"declare waterfall encoding before generation")
    need(spec.get("orientation","vertical") in ("vertical","horizontal"),"invalid waterfall orientation")
    nonzero=[abs(b-a) for _,a,b in topology[1:-1] if a!=b]
    smallest=float(min(nonzero))*span/float(av[-1]-av[0]) if nonzero else 0
    if mode=="proportional":
        need(smallest>=small,"planned smallest step is below resolution; use explicit direct_labels or enlarge the plot before generation")
    else:
        need(smallest<small and label(spec.get("fallback_reason")),"direct labels require a declared unresolved scale budget and reason")
        screen=brief.get("on_slide",[])
        for j,(row,(_,a,b)) in enumerate(zip(parts,topology)):
            copy=row.get("exact_copy")
            need(label(copy) and copy in screen,"freeze exact visible copy for every direct-labeled operand and total")
            total=j in (0,len(parts)-1)
            value=b if total else b-a
            amount=("+" if not total and value>0 else "")+_num(value)+spec["unit"]
            want, seen=_norm_copy(amount),_norm_copy(copy)
            need(_norm_copy(row["label"]) in seen and _contains_amount(seen,want),"frozen direct label must show the exact source label and signed amount")
    return spec,topology

def _num(x):
    if x.denominator==1:return str(int(x))
    with localcontext() as context:
        context.prec=len(str(abs(x.numerator)))+len(str(x.denominator))+2
        return format(Decimal(x.numerator)/Decimal(x.denominator),"f").rstrip("0").rstrip(".")


def _norm_copy(s):
    return "".join(unicodedata.normalize("NFKC",s).replace("−","-").split())


def _contains_amount(copy, amount):
    for i in range(len(copy)):
        if copy.startswith(amount,i) and (not i or copy[i-1] not in "0123456789+-."):
            return True
    return False

def waterfall_direction(brief):
    frozen=waterfall_contract(brief)
    if not frozen:return ""
    spec,topology=frozen
    rows=[spec["initial"],*spec["steps"],spec["final"]]
    strs=[]
    for i,(row,(_,a,b)) in enumerate(zip(rows,topology)):
        if i in (0,len(rows)-1):strs.append(f"{row['label']} {_num(b)}{spec['unit']}")
        else:
            d=b-a; sign="+" if d>0 else ""
            strs.append(f"{row['label']} {sign}{_num(d)}{spec['unit']}（累计从{_num(a)}到{_num(b)}）")
    detail="；".join(strs)+"。"
    if spec["mode"]=="direct_labels":
        return ("这组变化在本页画幅不能从长度可靠读出。整页生图仍保留该证据，但只用同字阶文本直标与等权关系标记，按冻结顺序展示期初、带符号变动、期末；不画柱、台阶、斜率或任何暗示比例的距离。"
                "照录冻结上屏文案，不显示内部累计校验串。内部算术："+detail)
    orient="向上递增、步骤从左至右排列" if spec.get("orientation","vertical")=="vertical" else "向右递增、步骤从上至下排列"
    witness="、".join(_num(v) for v in sorted(map(exact,spec["scale_anchors"].values())))
    return ("瀑布图先按冻结来源锁定起点、带符号变动、终点；"+orient+"。全部步骤及合计共用单一线性比例，独立尺度参照须可分别定位（"+witness+"）。"
            "始末总柱从同一零点开始；每一步从前一步累计终点起画，负项回落、正项上升，零项只用真实零变动标记，不设最短假柱。"
            "小变动必须按比例，不为可见而加高，切忌把变动误画为累计总量。这里的累计坐标只用于构图，不转印成第二套数字。"+detail)

def check_waterfall(brief,proof):
    frozen=waterfall_contract(brief)
    if not frozen:return {}
    spec,topology=frozen
    need(isinstance(proof,dict) and proof.get("encoding")==spec["mode"],"missing or inconsistent rendered waterfall encoding")
    rows=proof.get("rows")
    need(isinstance(rows,list) and all(isinstance(r,dict) for r in rows)
         and [r.get("id") for r in rows]==[i for i,_,_ in topology],"measure the actual ordered waterfall rows")
    if spec["mode"]=="direct_labels":
        need(proof.get("proportional_marks_present") is False
             and label(proof.get("non_proportional_evidence")),"direct labels must not use distance or length to imply magnitude")
        expected=[spec["initial"],*spec["steps"],spec["final"]]
        need(all(a.get("exact_copy")==b["exact_copy"] and label(a.get("location")) for a,b in zip(rows,expected)),"direct-labeled source operand or total missing or changed")
        return {"encoding":"direct_labels","rows":len(rows)}
    ap,ae=proof.get("anchors_px"),proof.get("anchor_evidence")
    av=spec["scale_anchors"];keys=set(av)
    need(isinstance(ap,dict) and set(ap)==keys and all(number(x) and x>=0 for x in ap.values())
         and isinstance(ae,dict) and set(ae)==keys and all(label(x) for x in ae.values())
         and len({x.strip().casefold() for x in ae.values()})==3,"measure three separately visible scale references")
    order=sorted(av,key=av.__getitem__); seq=[(ap[k],av[k]) for k in order]
    lo,mid,hi=seq; direction=-1 if spec.get("orientation","vertical")=="vertical" else 1
    need(all((b[0]-a[0])*direction>0 for a,b in zip(seq,seq[1:])),"shared scale orientation or order wrong")
    tol=spec["position_tolerance"]
    ppv=abs(hi[0]-lo[0])/(hi[1]-lo[1])
    need(abs(measured_value(lo,hi,mid[0])-mid[1])<=tol and tol*ppv>=1,"shifted or unreadably small scale")
    need(all(number(row.get("along_px")) and row["along_px"]>=0 for row in rows)
         and all(b["along_px"]>a["along_px"] for a,b in zip(rows,rows[1:])),"visible step order must agree with source order")
    ret={}; last=None
    for j,(row,(ident,a,b)) in enumerate(zip(rows,topology)):
        start,end=row.get("start_px"),row.get("end_px")
        need(number(start) and number(end) and start>=0 and end>=0,"measure each cumulative start and end")
        u,v=(measured_value(lo,hi,z) for z in (start,end))
        da,db,d=float(a),float(b),float(b-a)
        need(abs(u-da)<=tol and abs(v-db)<=tol,"cumulative endpoint or total outside tolerance: "+ident)
        if 0<j<len(rows)-1:
            need(abs(u-last)<=tol,"step does not continue previous cumulative end: "+ident)
            if d:
                need(abs(d)*ppv>=spec.get("min_step_px",6) and abs(end-start)>=spec.get("min_step_px",6),"step is not independently distinguishable: "+ident)
                need((v-u)*d>0,"rise/fall reverses source movement: "+ident)
                need(abs((v-u)-d)<=min(tol,abs(d)*spec.get("relative_delta_tolerance",.25)),"step magnitude outside per-delta tolerance: "+ident)
            else:
                need(abs(end-start)<=1,"zero movement must not become a nonzero step: "+ident)
        if j==len(rows)-1:
            need(abs(v-last)<=tol,"ending total does not close the rendered series")
        ret[ident]=(u,v)
        last=v
    return ret
