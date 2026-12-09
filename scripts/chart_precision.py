"""Quantitative proof for signed and other scale-sensitive first-draft charts."""
from l5_evidence import measured_value, need, number, label
from fractions import Fraction

def cell(v, lo, hi, n):
    x,a,b = map(lambda k: Fraction(str(k)), (v,lo,hi))
    return n*(x-a)/(b-a)


def precision_contract(brief):
    spec=brief.get("chart_precision")
    if spec is None:return None
    need(isinstance(spec,dict),"chart_precision must be an object")
    need(spec.get("policy")=="linear_marks_v1","unknown chart precision policy")
    vals=spec.get("values")
    need(isinstance(vals,dict) and len(vals)>=2 and all(label(k) and number(v) for k,v in vals.items()),"declare at least two exact marks")
    ticks=spec.get("ticks")
    need(isinstance(ticks,list) and len(ticks)>=3 and all(number(x) for x in ticks),"declare at least three value ticks")
    need(all(a<b for a,b in zip(ticks,ticks[1:])),"ticks must strictly increase")
    need(all(ticks[0]<=v<=ticks[-1] for v in vals.values()),"chart marks outside scale")
    mode=spec.get("axis_visibility","shown")
    need(mode in ("shown","hidden"),"invalid axis visibility")
    if mode=="hidden":
        anchors=spec.get("scale_anchors")
        need(isinstance(anchors,dict) and len(anchors)>=2 and all(label(k) and number(v) for k,v in anchors.items()),"hidden axis needs at least two independent, declared anchors")
        need(len(set(anchors.values()))==len(anchors) and all(ticks[0]<=v<=ticks[-1] for v in anchors.values()),"hidden anchors need distinct values within scale")
        need(all(k not in vals for k in anchors),"a mark cannot certify its own scale")
        if any(v<0 for v in vals.values()) and any(v>0 for v in vals.values()):
            need(0 in anchors.values(),"hidden signed scales must still anchor the shared zero")
    lattice=spec.get("equal_lattice")
    if lattice is not None:
        need(isinstance(lattice,dict) and mode=="hidden","equal lattice needs separately visible hidden-axis anchors")
        n,ids=lattice.get("segments"),lattice.get("anchor_ids")
        need(type(n) is int and 2<=n<=100,"equal lattice needs 2–100 equal intervals")
        need(isinstance(ids,list) and len(ids)==3 and all(label(x) and x in anchors for x in ids) and len(set(ids))==3,"declare start, interior, and end anchor IDs")
        lo,mid,hi=[anchors[x] for x in ids]
        need(lo==ticks[0] and hi==ticks[-1] and lo<mid<hi,"lattice needs full range and a separate interior witness")
        need(lo<=0<=hi and cell(0,lo,hi,n).denominator==1,"lattice needs shared zero on a cell boundary")
        need(cell(mid,lo,hi,n).denominator==1,"interior witness must be on a cell boundary")
        refs=lattice.get("thresholds",{})
        need(isinstance(refs,dict) and all(label(k) and k not in vals and k not in anchors and number(v) and lo<v<hi for k,v in refs.items()),"thresholds need unique names and interior source values")
    tol=spec.get("tolerance")
    need(number(tol) and 0<tol<=0.05*(ticks[-1]-ticks[0]),"invalid predeclared mark tolerance")
    if any(v<0 for v in vals.values()) and any(v>0 for v in vals.values()):
        need(0 in ticks,"signed comparison needs an explicit shared zero")
    return spec

def precision_direction(brief):
    spec=precision_contract(brief)
    if not spec:return ""
    ticks=spec["ticks"]
    if lattice := spec.get("equal_lattice"):
        n=lattice["segments"]
        lo,hi=ticks[0],ticks[-1]
        mid=spec["scale_anchors"][lattice["anchor_ids"][1]]
        marks="；".join(f"{k}→第{float(cell(v,lo,hi,n)):.9g}格位置" for k,v in spec["values"].items())
        refs="；".join(f"{k}→第{float(cell(v,lo,hi,n)):.9g}格位置" for k,v in lattice.get("thresholds",{}).items())
        thresholds="用可辨认的独立短线标示阈值："+refs+"。不是另画一根柱。" if refs else ""
        return (f"同尺长度证据：用起止对齐的{n}等分轨道，预留连续宽阔的绘图区。"
                f"校准轨道起点、终点（{lo}、{hi}）及第{cell(mid,lo,hi,n)}格边界的公共参照（{mid}）。"
                f"各行从第{cell(0,lo,hi,n)}格的共同零点出发；端点严格对齐：{marks}。"
                +thresholds+"用平直截面收尾；不用圆帽估算长度。无需印数轴或网格，轨道两端和中途公共参照仍须可见。"
                "格数、比例说明和内部定位名不得上屏，不得为构图而伸缩单行。")
    if spec.get("axis_visibility")=="hidden":
        return ("页面不印数轴线、常规数字刻度和网格；类别、单位、实值直标，子弹图保留有意义的目标短线和实际缺口。后台共用同一个零点、量程与比例，图上已登记的基准可用于核尺。隐轴不等于把每栏拉成不同尺度。")
    return ("定量图以唯一坐标映射决定刻度和标记位置，禁止正负两边分别拉宽。"
            f"主证据的坐标只采用同一个线性区间 {ticks[0]} 至 {ticks[-1]}，按实际等距数值画过渡刻度。"
            "正负共用零线，不靠文字标签替代形状，也不对小值设最短假柱。图例只列类别，不重复读数。")

