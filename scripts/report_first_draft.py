"""Render pre-approval analytical previews from authored chart data, not image-model pixels."""
import argparse
import json
from pathlib import Path
from hashlib import sha256
from engine import compile_page, resolve_image_paths
from source_plot_proof import chart_proof
from signed_bar_proof import METHOD,verify_scene
from produce import produce
from analytical_evidence import verify_chart_values

def verify_composition(page, size):
    if page.get("plot_authority")!=METHOD:
        raise ValueError("This exact preview route requires native_signed_bar_v1.")
    focus=page.get("focal_point_id")
    charts=[(i,c) for i,c in enumerate(page["components"]) if c["id"]==focus]
    if len(charts)!=1 or charts[0][1].get("type")!="chart":
        raise ValueError("Choose one measurable chart as the primary evidence.")
    idx,chart=charts[0]
    evidence = verify_chart_values(page,chart)
    x,y=chart["at"]; w=chart["spec"]["width"];h=chart["spec"]["height"]
    if w<size[0]*.45 or h<size[1]*.32 or min(x,y)<0 or x+w>size[0] or y+h>size[1]:
        raise ValueError("Make the primary evidence large enough and wholly visible.")
    scene=compile_page(page,size)
    signed=verify_scene(scene,chart)
    # In this route all decorations are composed behind the chart. No later item
    # may obscure or redraw chart marks, even if the source chart itself is exact.
    behind={c["id"] for c in page["components"][:idx+1]}
    for op in scene["ops"]:
        if op["id"].split("--",1)[0] in behind:
            continue
        if op.get("points"):
            ev=op["points"]
            lo_x,hi_x=min(p[0] for p in ev),max(p[0] for p in ev)
            lo_y,hi_y=min(p[1] for p in ev),max(p[1] for p in ev)
        elif all(k in op for k in ("x","y","w","h")):
            lo_x,lo_y=op["x"],op["y"]
            hi_x,hi_y=lo_x+op["w"],lo_y+op["h"]
        else:
            raise ValueError("Cannot determine foreground bounds.")
        if lo_x<x+w and hi_x>x and lo_y<y+h and hi_y>y:
            raise ValueError(f"Foreground covers the protected evidence area: {op['id']}.")
    return dict(signed, analytical_evidence=evidence) if evidence is not None else signed

def draft(source,out,render_office=False):
    source=Path(source).resolve();out=Path(out).resolve()
    deck=json.loads(source.read_text(encoding="utf-8-sig"))
    if len(deck["pages"])!=1 or out.exists():
        raise ValueError("Provide one analytical page and a fresh isolated output folder.")
    resolved=resolve_image_paths(deck,source.parent)
    page=resolved["pages"][0]
    scene_check=verify_composition(page,resolved["size"])
    vector, proof=chart_proof(deck,page["id"],page["focal_point_id"])
    proof["svg_path"]="source-hero.svg"
    result=produce(source,out,render_office=render_office,engineering_only=True)
    # Recheck the source actually expanded by the renderer; late design or
    # value bindings must not alter the validated chart/foreground silently.
    finalized=json.loads((out/"source.json").read_text(encoding="utf-8-sig"))
    plotted=verify_composition(finalized["pages"][0],finalized["size"])
    exact_vector, exact_proof=chart_proof(finalized,page["id"],page["focal_point_id"])
    if plotted!=scene_check or exact_vector!=vector or exact_proof["chart_sha256"]!=proof["chart_sha256"]:
        raise ValueError("Expanded production data differs from the draft proof; regenerate from the source actually plotted.")
    (out/"source-hero.svg").write_bytes(vector)
    record={"status":"mechanically_validated_draft","scope":"test_preview_not_owner_approved",
            "proof":proof,"source_sha256":sha256(source.read_bytes()).hexdigest(),
            "geometry":scene_check,"office":result.get("office",{})}
    (out/"report-draft-check.json").write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding="utf8")
    return record

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source");p.add_argument("--out",required=True)
    p.add_argument("--render-office",action="store_true")
    p.add_argument("--engineering-preview", action="store_true", help="Internal chart checkpoint only; not visual first draft")
    a=p.parse_args()
    if not a.engineering_preview:
        p.error("Use --engineering-preview for internal chart checks only; deliver whole-slide generated images first.")
    print(json.dumps(draft(a.source,a.out,a.render_office),ensure_ascii=False))


