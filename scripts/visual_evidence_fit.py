"""Keep visual subject selection, visible facts and full-page plot evidence auditable."""
from l5_evidence import label, need
from chart_precision import precision_contract,check_precision
from waterfall_geometry import POLICY as WATERFALL_POLICY, waterfall_contract, check_waterfall
from math import isfinite
from report_visual_register import visual_mode, register

def design_contract(brief):
    spec=brief.get("design_due_diligence")
    if spec is None:return None
    need(isinstance(spec,dict) and spec.get("policy")=="visual_evidence_fit_v1","bad visual selection contract")
    opts=spec.get("visual_options")
    need(isinstance(opts,list) and len(opts)>=2,"compare at least two visual carriers before choosing")
    choices={}
    for o in opts:
        need(isinstance(o,dict) and all(label(o.get(f)) for f in ("id","subject","crop","benefit","provenance")),"visual option lacks visible clue, crop, or source")
        need(o["id"] not in choices,"duplicate visual candidate")
        need(o.get("role") in {"atmosphere","documentary","diagram","none"},"unknown role for visual carrier")
        need(not (o.get("role")=="documentary" and o["provenance"] not in {"user_asset","verified_asset"}),"generated scenes are not documentary evidence")
        choices[o["id"]]=o
    need(len({(x["subject"].strip().casefold(),x["crop"].strip().casefold()) for x in opts})==len(opts),"visual options must differ beyond naming")
    chosen=spec.get("selected")
    need(label(chosen) and chosen in choices and label(spec.get("tradeoff")),"record a concrete selection and tradeoff")
    if register(brief)=="operating_report" and visual_mode(brief)=="theme_edge":
        need(choices[chosen]["role"] != "none","theme edge cannot be an empty deck")
        need(choices[chosen].get("layout_fit")=="clear_of_evidence","chosen topic crop conflicts with evidence")
    l5=brief.get("l5_evidence") or {}
    ids={p["id"] for p in l5.get("panels",[])} if l5 else set()
    lead=spec.get("lead_panel")
    supports=spec.get("support_panels")
    if ids:
        need(label(lead) and lead in ids and isinstance(supports,list) and all(label(x) for x in supports),"select the primary evidence on this page")
        if "shared_rows" in l5:
            need(isinstance(l5["shared_rows"],dict) and lead==l5["shared_rows"].get("lead"),"shared rows disagree with the selected lead")
        need(lead not in supports and set(supports)==ids-{lead} and len(supports)==len(ids)-1,"all remaining evidence must have a unique supporting role")
    required=spec.get("required_copy",[])
    need(isinstance(required,list) and all(label(x) and x in brief.get("on_slide",[]) for x in required),"keep crucial scope and actions in exact visible copy")
    probes=spec.get("scale_groups",{})
    need(isinstance(probes,dict),"scale_groups must key plot evidence by ID")
    if ids:
        need(set(probes)==ids,"declare measurement or explicit non-quantitative exception for every panel")
    for k,v in probes.items():
        if isinstance(v,dict) and v.get("not_quantitative") is True:
            panel=next((p for p in l5.get("panels",[]) if p["id"]==k),{})
            need(panel.get("form")=="diagram" and panel.get("role") in {"process","relationship"} and label(v.get("reason")),"quantitative evidence may not opt out of plot measurement")
        elif isinstance(v,dict) and v.get("policy")==WATERFALL_POLICY:
            waterfall_contract({**brief,"waterfall_geometry":v})
        else:
            need(precision_contract({"chart_precision":v}) is not None,"missing quantitative scale for a panel")
    return spec,choices[chosen]

def compact_layout_direction(brief):
    got=design_contract(brief)
    if not got:return ""
    spec,chosen=got
    # Never reproduce rejected alternatives, process metadata, or the score on screen.
    return (
        "这是一张真实可开会的经营正文。画到成稿，不是海报或样机。"
        "先给主图留一块连续的读数区。让题字或实物的一处边缘引向关键差别，动作贴近触发它的读数。"
        "仅画冻结的上屏文案，现场气氛不冒充业务事实。边缘素材不盖坐标、数值、轴或小字。"
        f"选择的题材线索：{chosen['subject']}。具体取景：{chosen['crop']}。"
        f"画面作用：{chosen['benefit']}。"
    )

def check_page_geometry(brief, proofs):
    got=design_contract(brief)
    if not got:return {}
    groups=got[0].get("scale_groups",{})
    measured={k:v for k,v in groups.items() if v.get("not_quantitative") is not True}
    if not measured:return {}
    need(isinstance(proofs,dict) and set(proofs)==set(measured),"include measurements for every quantitative plot, including supporting plots")
    return {k:(check_waterfall({**brief,"waterfall_geometry":v},proofs[k]) if v.get("policy")==WATERFALL_POLICY
               else check_precision({"chart_precision":v},proofs[k])) for k,v in measured.items()}
