#!/usr/bin/env python3
"""Compile an authorized slide brief into a full-slide image prompt."""
import argparse
from hashlib import file_digest, sha256
import json
from pathlib import Path
from evidence_direction import build_direction
from deck_editorial import compile_deck_editorial
from signed_geometry_direction import signed_geometry
from visual_context_direction import compile_visual_context
from render_direction import compile_render_direction
from analytical_evidence import compile_data_authority
from l5_evidence import compile_l5
from editorial_layout import layout_direction
from report_visual_register import report_direction, visual_mode
from chart_precision import precision_direction,support_lattice_directions
from visual_evidence_fit import compact_layout_direction
from page_integration import compile_integration
from draft_direction import analyze, visual, validate_sequence
from decision_scene import prompt as decision_scene_prompt, validate_pairs
from waterfall_geometry import waterfall_direction
from production_handoff import contract as production_direction, verify_anchor, chapter
from evidence_display import direction as display_direction
from jee_composition_policy import clause as jee_composition
from jee_visual_preflight import clause as jee_preflight, compare_directions, sequence_clause, check_signatures
from visual_evidence_contract import direction as visual_evidence_direction


COMPOSITION_FIELDS = (
    ("focal_point", "第一眼与主视觉"),
    ("alignment", "构图锚点与读序"),
    ("layers", "全幅空间与前后层"),
    ("lettering", "字形、字号对比与用色"),
)


def required_text(record, field):
    value = record.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Add {field} as non-empty text.")
    return value.strip()


def visual_composition(brief, *, stated=()):
    details = brief.get("visual_composition", {})
    if not isinstance(details, dict):
        raise ValueError("visual_composition must be an object.")
    allowed = {field for field, _ in COMPOSITION_FIELDS}
    unknown = details.keys() - allowed
    if unknown:
        raise ValueError(f"Unknown visual_composition fields: {', '.join(sorted(unknown))}.")
    return "\n".join(
        f"{label}：{required_text(details, field)}"
        for field, label in COMPOSITION_FIELDS
        if field in details and required_text(details, field) not in stated
    )


def editable_layout(brief):
    layout = brief.get("editable_layout")
    if not isinstance(layout, dict):
        raise ValueError("Add an editable_layout object with backdrop, quiet_area and editable_content.")
    return tuple(required_text(layout, field) for field in ("backdrop", "quiet_area", "editable_content"))


def brand_identity(brief):
    if "brand_identity" not in brief:
        return None
    identity = brief["brand_identity"]
    if not isinstance(identity, dict):
        raise ValueError("brand_identity must be an object.")
    fields = ("subject", "source", "asset", "placement", "visual_roles")
    return {field: required_text(identity, field) for field in fields}


def compile_backdrop(brief):
    if not isinstance(brief, dict):
        raise ValueError("The brief must be a JSON object.")
    backdrop, quiet_area, editable_content = editable_layout(brief)
    brand = brand_identity(brief)
    authority = compile_data_authority(brief, plate=True)
    if brand:
        editable_content += f"。清除所有标志像素，并保持这个净区：{brand['placement']}。"
    return (
        "从附图提取一张同尺寸的完整无字底板。沿用附图的构图、裁切、主体大小与位置、"
        "景深、实际光向、底材、颜色和明暗边界。保留画面现有空间，局部补回前景内容覆盖的底材。\n"
        f"保留的场景与素材：{backdrop}\n"
        f"净区位置与光色：{quiet_area}\n"
        f"完全移除并补净这些前景：{editable_content}\n"
        "只输出一张无字底板。画面中没有文字、数字、图表、图例、轴线、说明框、辅助占位或新增物件。"
        "保留背景内已经存在、用于贯通整页的摄影和材质。\n"
        + (authority + "\n" if authority else "")
    )


