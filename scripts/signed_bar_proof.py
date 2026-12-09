"""Check one real zero axis and editable, proportional horizontal bar geometry."""
import math
from engine import finite

METHOD = "native_signed_bar_v1"

def verify_scene(scene, chart):
    spec = chart["spec"]
    if spec.get("kind") != "bar":
        raise ValueError("The signed proof requires an ordinary native horizontal bar, not a butterfly or custom chart.")
    data = spec.get("data", {})
    cats, series = data.get("categories"), data.get("series")
    if not isinstance(cats, list) or not cats or any(not isinstance(c,str) or not c.strip() for c in cats) or len(set(cats)) != len(cats):
        raise ValueError("Provide unique business category labels.")
    if not isinstance(series,list) or not series or not all(isinstance(r,dict) and isinstance(r.get("name"),str) and r["name"].strip() for r in series) or len({r["name"] for r in series}) != len(series):
        raise ValueError("Provide unique business series names.")
    vals=[s.get("values") for s in series]
    if any(not isinstance(v,list) or len(v)!=len(cats) or any(x is not None and (type(x) not in (int,float) or not finite(x)) for x in v) for v in vals):
        raise ValueError("Keep signed finite values, and use null only for missing observations.")
    axis_min, axis_max = spec.get("value_min"),spec.get("value_max")
    if any(type(q) not in (int,float) or not finite(q) for q in (axis_min,axis_max)) or not axis_min<=0<=axis_max or axis_min>=axis_max:
        raise ValueError("Fix one explicit value domain with an inclusive zero baseline.")
    prefix=chart["id"]+"--"
    ops=[o for o in scene["ops"] if o["id"].startswith(prefix)]
    by={o["id"][len(prefix):]:o for o in ops}
    if len(by)!=len(ops):
        raise ValueError("Repeated signed mark.")
    try:
        (left,bottom),(right,_) = by["x-axis"]["points"]
        (zero,top),(z0,_) = by["zero-axis"]["points"]
    except (KeyError,ValueError,TypeError):
        raise ValueError("No exact shared zero axis in the preview.")
    scale=(right-left)/(axis_max-axis_min)
    close=lambda a,b:math.isclose(a,b,abs_tol=1e-5,rel_tol=1e-10)
    if scale<=0 or not close(zero,z0) or not close(zero,left-axis_min*scale) or top>=bottom:
        raise ValueError("Misplaced shared zero axis.")
    checked=[]
    expected_bars=set()
    for si,values in enumerate(vals):
        for ci,v in enumerate(values):
            key=f"s{si}-bar{ci}"
            mark=by.get(key)
            if v is None or v==0:
                if mark is not None:
                    raise ValueError("A missing or zero observation has a false bar.")
                continue
            expected_bars.add(key)
            if not axis_min<=v<=axis_max or not mark or mark["kind"]!="rect" or not close(mark["x"],zero+min(0,v*scale)) or not close(mark["w"],abs(v)*scale):
                raise ValueError(f"Wrong sign, baseline or length: {cats[ci]} / {series[si]['name']}.")
            checked.append([cats[ci],series[si]["name"],v])
    if {k for k in by if "-bar" in k}!=expected_bars:
        raise ValueError("Extra plotted marks are not in source.")
    return {"axis_min":axis_min,"axis_max":axis_max,"shared_baseline":0,"marks":checked}

