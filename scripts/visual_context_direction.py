"""Ground the first visual draft in observed setting, not generic styling."""
from urllib.parse import urlparse


def _text(record, key):
    value = record.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Provide visual_context.{key}.")
    return value.strip()


def compile_visual_context(brief):
    standard = brief.get("first_draft_standard")
    context = brief.get("visual_context")
    if standard is None and context is None:
        return ""
    if standard not in {"contextual_v1", "render_review_v1"} or brief.get("visual_route") != "whole_slide_v1":
        raise ValueError("visual_context requires contextual_v1 on the whole-slide route.")
    if not isinstance(context, dict):
        raise ValueError("Add visual_context before generating a first draft.")
    mode = _text(context, "mode")
    subject = _text(context, "subject")
    move = _text(context, "composition_move")
    quiet = _text(context, "reading_zone")
    identity_test = _text(context, "swap_test")
    if mode == "evidence_only":
        reason = _text(context, "no_scene_reason")
        if context.get("cues") or context.get("caption"):
            raise ValueError("Evidence-only art direction cannot request scene cues or caption.")
        return f"【用业务关系建立画面】\n对象：{subject}。取舍：{reason}。具体构图：{move}。读数净区：{quiet}。换题反查：{identity_test}。不加无关照片或通用装饰。"
    if mode not in {"generated_context", "referenced_context"}:
        raise ValueError("Unknown visual_context.mode.")
    cues = context.get("cues")
    if not isinstance(cues, list) or not 2 <= len(cues) <= 4:
        raise ValueError("Use two to four sourced scene cues.")
    rows, seen = [], set()
    for cue in cues:
        if not isinstance(cue, dict):
            raise ValueError("Each scene cue must be an object.")
        detail, source, use = (_text(cue, key) for key in ("detail", "source", "use"))
        parsed = urlparse(source)
        if parsed.scheme not in {"https", "http", "asset"} or not parsed.netloc:
            raise ValueError("Give each scene cue an inspectable source URL or asset:// identifier.")
        if detail.casefold() in seen:
            raise ValueError("Scene cues must be distinct.")
        seen.add(detail.casefold())
        rows.append(f"- {detail}。用于：{use}。依据（不上屏）：{source}")
    attachments = brief.get("reference_files", [])
    if mode == "referenced_context":
        image = _text(context, "reference")
        if image not in attachments:
            raise ValueError("A referenced scene must be in the actual ordered reference_files.")
        assignments = (brief.get("editorial_direction") or {}).get("attachments", [])
        if any(isinstance(item, dict) and item.get("reference") == image and item.get("role") == "original_evidence" for item in assignments):
            raise ValueError("A scene reference cannot double as the actual results evidence asset.")
    elif context.get("reference"):
        raise ValueError("Generated context cannot claim a source image was attached.")
    caption = _text(context, "caption")
    if caption not in {line.strip() for line in brief["on_slide"]}:
        raise ValueError("Visible scene qualification must be in exact on-slide copy.")
    return ("【题材场景与证据各司其职】\n"
            f"真实业务对象：{subject}。这组场景线索参与构图，不贴通用装饰。\n"
            + "\n".join(rows)
            + f"\n构图：{move}。读数净区：{quiet}。换题反查：{identity_test}。"
              f"\n场景的可见角色标注：{caption}。场景只呈现业务环境，不能证明效果、客流或结果；"
              "不发明具名场所、精确品牌身份或实拍来源。让场景与图表共享构图，不覆盖数据。")
