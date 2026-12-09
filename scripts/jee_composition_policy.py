"""Jee's independently written chart-first and scene continuity brief."""
from math import isfinite

def clause(b):
    formal=b.get("visual_prompt_profile") is not None
    chart=any(b.get(x) for x in ("chart","chart_precision","l5_evidence")) or bool((b.get("visual_evidence_contract") or {}).get("corow"))
    if not (formal or chart): return ""
    out=["【主体、场景与证据的分工】",
         "先写听众必须辨认的对象、需要完成的动作、支撑判断的证据，再划出版心。"
         "让真实可辨的形体或明暗边界参与阅读分区；不要在文字旁另外拼一个可互换的背景框。"]
    if formal and (b.get("production_handoff") or {}).get("phase")=="derived":
        h=b["production_handoff"]
        out.append("母页只用于辨认同一场地、主体和设计语言；不要照排它的元素坐标。"
                   f"在本页用{h.get('shot_description','新的画面')}让新证据或新动作变得可见。"
                   "相邻页至少有一处可指认的视点、景别或动作改变。")
    if chart:
        out.append("先给主要证据划一块足够大的区域，结论贴近它；色彩固定映射到类别、时点或决策状态，不混用。"
                   "按真实最大标签、单位、端点和注释放出边界。图表与情景说明分别占位，任何轴标不能压到行动句。"
                   "已有原始证据图先保持原像素；新绘图以源值和统一量尺决定位置，再组织页面。")
        if b.get("l5_evidence") or (b.get("visual_evidence_contract") or {}).get("corow"):
            out.append("多证据页给每一组图分配独立的阅读任务，共用类别时对齐同一行；不同量纲各用自己的参考。")
        else:
            out.append("同一项比较只保留一个主要视觉，不再用重复表格占一块同等面积；原值按阅读需求直接放在对应位置。")
    return "\n".join(out)
def rect(v):
    if not isinstance(v,list) or len(v)!=4 or not all(type(n) in (int,float) and isfinite(n) for n in v):
        raise ValueError("record actual normalized [x,y,w,h] extent")
    x,y,w,h=v
    if min(x,y)<0 or min(w,h)<=0 or x+w>1.000001 or y+h>1.000001: raise ValueError("invalid extent")
    return x,y,x+w,y+h
def cross(a,b):
    return max(a[0],b[0])<min(a[2],b[2]) and max(a[1],b[1])<min(a[3],b[3])
def inspect(b,r):
    if b.get("jee_readability_required") is not True: return
    w=r.get("jee_readability")
    if not isinstance(w,dict) or not isinstance(w.get("observed_join"),str) or not w["observed_join"].strip():
        raise ValueError("review evidence must locate the layout join or justify its absence")
    if (b.get("production_handoff") or {}).get("phase")=="derived":
        if not isinstance(w.get("observable_change"),str) or not w["observable_change"].strip() or w.get("repeats_prior_arrangement") is not False:
            raise ValueError("verify the new shot or new evidence arrangement on the rendered page")
    regions=w.get("chart_boxes")
    notes=w.get("nonchart_text_boxes")
    if not isinstance(regions,list) or not isinstance(notes,list): raise ValueError("record actual figure and note regions")
    needs=any(b.get(x) for x in ("chart","chart_precision","l5_evidence")) or bool((b.get("visual_evidence_contract") or {}).get("corow"))
    if needs and not regions: raise ValueError("missing chart extent including labels and scale")
    if any(cross(rect(x),rect(y)) for x in regions for y in notes):
        raise ValueError("figure or axis overlaps separate notes on final rendering")