def compile_prompt(brief, *, deck_style=None, style_only=False, audited_brand=None,
                   sequence=None, alternative_to=None):
    if not isinstance(brief, dict):
        raise ValueError("The brief must be a JSON object.")
    if alternative_to is not None:
        compare_directions(alternative_to, brief)
    takeaway = required_text(brief, "takeaway")
    scene = required_text(brief, "scene")
    fit = compact_layout_direction(brief)
    report_style = report_direction(brief)
    if report_style and visual_mode(brief) in {"diagram","none"}:
        scene = "让版心、证据图和读序承担整体构图。业务识别线索仅用于解释关系。"
    reading = required_text(brief, "reading")
    copy = brief.get("on_slide")
    if not isinstance(copy, list) or not copy or any(not isinstance(line, str) or not line.strip() for line in copy):
        raise ValueError("Add the exact on-slide text as an array of non-empty strings.")
    roles = brief.get("reference_roles", [])
    if not isinstance(roles, list) or any(not isinstance(role, str) or not role.strip() for role in roles):
        raise ValueError("Provide roles for attached images in attachment order.")
    if deck_style is None:
        if style_only:
            raise ValueError("A style-only reference requires a deck style file.")
        style = required_text(brief, "style")
    else:
        if not isinstance(deck_style, dict):
            raise ValueError("The deck style must be a JSON object.")
        if "style" in brief:
            raise ValueError("Keep shared style in the deck style file.")
        style = required_text(deck_style, "style")
        shot = required_text(brief, "shot")
        if style_only:
            required_text(deck_style, "swatch_image")
            fixed_roles = [
                "本套的材质与色板采样。只取底材纹理、光色和墨色、强调色的关系。"
                f"按本页文案和证据搭建画面，构图从本页镜头开始：{shot}"
            ]
        else:
            required_text(deck_style, "master_image")
            fixed_roles = [
                "本套获选母图。沿用同一物件或人物的身份、画法、材质、色温和光向。"
                f"依据本页的文案与证据重新构图和排字。本页镜头：{shot}"
            ]
        if "background_image" in deck_style and not style_only:
            required_text(deck_style, "background_image")
            fixed_roles.append("本套无字底景。沿用底材、光色与明暗过渡，按本页构图布置主体与文字。")
        roles = fixed_roles + roles
    aspect = brief.get("aspect", "16:9")
    if not isinstance(aspect, str) or not aspect.strip():
        raise ValueError("Use a non-empty aspect ratio.")
    mode = brief.get("reading_mode", "presentation")
    if mode not in ("presentation", "report"):
        raise ValueError("Use reading_mode presentation or report.")
    if mode == "report":
        finish = (
            "同一对象的月份或类别从图延续到明细。数量关系用实际比例；原值缺失保留缺口。"
        )
    else:
        finish = (
            "题眉退到次级。正文和标注贴近被解释的物件、动作或关系。"
        )
    sections = [
        f"输出一张 {aspect} 的完整幻灯片设计稿，画面铺满画幅。"
        "把图像、图解、标题和正文作为同一幅完成的演示页来设计。只显示幻灯片画布。",
        "【风格优先级】\n先执行指定的风格与获选参照中锁定的特征，按附图分工使用参考。",
    ]
    if fit:
        sections.append(fit)
    elif report_style:
        sections.append(report_style)
    if visual_evidence := visual_evidence_direction(brief):
        sections.append(visual_evidence)
    if preflight := jee_preflight(brief):
        sections.append(preflight)
    if sequence is not None:
        sections.append(sequence_clause(sequence, brief))
    if original_design := jee_composition(brief):
        sections.append(original_design)
    if decision_visual := decision_scene_prompt(brief):
        sections.append(decision_visual)
    if display := display_direction(brief):
        sections.append(display)
    if handoff := production_direction(brief, deck_style if not style_only else None):
        sections.append(handoff)
    if reasoning := analyze(brief):
        sections.append(reasoning)
    if visual_grammar := visual(brief):
        sections.append(visual_grammar)
    if integration := compile_integration(brief):
        sections.append(integration)
    if roles:
        refs = "\n".join(f"图 {i}。{role}" for i, role in enumerate(roles, 1))
        sections.append(f"【参考图分工】\n{refs}")
    sections.extend([
        f"【整套画风】\n{style}",
        f"【本页要说的一件事】\n{takeaway}" + ("" if fit else f"\n\n主画面与动作：{scene}"),
    ])
    context_direction = compile_visual_context(brief)
    if context_direction:
        sections.append(context_direction)
    data_authority = compile_data_authority(brief)
    if data_authority:
        sections.append(data_authority)
    layout = layout_direction(brief)
    if l5 := compile_l5(brief):
        sections.append("每张证据图要支持本页结论，图例与图点一一对应；不在画面加内部编号、图型名称、制图问题或说明栏。" if layout else l5)
    if precision := precision_direction(brief):
        sections.append(precision)
    sections.extend(support_lattice_directions(brief))
    if wf := waterfall_direction(brief):
        sections.append(wf)
    for panel, spec in (brief.get("design_due_diligence") or {}).get("scale_groups",{}).items():
        if isinstance(spec,dict) and spec.get("policy")=="waterfall_steps_v1" and spec!=brief.get("waterfall_geometry"):
            sections.append(f"{panel}（仅用于定位，不排该内部编号）："+waterfall_direction({**brief,"waterfall_geometry":spec}))
    render_direction = compile_render_direction(brief)
    if render_direction:
        sections.append(render_direction)
    if brief.get("visual_route") == "whole_slide_v1":
        details = brief.get("visual_composition")
        if not isinstance(details, dict) or set(details) != {f for f, _ in COMPOSITION_FIELDS}:
            raise ValueError("visual_composition must specify focal point, alignment, layers and lettering.")
        if mode == "report" and not isinstance(brief.get("chart"), dict):
            raise ValueError("The formal analytical brief requires the chart contract.")
    evidence_direction, _ = build_direction(brief)
    if evidence_direction:
        sections.append(evidence_direction)
    editorial_system = compile_deck_editorial(brief, deck_style)
    if editorial_system:
        sections.append(editorial_system)
    # Keep one copy of the actual art direction, even when the author supplied
    # the same wording at both deck and page level.
    art = visual_composition(brief, stated=(style,) if fit else (style, scene))
    if art and not layout:
        sections.append(f"【本页视觉构成】\n{art}")
    brand = brand_identity(brief)
    if brand:
        sections.append(
            f"【真实品牌身份】\n主体：{brand['subject']}\n"
            f"用色和材质的实际分工：{brand['visual_roles']}\n"
            f"原标志净区：{brand['placement']}\n"
            "净区不画标志或占位框。后续使用官方原件单独合成，保留原色和比例。"
        )
    if "editable_layout" in brief:
        backdrop, quiet_area, editable_content = editable_layout(brief)
        # Plate cleanup is exclusively for compile_backdrop(), never the first design.
        import re
        # Preserve a positive spatial cue for legacy plain briefs, never a removal list.
        area = ""
        if not re.search(r"清|去|删|抹|除|消|盖|擦|移|留白|无字|remove|erase|delete|clear|strip|blank|mask|without",quiet_area,re.I):
            area = f"为实际文字与图表留净区：{quiet_area}\n"
        sections.append("【全幅场景与可编辑前景】\n"+area+"完整呈现文字与图形，负号、小数和单位按实际宽度排。")
    if "chart" in brief:
        chart = brief["chart"]
        if not isinstance(chart, dict):
            raise ValueError("Chart brief must be an object.")
        fields = (
            ("question", "主图回答"),
            ("form", "选定图形"),
            ("encoding", "位置、尺度与数据映射"),
            ("hierarchy", "强调与参照"),
            ("labels", "局部直标与明细位置"),
            ("check", "读图验收"),
        )
        requirements = "\n".join(
            f"{label}：{required_text(chart, field)}" for field, label in fields
        )
        report_composition = (
            "用主图决定整页构图。主图先占一块连续画幅，让解释、读数和材质围绕它组织。"
            "将最强对比给证明结论的图形或差值，让辅助数字和图像退到第二眼。"
            "半宽先看到核心关系，再找到验证它的一条原值。"
            "用同一对象的色标、顺序或尺度把次要图接在主图之后，"
            "每组接着回答一个具体问题。自绘图标可指认类别或作为数据点，图点以图标的锚点读值。\n"
            if mode == "report" else ""
        )
        sections.append(
            "【主图制作要求】\n"
            "用图形直接呈现比较结果。原值用于定位置和比例，关键读数贴在对应图形旁。\n"
            + report_composition
            + requirements
            + ("\n" + geometry if (geometry := signed_geometry(chart, brief.get("editorial_direction"))) else "")
        )
    if brief.get("visual_route") == "whole_slide_v1" and not fit:
        sections.append(
            "【编辑式排版与整页审查】\n"
            "由最能解释判断的那处差异决定画面重心。让标题的字面、主体轮廓和图形端点彼此呼应。"
            "用字阶和疏密分组，留出一片完整的空白。缩小仍能读出对象、差异与必要条件。"
            "实景只作情境，事实以逐字稿和数据为准。制作说明和推演过程留在画面之外。"
        )

    from brand_strategy import direction as brand_direction
    if brand_plan := brand_direction(brief):
        sections.append(brand_plan)
    if (brief.get("brand_audit") is not None) != (audited_brand is not None):
        raise ValueError("Compile the brand brief with its verified source record.")
    if audited_brand is not None:
        from brand_source_gate import directions
        sections.append(directions(audited_brand))
    sections.extend([
        f"【构图与读序】\n{layout or reading}\n{finish}",
        "【画面完成要求】\n让标题、主体与解释沿一条读序相接。"
        "按本页媒介处理背景与前景的过渡，净区承接文字；让强调只指向画面的主角或关键差值。",
        "【逐字上屏文字】\n只排以下文案，每条只排一次。\n" + "\n".join(line.strip() for line in copy),
    ])
    if brief.get("visual_prompt_profile") is not None:
        from oil_brief_profile import pack
        return pack(brief, sections, deck_style, style_only)
    if brief.get("visual_route")=="whole_slide_v1" and brief.get("jee_visual_preflight") and mode=="presentation":
        from oil_brief_profile import _live_page
        return _live_page(brief, sections)
    return "\n\n".join(sections) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--brief", required=True, type=Path, help="JSON file with the complete slide brief")
    parser.add_argument("--out", required=True, type=Path, help="UTF-8 prompt to send to the image model")
    parser.add_argument("--deck-style", type=Path, help="JSON with shared style, master_image and optional background_image")
    parser.add_argument("--style-only", action="store_true", help="Use the deck's swatch_image in place of the master and background")
    parser.add_argument("--backdrop-from", type=Path, help="Extract a clean plate from this selected full-slide image")
    parser.add_argument("--brand-root", type=Path, help="Project root containing audited brand evidence")
    parser.add_argument("--request-record", type=Path, help="Save the prompt fingerprint and ordered reference files for this request")
    parser.add_argument("--sequence", nargs="+", type=Path, default=[], help="Full set of briefs in reading order")
    parser.add_argument("--alternative-to", type=Path, help="Prior brief for a second composition of the same page")
    args = parser.parse_args()
    try:
        brief = json.loads(args.brief.read_text(encoding="utf-8-sig"))
        if not isinstance(brief, dict):
            raise ValueError("The brief must be a JSON object.")
        sequence = None
        alternative = None
        if args.alternative_to:
            if args.backdrop_from:
                raise ValueError("Compare complete slide compositions before extracting a clean plate.")
            alternative = json.loads(args.alternative_to.read_text(encoding="utf-8-sig"))
            if not isinstance(alternative, dict):
                raise ValueError("Expected the prior slide brief")
        if args.sequence:
            ordered = [f.resolve() for f in args.sequence]
            if len(ordered) < 2 or len(set(ordered)) != len(ordered) or args.brief.resolve() not in ordered or args.backdrop_from:
                raise ValueError("Sequence needs at least two distinct first-draft briefs including this page.")
            documents = [json.loads(f.read_text(encoding="utf-8-sig")) for f in ordered]
            if not all(isinstance(d,dict) for d in documents):
                raise ValueError("Invalid sequence brief")
            formal_series=all(d.get("visual_prompt_profile") in ("oil_method_v1","oil_method_v2") for d in documents)
            needs_analysis=any("analytical_direction" in d or d.get("decision_scene") or d.get("decision_scene_required") for d in documents)
            simple_series = all(d.get("visual_route") == "whole_slide_v1" and d.get("jee_visual_preflight")
                                and not d.get("visual_prompt_profile") for d in documents)
            if simple_series and not needs_analysis:
                sequence = documents
            elif needs_analysis or not formal_series:
                if not all("analytical_direction" in d for d in documents):
                    raise ValueError("Every analytical sequence page needs an analytical direction.")
                for d in documents:
                    analyze(d)
                    if not visual(d):
                        raise ValueError("Every analytical sequence page needs an explicit visual grammar.")
                validate_sequence(documents)
                validate_pairs(documents)
            if formal_series:
                phases = [d.get("production_handoff",{}).get("phase") for d in documents]
                if phases.count("anchor") != 1 or phases.count("derived") != len(documents) - 1:
                    raise ValueError("Name one anchor page in the ordered series, then derive all other shots.")
                anchor = documents[phases.index("anchor")]
                ids=[d.get("oil_brief",{}).get("slide_id") for d in documents]
                if any(not isinstance(z,str) or not z for z in ids) or len(set(ids))!=len(ids):
                    raise ValueError("Formal series needs unique slide IDs.")
            check_signatures(documents)
            chapter(documents)
        elif (not args.backdrop_from and
                'visual_signature' in (brief.get('jee_visual_preflight') or {})):
            raise ValueError("A visual signature requires all ordered first-draft briefs in --sequence.")
        elif brief.get("decision_scene") is not None or brief.get("decision_scene_required") is True:
            raise ValueError("A decision scene requires the ordered diagnosis and test briefs.")
        brand = brand_identity(brief)
        brand_rec = brief.get("brand_audit")
        audit_root = (args.brand_root or args.brief.parent).resolve()
        audited_brand = None
        if brand_rec is not None:
            from brand_source_gate import load_manifest
            if not args.brief.resolve().is_relative_to(audit_root):
                raise ValueError("Brand root must contain the actual brief.")
            audited_brand = load_manifest(audit_root, brand_rec, required_market=brief.get("brand_market"))
        deck_style = None
        if args.deck_style is not None:
            deck_style = json.loads(args.deck_style.read_text(encoding="utf-8-sig"))
            if deck_style is None:
                raise ValueError("The deck style must be a JSON object.")
        shared_references = []
        if args.backdrop_from is not None:
            if brief.get("visual_prompt_profile") and brief.get("production_handoff",{}).get("phase") not in {"anchor","derived"}:
                raise ValueError("Plate must come from a valid selected visual.")
            if args.deck_style or args.style_only:
                raise ValueError("A plate request uses its selected slide as the sole reference.")
            prompt = compile_backdrop(brief).encode("utf-8")
            images = [args.backdrop_from.resolve()]
        else:
            prompt = compile_prompt(brief, deck_style=deck_style, style_only=args.style_only,
                                    audited_brand=audited_brand, sequence=sequence,
                                    alternative_to=alternative).encode("utf-8")
            if deck_style is not None:
                fields = ("swatch_image",) if args.style_only else ("master_image", "background_image")
                shared_references = [(args.deck_style.parent / deck_style[field].strip()).resolve()
                                     for field in fields if field in deck_style]
            if deck_style is not None and not args.style_only:
                verify_anchor(deck_style, shared_references)
                if args.sequence and formal_series:
                    if (deck_style.get("style_dna")!=anchor["oil_brief"].get("style_dna") or
                        deck_style.get("anchor_slide_id")!=anchor["oil_brief"].get("slide_id") or
                        deck_style.get("anchor_shot")!=anchor["production_handoff"].get("shot_kind")):
                        raise ValueError("Derived page changed the chosen mother ID, style or camera record.")
            page_files = brief.get("reference_files", [])
            if "reference_files" in brief or args.request_record:
                roles = brief.get("reference_roles", [])
                if (not isinstance(page_files, list) or len(page_files) != len(roles)
                        or any(not isinstance(path, str) or not path.strip() for path in page_files)):
                    raise ValueError("Provide one reference_files path for each page reference_roles entry, in the same order.")
            images = shared_references + [(args.brief.parent / path.strip()).resolve() for path in page_files]
        for image in images:
            if not image.is_file():
                raise ValueError(f"Reference image is missing: {image}")
        inputs = {args.brief.resolve(), *images, *(f.resolve() for f in args.sequence)}
        if args.alternative_to:
            inputs.add(args.alternative_to.resolve())
        if audited_brand is not None:
            inputs.add((audit_root / brand_rec["path"]).resolve())
            for row in audited_brand["sources"] + audited_brand.get("original_assets", []):
                inputs.add((audit_root / row["artifact"]["path"]).resolve())
        logo = None
        if brand:
            logo = (args.brief.parent / brand["asset"]).resolve()
            if not logo.is_file():
                raise ValueError(f"Official mark asset is missing: {logo}")
            inputs.add(logo)
        if args.deck_style is not None:
            inputs.add(args.deck_style.resolve())
        outputs = [args.out.resolve()]
        if args.request_record:
            outputs.append(args.request_record.resolve())
        if len(outputs) != len(set(outputs)) or not inputs.isdisjoint(outputs):
            raise ValueError("Write the prompt and the request record to separate files, away from the inputs.")

        result = {}
        if args.deck_style is not None:
            result["attach_first_in_order"] = [str(image) for image in shared_references]
        if args.backdrop_from or "reference_files" in brief or args.request_record:
            result["attach_in_order"] = [str(image) for image in images]
        if logo is not None:
            with logo.open("rb") as stream:
                mark_hash = file_digest(stream, "sha256").hexdigest()
            result["overlay_assets"] = [{
                "role": "official_brand_mark", "file": str(logo), "sha256": mark_hash,
                "subject": brand["subject"], "source": brand["source"], "placement": brand["placement"],
            }]
        record = None
        if args.request_record:
            attachments = []
            for position, path in enumerate(images, 1):
                with path.open("rb") as stream:
                    attachments.append({"position": position, "file": str(path),
                                        "sha256": file_digest(stream, "sha256").hexdigest()})
            record = {"prompt_file": str(outputs[0]), "prompt_sha256": sha256(prompt).hexdigest(),
                      "attachments": attachments,
                      "brief_file": str(args.brief.resolve()),
                      "brief_sha256": sha256(args.brief.read_bytes()).hexdigest(),
                      "first_draft_standard": brief.get("first_draft_standard")}
            if args.sequence:
                record["sequence_sha256"] = [sha256(p.read_bytes()).hexdigest() for p in ordered]
            if not args.backdrop_from:
                # Keep editorial advice out of the image request and frozen copy.
                from review_screen_copy import review
                notes = review(documents if args.sequence else [brief])
                if notes["status"] == "review":
                    record["screen_copy_review"] = notes
            if args.alternative_to:
                record["alternative_to_sha256"] = sha256(args.alternative_to.read_bytes()).hexdigest()
            if not args.backdrop_from and brief.get("visual_prompt_profile") is not None:
                from oil_brief_profile import metadata
                record["visual_prompt"] = metadata(brief, deck_style)
                if args.deck_style:
                    record["deck_style_file"]=str(args.deck_style.resolve())
                    record["deck_style_sha256"]=sha256(args.deck_style.read_bytes()).hexdigest()
            if audited_brand is not None:
                record["brand_audit"] = brand_rec
                record["brand_audit_root"] = str(audit_root)
            if logo is not None:
                record["overlay_assets"] = result["overlay_assets"]
            if not args.backdrop_from:
                _, originals = build_direction(brief)
                if originals:
                    page_start = len(shared_references)
                    record["exact_source_assets"] = [dict(x, **attachments[page_start + page_files.index(x["reference"])]) for x in originals]
            result["request_record"] = str(outputs[1])
        args.out.write_bytes(prompt)
        if record is not None:
            args.request_record.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if result:
            print(json.dumps(result))
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
