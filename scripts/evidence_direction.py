"""Evidence-first art direction for new whole-slide requests."""
from pathlib import Path


KINDS = {"comparison", "trend", "sequence", "causal_chain", "evidence_reveal", "product_use"}
STATES = {"observed", "plan", "hypothesis", "synthetic"}
ROLES = {"original_evidence", "chart_geometry", "style", "illustration"}


def require_text(record, key):
    value = record.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Provide evidence direction: {key}.")
    return value.strip()


def build_direction(brief):
    if brief.get("editorial_mode") != "evidence_led_v1":
        return "", []
    if brief.get("visual_route") != "whole_slide_v1":
        raise ValueError("Evidence-led direction requires whole_slide_v1.")
    record = brief.get("editorial_direction")
    if not isinstance(record, dict):
        raise ValueError("Add editorial_direction for the evidence-led request.")
    decision, rationale, implementation = (require_text(record, k) for k in ("decision", "topic_specific", "composition_move"))
    kind = require_text(record, "relationship")
    if kind not in KINDS:
        raise ValueError("Unknown visual relationship.")
    focal_proof = require_text(record, "focal_proof")
    copy = {s.strip() for s in brief.get("on_slide", [])}
    if focal_proof not in copy:
        raise ValueError("The main proof must be one exact on-slide line.")
    assertions = record.get("assertions")
    if not isinstance(assertions, list) or not assertions:
        raise ValueError("Bind one or more on-slide assertions to their evidence or status.")
    bindings = {}
    lines = []
    for assertion in assertions:
        if not isinstance(assertion, dict):
            raise ValueError("Assertion must be an object.")
        line, status, source = (require_text(assertion, k) for k in ("line", "status", "basis"))
        if line not in copy or line in bindings or status not in STATES:
            raise ValueError("Assertion must bind a unique exact on-slide line and a valid status.")
        if status in {"plan", "hypothesis"} and not assertion.get("qualification") in {"title", "section", "line"}:
            raise ValueError("Mark where non-established statements are visibly qualified.")
        bindings[line] = status
        lines.append(f"{line}（状态：{status}；依据：{source}）")
    if focal_proof not in bindings:
        raise ValueError("The main proof must have an evidence/status binding.")
    for key in ("received_evidence", "geometry_required"):
        if key in record and type(record[key]) is not bool:
            raise ValueError(f"{key} must be a boolean.")
    refs = brief.get("reference_files", [])
    attachments = record.get("attachments", [])
    if not isinstance(attachments, list) or not isinstance(refs, list) or len(attachments) != len(refs):
        raise ValueError("Assign one evidence type to each ordered page attachment.")
    seen = set()
    original = []
    has_geometry = False
    for i, item in enumerate(attachments):
        if not isinstance(item, dict) or item.get("role") not in ROLES:
            raise ValueError("Assign original_evidence, chart_geometry, style or illustration.")
        role = item["role"]
        file = require_text(item, "reference")
        if file != refs[i] or file.casefold() in seen:
            raise ValueError("Attachment role must bind the exact ordered reference.")
        seen.add(file.casefold())
        why = require_text(item, "function")
        if role == "original_evidence":
            placement = require_text(item, "placement")
            original.append({"reference": file, "role": "original_evidence", "placement": placement})
            lines.append(f"原件 {i+1}：{why}；构图位置：{placement}。只引用原件，不补画其内部。")
        elif role == "chart_geometry":
            has_geometry = True
            lines.append(f"几何图 {i+1}：{why}。锁定零点、符号、尺度、系列对应关系；外观可变。")
        else:
            lines.append(f"非证据图 {i+1}：{why}。仅作表现参考，不证明实际成果。")
    if record.get("received_evidence") and not original:
        raise ValueError("A supplied evidence screenshot requires its original attachment, not an illustration.")
    if brief.get("reading_mode") == "report" and record.get("geometry_required") and not has_geometry:
        raise ValueError("A high-risk quantitative chart requires its geometry attachment.")
    if original and record.get("export_image") == "raw_only":
        raise ValueError("An original screenshot cannot be promised unchanged by a raw model output. Use exact-source composition or keep this internal.")
    return ("【证据定构图】\n要做的判断：" + decision + "\n本题才成立的设计选择：" + rationale +
            "\n图形关系：" + kind + "；构图动作：" + implementation + "\n第一眼证据：" + focal_proof +
            "\n供制作核对，不上屏：\n" + "\n".join(lines) +
            "\n文字只出现在逐字清单；用画面位置和主次兑现证据关系，不用通用装饰代替证据。"), original
