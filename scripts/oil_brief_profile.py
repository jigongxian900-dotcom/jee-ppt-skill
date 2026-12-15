"""Oil-style six-part production prompt, retaining Jee's evidence gates."""
from hashlib import sha256
from pathlib import Path
import json
import re

POLICY = "oil_method_v2"
LEGACY_POLICY = "oil_method_v1"
SUPPORTED = (LEGACY_POLICY,POLICY)
TITLES = ("参考图分工", "整套风格", "本页结论与主画面", "版面与读序", "逐字上屏文字", "设计基线")
STYLE_KEYS = ("surface", "temperature", "ink", "accent", "medium", "light", "type")
BASELINE = Path(__file__).resolve().parents[1] / "references/styles/jee-design-baseline.txt"
RELATION_RULE = ("未冻结的日期、先后、归组、因果或阈值一律不补；物件、箭头和位置也不能暗示这些关系。"
                 "若原稿只定组数或各组数量，用同排并列、无编号的物件表示，不画顺序、时间轴或具体分配。"
                 "若确有顺序或归组，以已冻结文案及证据为准。")
CUES = {
    "live": "听众看一眼就懂：动作或场景承接结论，用镜头、留白和字阶讲，不把讲稿整段上屏。",
    "report": "发出去无人讲也能读懂：结论、证据、口径都有位置。在数据净区确保同尺、原值与限定可查；场景只组织阅读。",
    "brand": "先识别真实对象或明确为概念。用不依赖标志的可见身份线索，把同一品牌落实在这页的具体触点，勿重绘官方标识。",
}

def require(c, error):
    if not c:
        raise ValueError(error)

def words(x):
    return isinstance(x, str) and bool(x.strip())