def check_precision(brief, proof):
    spec=precision_contract(brief)
    if spec is None:return {}
    need(isinstance(proof,dict),"missing rendered chart scale measurements")
    axis_tol=spec["tolerance"]
    if spec.get("axis_visibility")=="hidden":
        pix,evidence=proof.get("anchors_px"),proof.get("anchor_evidence")
        vals=spec["scale_anchors"]
        need(isinstance(pix,dict) and set(pix)==set(vals) and all(number(x) for x in pix.values()),"missing independently measured hidden scale anchors")
        need(isinstance(evidence,dict) and set(evidence)==set(vals) and all(label(x) for x in evidence.values()),"document where each hidden-scale anchor was verified")
        ordered=sorted(vals,key=vals.__getitem__)
        pairs=[[pix[k],vals[k]] for k in ordered]
    else:
        pixels=proof.get("ticks_px")
        need(isinstance(pixels,list) and len(pixels)==len(spec["ticks"]) and all(number(x) for x in pixels),"missing registered tick pixel measurements")
        pairs=list(zip(pixels,spec["ticks"]))
    a,b=pairs[0],pairs[-1]
    need(all(abs(measured_value(a,b,x)-v)<=axis_tol for x,v in pairs),"nonlinear or shifted tick scale")
    if lattice := spec.get("equal_lattice"):
        ids=lattice["anchor_ids"]
        need(len({evidence[k].strip().casefold() for k in ids})==3,"lattice needs separate physical witnesses")
        direction=1 if b[0]>a[0] else -1
        need(all((q[0]-p[0])*direction>0 for p,q in zip(pairs,pairs[1:])),"lattice anchor order is not monotonic")
        need(abs(b[0]-a[0])*axis_tol/(b[1]-a[1])>=2,"rendered lattice is too narrow to resolve its tolerance")
        origins=proof.get("origins_px")
        need(isinstance(origins,dict) and set(origins)==set(spec["values"]) and all(number(x) for x in origins.values()),"measure every rendered bar origin")
        need(all(abs(measured_value(a,b,x))<=axis_tol for x in origins.values()),"row origin is not aligned to the shared zero")
    marks=proof.get("marks_px")
    need(isinstance(marks,dict) and set(marks)==set(spec["values"]) and all(number(x) for x in marks.values()),"measure every declared mark against one coordinate system")
    observed={k:measured_value(a,b,x) for k,x in marks.items()}
    for k,expect in spec["values"].items():
        val=observed[k]
        need(abs(val-expect)<=axis_tol and (expect==0 or val*expect>0),"mark outside tolerance or on wrong side of zero: "+k)
    if lattice := spec.get("equal_lattice"):
        thresholds=lattice.get("thresholds",{})
        if thresholds:
            measured=proof.get("thresholds_px")
            need(isinstance(measured,dict) and set(measured)==set(thresholds) and all(number(x) for x in measured.values()),"measure every threshold independently of the bars")
            for key,target in thresholds.items():
                actual=measured_value(a,b,measured[key])
                need(abs(actual-target)<=axis_tol,"threshold outside tolerance: "+key)
                for mark,v in spec["values"].items():
                    if v!=target:
                        need((v-target)*(observed[mark]-actual)>0,"bar is on wrong side of threshold: "+mark)
                    else:
                        need(abs(observed[mark]-actual)<=axis_tol,"bar at threshold does not touch the threshold: "+mark)
    return observed

def support_lattice_directions(brief):
    groups=(brief.get("design_due_diligence") or {}).get("scale_groups",{})
    return [f"{panel}（内部定位，不上屏）："+precision_direction({"chart_precision":spec})
            for panel,spec in groups.items()
            if isinstance(spec,dict) and spec.get("equal_lattice") is not None
            and spec!=brief.get("chart_precision")]
