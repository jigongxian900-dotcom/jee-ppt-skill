"""Preflight for manuscript-first, visual-anchor slide production."""
from hashlib import sha256
from l5_evidence import compact, label, need

KINDS={"establish","detail","overhead","action","profile","isolate"}

def contract(brief, deck_style=None):
    v=brief.get("production_handoff")
    if v is None:
        return ""
    need(isinstance(v,dict),"production_handoff must be an object")
    keys=("premise","finding","next_question","evidence","composition","art_job","shot_kind","shot_description")
    need(all(label(v.get(x)) for x in keys),"complete the manuscript-to-image handoff")
    copy=brief.get("on_slide",[])
    need(v["finding"] in copy,"frozen finding is not visible")
    need(v["evidence"] in copy and v["evidence"]!=v["finding"],"a separate evidence line must visibly support the finding")
    need(v["shot_kind"] in KINDS,"unknown camera role")
    need(v.get("phase") in {"anchor","derived"},"choose an anchor or an anchor-derived image")
    need(compact(v["premise"])!=compact(v["next_question"]),"page must hand over a new decision question")
    if v["phase"]=="derived":
        need(isinstance(deck_style,dict) and label(deck_style.get("master_image")) and label(deck_style.get("anchor_sha256")),
             "derived page requires a selected anchor with a recorded image digest")
        need(brief.get("shot")==v["shot_description"],"derived page shot must match the actual reference prompt")
        need(deck_style.get("anchor_shot") in KINDS and deck_style["anchor_shot"]!=v["shot_kind"],
             "change the camera role while keeping the same visual world")
    return ("【内容到画面的交接｜不上屏】用「"+v["evidence"]+"」证明已冻结的主张，不改写成新事实。"+
            "用"+v["art_job"]+"让这个证据被看见；"+v["composition"]+"。"+v["shot_description"]+
            "。物件、材质、色义和主光可延续；不沿用上一页版式或文字。引文、数字、页标题只排逐字清单。")

def verify_anchor(deck_style, files):
    if "anchor_sha256" not in deck_style:return
    need(bool(files),"selected anchor was not attached")
    need(files[0].is_file() and sha256(files[0].read_bytes()).hexdigest()==deck_style["anchor_sha256"].lower(),
         "selected anchor file changed after direction freeze")

def chapter(briefs):
    specs=[b.get("production_handoff") for b in briefs]
    if not any(x is not None for x in specs):return
    need(all(isinstance(x,dict) for x in specs),"each page needs a production handoff")
    for a,b in zip(specs,specs[1:]):
        need(compact(a["next_question"])==compact(b["premise"]),"chapter cannot move to an unrelated question")
        need(a["shot_kind"]!=b["shot_kind"],"adjacent pages must not reuse the same shot role")