def fingerprint(o):
    return sha256(json.dumps(o,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()

def comparison_grid(plan, evidence):
    """Common comparison semantics, separate from visual style or plot geometry."""
    grid=plan.get("comparison_grid")
    if grid is None:
        return None
    require(isinstance(grid,dict),"comparison grid must be structured")
    columns, rows, shared=grid.get("columns"),grid.get("rows"),grid.get("shared_ref")
    require(isinstance(columns,list) and len(columns)>=2 and all(words(x) for x in columns)
            and len(set(columns))==len(columns),"comparison grid needs common, distinct column names")
    require(words(shared) and shared in evidence and shared not in columns and evidence[shared] not in columns,
            "single shared benchmark belongs outside the comparison columns")
    require(isinstance(rows,list) and len(rows)>=2,"comparison grid needs at least two compared rows")
    names=set(); used={shared}
    for row in rows:
        require(isinstance(row,dict) and words(row.get("label")) and row["label"] not in names,
                "comparison grid rows need unique subject names")
        names.add(row["label"])
        ids=row.get("evidence_ids")
        require(isinstance(ids,list) and len(ids)==len(columns),
                "each compared row needs a value for each common column; no merged time cells")
        for eid in ids:
            require(words(eid) and eid in evidence and eid not in used,
                    "each comparison cell needs distinct frozen evidence; no empty shared benchmark column")
            used.add(eid)
    if "scaled_panel" in grid:
        require(plan.get("encoding")=="scaled" and words(grid["scaled_panel"])
                and grid["scaled_panel"] in evidence and grid["scaled_panel"] not in used,
                "registered scaled panel must be a separate evidence item")
    return grid


def report_plan(brief):
    if brief.get("visual_prompt_profile") != POLICY or (brief.get("oil_brief") or {}).get("scenario") != "report":
        return None
    p=brief.get("report_plan")
    require(isinstance(p,dict),"freeze the report evidence and decision before adding any scene")
    hand=brief["production_handoff"]; copy=brief["on_slide"]
    rows=p.get("evidence")
    require(isinstance(rows,list) and rows and all(isinstance(r,dict) for r in rows),"list the required on-slide evidence")
    names=set()
    for r in rows:
        val=r.get("copy"); key=r.get("id")
        require(words(key) and key not in names and words(val) and val in copy
                and val!=hand["finding"] and words(r.get("job")),"each evidence item needs unique ID, exact copy and a decision purpose")
        names.add(key)
    require(len({r["copy"] for r in rows})==len(rows),"do not count repeated copy as separate evidence")
    require(hand["evidence"] in {r["copy"] for r in rows},"keep the manuscript evidence in the coverage plan")
    action=p.get("action")
    require(p.get("role") in ("decision","explanation"),"declare whether this page asks for a decision")
    if p["role"]=="decision":
        require(words(action) and action in copy, "decision page must state its action")
        # A restriction comes from the commission, never from a stock disclaimer.
        if p.get("boundary_required") or p.get("boundary") is not None:
            require(words(p.get("boundary")) and p["boundary"] in copy,
                    "state the supplied limit and what the action does not authorize in frozen copy")
    else:
        require(action is None and p.get("boundary") is None,"explanation page must not invent a decision or mandate")
    mode=p.get("visual_role")
    require(mode in ("none","context","explains"),"choose no scene, supporting context or a scene that explains")
    if mode=="explains":
        require(words(p.get("scene_job")),"name the specific relationship the scene makes easier to understand")
    else:
        require(p.get("scene_job") is None,"explanatory scene job requires explains mode")
    scene=p.get("scene_integration")
    if scene is not None:
        require(mode in ("context","explains") and isinstance(scene,dict)
                and all(words(scene.get(k)) for k in ("motif","layout_link","light","quiet_area")),
                "scene needs a topic-native motif, layout link, lighting and protected reading area")
        require(scene.get("role")=="illustrative","scene integration here is illustrative, not factual evidence")
    encoding=p.get("encoding")
    require(encoding in ("direct_text","scaled"),"declare direct values/table or quantitative marks")
    if encoding=="scaled":
        from chart_precision import precision_contract
        require(precision_contract(brief) is not None,"quantitative marks need registered scale proof even for ordinary reports")
    else:
        require(brief.get("chart_precision") is None,"text/table plan cannot claim a geometric encoding")
    comparison_grid(p,{r["id"]:r["copy"] for r in rows})
    # Optional so previous v2 frozen drafts keep their recorded compiler behavior.
    c=p.get("claim_support")
    if c is not None:
        require(isinstance(c,dict) and c.get("mode") in ("current_only","same_series"),"choose the headline claim scope")
        continuing=re.search(r"仍(?:然|旧|占|处于|处在|高于|低于|领先|落后|为|是|未)|依旧|依然|连续",hand["finding"])
        if c["mode"]=="current_only":
            require(not continuing,"headline implies continuity; use a current-period claim or register comparable evidence")
        else:
            ids=[c.get("prior_id"),c.get("current_id")]
            require(all(words(i) and i in names for i in ids) and ids[0]!=ids[1]
                    and all(words(c.get(k)) for k in ("scope","prior_period","current_period"))
                    and c["prior_period"]!=c["current_period"],
                    "continuity needs two distinct registered evidence items and comparable scope")
            indexed={row["id"]:row for row in rows}
            for eid, period in zip(ids,(c["prior_period"],c["current_period"]),strict=True):
                require(indexed[eid].get("comparison_scope")==c["scope"] and indexed[eid].get("period")==period,
                        "compared evidence must share the declared subject, metric and denominator scope")
    return p

def report_direction(brief):
    p=report_plan(brief)
    if p is None:return ""
    body="；".join(f"「{r['copy']}」回答：{r['job']}" for r in p["evidence"])
    limit = f"实际条件随动作排出「{p['boundary']}」。" if p.get("boundary") else ""
    decision=(f"点明行动「{p['action']}」。"+limit if p["role"]=="decision"
              else "本页只解释当前判断，不强加动作；沿用已定跨页问题。")
    role={"none":"不画场景、人物、装饰图或道具，版面由证据组织。",
          "context":"可保留次要场景帮助读者认出场合，不占用证据位置，可移除。",
          "explains":f"场景仅用来解释「{p.get('scene_job')}」，若压缩证据就缩减场景。"}[p["visual_role"]]
    scale=("直标原值或用表。不得新增按长度、面积、位置编码数值的图元。" if p["encoding"]=="direct_text"
           else "用已登记的尺度画定量图，轴可不画，但公共参考、起点与端点须能在原图核验。")
    c=p.get("claim_support") or {}
    guard={"current_only":" 只说本期范围，不用标题、趋势箭头或连线暗示历史延续。",
           "same_series":" 只按登记的同口径前后两期绘制，不扩大到其他站点、品类或时间段。"}.get(c.get("mode"),"")
    if scene:=p.get("scene_integration"):
        guard += (" 场景不是另贴一个插图：以「"+scene["motif"]+"」作为同一画布的一部分；"
                  "画面和排版的接合点：「"+scene["layout_link"]+"」。光影统一：「"+scene["light"]+"」。"
                  "「"+scene["quiet_area"]+"」保持低纹理高对比。背景是示意，不表现任何未证实的读数、界面或因果。")
    evidence={r["id"]:r["copy"] for r in p["evidence"]}
    grid=comparison_grid(p,evidence)
    if grid:
        rows="；".join(row["label"]+"＝"+" / ".join(evidence[i] for i in row["evidence_ids"]) for row in grid["rows"])
        guard += (" 可对读的开放表格：只用对象名列和「"+" / ".join(grid["columns"])+"」这些列；"
                  "「"+evidence[grid["shared_ref"]]+"」是表外共享说明，不是数据列。"+rows+
                  "。各行数值共用列线，不跨列不另起行。分组用对齐和轻横线，不铺卡片；"
                  "标题、主证据、注释三档字阶，主色只标真正的差异。若右边另有图，"
                  "表和图沿一根内容顶线，用间距分区，不再画一个外框。")
        if grid.get("scaled_panel"):
            guard += (" 本页只有一处比例图，标题为「"+evidence[grid["scaled_panel"]]+"」。画独立同尺横条；"
                      "其余数字用字号、字重与列线表达，不再将总览百分比或阈值另画成柱、叠带或点。")
    return f"内容优先（不上屏）：{body}。{decision} {role} {scale} 不为构图删数据、分母或限定；不补未提供的因果或读数。"+guard

def inspect_report(brief, review):
    p=report_plan(brief)
    if p is None:return
    rec=review.get("report_content_review")
    require(isinstance(rec,dict),"check report evidence and reading order on the actual image")
    observed=rec.get("evidence")
    expected={r["id"] for r in p["evidence"]}
    require(isinstance(observed,dict) and set(observed)==expected and all(words(x) for x in observed.values()),
            "record actual visible location for every required evidence item")
    for k in ("encoding","visual_role"):
        require(rec.get(k)==p[k],"render changed planned "+k+"; recompile or rework, do not waive")
    if p["role"]=="decision":
        require(words(rec.get("action_anchor")), "locate actual visible decision")
        if p.get("boundary"):
            require(words(rec.get("boundary_anchor")), "locate actual visible decision and boundary")
    require(words(rec.get("reading_observation")),"record how a reader reaches the decision or explanation")
    if p.get("scene_integration"):
        scene=rec.get("scene_integration_review")
        require(isinstance(scene,dict) and all(words(scene.get(k)) for k in ("scene_location","layout_link","quiet_area"))
                and scene.get("same_light") is True and scene.get("unverified_readout") is False,
                "verify scene, its actual layout seam, and protected reading area on the original")
    if comparison_grid(p,{r["id"]:r["copy"] for r in p["evidence"]}):
        g=rec.get("comparison_grid_review")
        require(isinstance(g,dict)
                and all(g.get(k) is True for k in ("aligned_periods","benchmark_outside_columns","no_empty_or_merged_value_cells"))
                and words(g.get("benchmark_location")) and words(g.get("row_location")),
                "inspect common comparison columns and outside benchmark on the real render; rework layout if any failed")
        if p["comparison_grid"].get("scaled_panel"):
            require(type(g.get("scaled_panel_count")) is int and g["scaled_panel_count"]==1
                    and words(g.get("scaled_panel_location")),"only one measured chart is registered; remove unexpected proportional panels")

def profile(brief, deck_style=None, *, style_only=False):
    declaration=brief.get("visual_prompt_profile")
    if declaration is None:
        return None
    require(declaration in SUPPORTED,"unknown visual prompt profile")
    x=brief.get("oil_brief")
    require(isinstance(x,dict),"add structured Oil-method brief")
    keys=("slide_id","audience","viewing_context","quiet_zone")
    if declaration==LEGACY_POLICY or x.get("scenario")!="report":
        keys+=("physical_subject","visible_action","proof_relation")
    for key in keys:
        require(words(x.get(key)),f"Oil-method missing {key}")
    scenario=x.get("scenario")
    require(isinstance(scenario,str) and scenario in CUES,"choose live, report or brand scenario")
    require(scenario!="report" or brief.get("reading_mode")=="report","report requires self-contained reading")
    require(scenario!="live" or brief.get("reading_mode","presentation")=="presentation","live uses presentation reading")
    if scenario=="brand":
        brand=brief.get("brand_strategy")
        require(isinstance(brand,dict) and brand.get("mode")=="identity","brand brief requires identity and touchpoint strategy")
    hand=brief.get("production_handoff")
    require(isinstance(hand,dict) and all(words(hand.get(k)) for k in ("finding","evidence","next_question","shot_kind","shot_description")),"freeze finding, evidence, next question and camera before generating")
    require(brief.get("takeaway")==hand["finding"],"shared conclusion disagrees with frozen manuscript")
    require(all("\uFF5C" not in s for s in brief.get("on_slide",[])),"remove full-width bar in frozen on-slide copy; do not silently rewrite it")
    report_plan(brief)
    style=(deck_style or {}).get("style_dna") if hand.get("phase")=="derived" else x.get("style_dna")
    require(isinstance(style,dict) and set(style)==set(STYLE_KEYS) and all(words(style[k]) for k in STYLE_KEYS),"freeze the seven shared style attributes")
    require(not style_only,"a formal derived page needs the actual chosen mother, not only a swatch")
    if hand.get("phase")=="derived":
        require(x.get("style_dna") in (None,style),"do not override deck style on derived pages")
        require(isinstance(deck_style,dict) and words(deck_style.get("anchor_slide_id")) and deck_style["anchor_slide_id"]!=x["slide_id"],
                "register a distinct selected mother slide ID")
        require(re.fullmatch("[a-fA-F0-9]{64}",str(deck_style.get("anchor_sha256",""))),"selected mother needs its original SHA-256")
    else:
        require(hand.get("phase")=="anchor" and deck_style is None,"anchor must be generated without a derived deck-style file")
    return x,hand,style

def _live_page(b, sections, audience=None, handoff=None, palette=None):
    """Express the reading task and art direction once. Keep source geometry,
    identity constraints and any specialist evidence modules intact."""
    cast = b["jee_visual_preflight"]
    refs, page, layout, mood = [], [], [], []
    for section in sections:
        tag, _, body = section.partition("\n")
        if tag in ("【参考图分工】","【真实品牌身份】") or tag.startswith("Verified brand-reference plan"):
            refs.append(section)
        elif tag == "【整套画风】":
            mood.append(body)
        elif tag == "【构图、净区和证据预检】":
            # Boxes still drive validation and measurement, not art direction.
            layout.extend(row for row in body.splitlines() if not row.startswith(("净区在画幅内锁定","画面要讲清","主体动作：")))
        elif tag in ("【构图与读序】","【本页视觉构成】"):
            layout.append(body)
        elif tag.startswith(("输出一张","【风格优先级","【本页要说","【内容到画面的交接","【全幅场景与可编辑前景",
                             "【画面完成要求","【逐字上屏文字","【编辑式排版与整页审查")):
            continue
        else:
            page.append(section)
    view = ((audience["audience"]+"，"+audience["viewing_context"]) if audience else b.get("viewing_context","现场演示"))
    subject = (audience["physical_subject"]+"，"+audience["visible_action"]+"。让观众看清"+audience["proof_relation"]
               if audience else cast.get("action_object",cast["evidence_job"]))
    shot = handoff["shot_description"] if handoff else cast.get("camera","正面读图")
    focus = "输出一张 "+b.get("aspect","16:9")+" 满版演示页。"+view+"。"+b["takeaway"]
    if palette:
        mood = ["。".join(palette[k].rstrip("。") for k in STYLE_KEYS)+"。"]
        layout.insert(0,audience["quiet_zone"])
    page[:0]=[focus,shot+"。"+subject+"。","主画面与动作："+b["scene"]]
    if cast.get("natural_seam"):
        page.append(cast["natural_seam"])
    ref = refs or ["本页从题材取景，按约定媒介原创。"]
    # An action can be visible without explaining the decision it supports.
    # Keep that relationship in the art direction, never in the printed copy.
    evidence = cast["evidence_job"].strip()
    if not audience and evidence not in (subject, b["takeaway"], b["scene"]):
        page.append("用画面讲清（说明不上屏）：" + evidence)
    roles = {region["role"] for region in cast.get("regions", [])}
    if cast.get("quantitative") or b.get("chart") or "chart" in roles:
        layout.append("让关键差异在主图内可见，名称与读数就近对应。数量和比例按已核准的图稿，不自行增补。")
    elif "table" in roles:
        layout.append("让对象名和比较项相接，对应项沿同一方向排齐。")
    else:
        layout.append("让物件、动作与字形共同解释主张。只呈现本页给出的关系。")
    def text(rows):
        return "\n".join(dict.fromkeys(rows)).replace("【","〔").replace("】","〕")
    copy="只排以下文案，每条排一次。\n"+"\n".join(b["on_slide"])
    items=[text(ref),text(mood),text(page),text(layout),copy,BASELINE.read_text(encoding="utf-8-sig").strip()]
    # Existing lightweight consumers read literal copy through EOF.
    order=(0,1,2,3,4,5) if audience else (0,1,2,3,5,4)
    return "\n\n".join(f"【{TITLES[i]}】\n{items[i]}" for i in order)+"\n"


def pack(brief, sections, deck_style=None, style_only=False):
    x,h,dna=profile(brief,deck_style,style_only=style_only)
    if brief.get("visual_prompt_profile")==POLICY and x["scenario"]=="live" and brief.get("jee_visual_preflight"):
        return _live_page(brief,sections,x,h,dna)
    pre=[]; refs=[]; layout=[]
    for t in sections:
        if t.startswith(("【构图与读序】","【画面完成要求】","【本页视觉构成】","【编辑式排版","【全幅场景")):
            layout.append(t)
        elif t.startswith(("【参考图分工】","【真实品牌身份】","Verified brand-reference plan")):
            refs.append(t)
        elif not t.startswith(("【风格优先级】","【整套画风】","【本页要说的一件事】","【逐字上屏文字】","输出一张")):
            pre.append(t)
    clean=lambda a: "\n".join(a).replace("【","〔").replace("】","〕")
    reference=clean(refs) or "本页没有图像参考。只用已核实材料，不画成真实照片的证据。"
    style="；".join(dna[k] for k in STYLE_KEYS)+"。此段在同套后续页保留。"
    plan=report_plan(brief)
    picture_cue=report_direction(brief) if plan else (
        f"用{x['physical_subject']}表现{x['visible_action']}，它负责让读者看懂{x['proof_relation']}。\n"
        f"镜头：{h['shot_description']}。{brief['scene']}")
    if plan and plan["visual_role"]!="none":
        picture_cue += "\n参考本页证据与场合后再选画面："+brief["scene"]
    if plan and plan["visual_role"]=="none":
        pre=[s for s in pre if not s.startswith("【内容到画面的交接")]
        layout=[s for s in layout if not s.startswith("【全幅场景")]
    picture=(
        f"输出一张 {brief.get('aspect','16:9')} 完成的全幅幻灯片。以下制作要求不上屏。"
        f"受众：{x['audience']}；观看情形：{x['viewing_context']}。{CUES[x['scenario']]}\n"
        f"已冻结的结论：{h['finding']}。证据：{h['evidence']}。\n"
        +picture_cue+"\n"+clean(pre))
    layout_text=f"文字净区：{x['quiet_zone']}。\n"+RELATION_RULE+"\n"+clean(layout)
    copy="逐条原样排一次，不将制作说明排到页面。\n"+"\n".join(brief["on_slide"])
    base=BASELINE.read_text(encoding="utf-8-sig").strip()
    return "\n\n".join(f"【{t}】\n{s}" for t,s in zip(TITLES,(reference,style,picture,layout_text,copy,base)))+"\n"

def inspect_relations(brief, review):
    """Require an explicit attestation from a reviewer of the actual raster, not a raster inference."""
    if brief.get("visual_prompt_profile") not in SUPPORTED:
        return
    rec = review.get("visible_relation_review")
    require(isinstance(rec, dict) and words(rec.get("anchor")) and words(rec.get("observation")),
            "inspect and locate all visually implied ordering, grouping and causal relations")
    unsupported = rec.get("unsupported")
    require(isinstance(unsupported, list) and all(words(x) for x in unsupported),
            "record the unsupported relations explicitly (empty when reviewed and none)")
    require(not unsupported, "unsupported visual relation: "+"; ".join(unsupported))

def metadata(brief, deck_style=None):
    if not (v:=profile(brief,deck_style)):
        return None
    x,h,style=v
    out={"policy":brief["visual_prompt_profile"],"slide_id":x["slide_id"],"phase":h["phase"],"scenario":x["scenario"],
         "style_dna_sha256":fingerprint(style),"shot_kind":h["shot_kind"]}
    if (p:=report_plan(brief)) is not None:
        out["report_plan_sha256"]=fingerprint(p)
    if deck_style is not None:
        out.update(anchor_slide_id=deck_style["anchor_slide_id"],anchor_sha256=deck_style["anchor_sha256"].lower())
    return out

def verify_record(record, compiled_prompt, brief, page, pages, *, required=None, deck_style=None, owner=None):
    meta=record.get("visual_prompt")
    declared=brief.get("visual_prompt_profile")
    if not (required or declared or meta):
        return
    require(declared in SUPPORTED and required in (None,declared) and isinstance(meta,dict) and meta.get("policy")==declared,
            "formal draft omitted the required six-part prompt profile")
    sections=re.findall(r"^【([^】]+)】$",compiled_prompt,re.M)
    require(sections==list(TITLES) and compiled_prompt.rstrip().endswith(BASELINE.read_text(encoding="utf-8-sig").strip()),"actual prompt must have the six blocks and the exact common baseline")
    require(meta==metadata(brief,deck_style),"prompt profile changed after compilation")
    from jee_composition_policy import clause
    from jee_visual_preflight import clause as preflight_clause
    live = declared==POLICY and brief["oil_brief"]["scenario"]=="live" and brief.get("jee_visual_preflight")
    if zones := preflight_clause(brief):
        if live:
            # Check exactly the public-facing projection. Geometry and the scene
            # remain validated against the brief, never sent as removal instructions.
            expected = _live_page(brief,[zones],brief["oil_brief"],brief["production_handoff"],profile(brief,deck_style)[2])
            def blocks(text):
                return dict(re.findall(r"^【([^】]+)】\n(.*?)(?=\n\n【|\Z)",text,re.M|re.S))
            want,got=blocks(expected),blocks(compiled_prompt)
            require(all(got[k]==want[k] for k in (TITLES[1], TITLES[4])), "live style or on-slide copy changed")
            for k in (TITLES[2],TITLES[3]):
                require(all(line in got[k].splitlines() for line in want[k].splitlines() if line),
                        "missing live scene, reading cue or protected scale")
            if "prompt_sha256" in record:
                require(sha256(compiled_prompt.encode("utf8")).hexdigest()==record["prompt_sha256"],
                        "changed live prompt after compilation")
        else:
            require(zones.replace('【','〔').replace('】','〕') in compiled_prompt, 'missing protected layout plan')
    if design := clause(brief):
        require(design.replace('【','〔').replace('】','〕') in compiled_prompt, 'missing Jee composition direction')
    if not live:
        require(RELATION_RULE in compiled_prompt,"missing frozen visual relation guard")
    from visual_evidence_contract import direction as visual_evidence_direction
    if design := visual_evidence_direction(brief):
        require(design.replace("【","〔").replace("】","〕") in compiled_prompt,"compiled prompt omitted visual evidence contract")
    if proof:=report_direction(brief):
        require(proof in compiled_prompt,"actual prompt omitted the frozen report direction")
    x=brief["oil_brief"]; h=brief["production_handoff"]
    _,_,style=profile(brief,deck_style)
    if not live:
        require("【整套风格】\n"+"；".join(style[k] for k in STYLE_KEYS) in compiled_prompt,"actual style wording is not the frozen set")
        require("【逐字上屏文字】\n逐条原样排一次，不将制作说明排到页面。\n"+"\n".join(brief["on_slide"]) in compiled_prompt,
                "prompt no longer matches frozen on-slide copy")
    sid=page.get("slide_id")
    require(meta.get("slide_id")==sid==x["slide_id"] and meta.get("phase")==h["phase"] and
            meta.get("shot_kind")==h["shot_kind"] and meta.get("scenario")==x["scenario"],"prompt record does not describe this approved slide")
    a=record.get("attachments",[])
    g=(page.get("selected_visual") or {}).get("generation") or {}
    require(isinstance(a,list) and g.get("submitted_reference_sha256")==[f["sha256"] for f in a],
            "missing ordered reference hashes from actual generation request")
    if h["phase"]=="anchor":
        require(meta.get("style_dna_sha256")==fingerprint(x["style_dna"]),"anchor style changed")
        return
    mother=pages.get(meta.get("anchor_slide_id")) or {}
    chosen=mother.get("selected_visual") or {}; approved=chosen.get("approved") or {}
    require(a and a[0].get("sha256")==meta.get("anchor_sha256")==chosen.get("sha256")==approved.get("image_sha256")
            and owner and approved.get("by")==owner and approved.get("record_id") and approved.get("content_sha256")==mother.get("content_sha256")
            and approved.get("design_version")==mother.get("design_version"),"figure 1 must be the current owner-selected mother image")
