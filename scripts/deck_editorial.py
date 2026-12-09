"""Deck-wide editorial system and page-to-page argument, separate from color and theme."""
from evidence_direction import require_text

ROLES = {"opening", "diagnosis", "evidence", "decision", "closing"}


def compile_deck_editorial(brief, plan):
    if not isinstance(plan, dict) or "editorial_system" not in plan:
        return ""
    if brief.get("visual_route") != "whole_slide_v1":
        raise ValueError("The deck editorial system is for whole_slide_v1.")
    system = plan["editorial_system"]
    if not isinstance(system, dict):
        raise ValueError("editorial_system must be an object.")
    promise, type_scale, grid, emphasis = [require_text(system, k) for k in
                                            ("reader_promise", "type_scale", "grid", "emphasis")]
    sequence = system.get("pages")
    if not isinstance(sequence, list) or len(sequence) < 2:
        raise ValueError("An editorial system binds an ordered multi-page argument.")
    page_id = require_text(brief, "page_id")
    ids = set()
    previous = None
    match = None
    for i, page in enumerate(sequence):
        if not isinstance(page, dict):
            raise ValueError("Each editorial page must be an object.")
        name, role, claim, proof, shape = [require_text(page, k) for k in
                                          ("id", "role", "claim", "proof", "composition")]
        if name in ids or role not in ROLES:
            raise ValueError("Use unique page IDs and a recognized narrative role.")
        ids.add(name)
        if i == 0 and role != "opening":
            raise ValueError("Put the opening first.")
        if i > 0 and (role == "opening" or require_text(page, "builds_on") != previous):
            raise ValueError("Bind every follow-on page to the preceding claim it advances.")
        if name == page_id:
            match = (i, role, claim, proof, shape)
        previous = claim
    if match is None:
        raise ValueError("Page ID was not assigned in the deck editorial plan.")
    i, role, claim, proof, shape = match
    record = brief.get("editorial_direction") or {}
    if require_text(brief, "takeaway") != claim or record.get("focal_proof") != proof:
        raise ValueError("Page claim and proof must match the approved deck plan.")
    if len({p["claim"].strip() for p in sequence}) != len(sequence):
        raise ValueError("Adjacent slides may share a composition, but each needs a distinct claim.")
    next_claim = sequence[i + 1]["claim"].strip() if i + 1 < len(sequence) else ""
    previous_claim = sequence[i - 1]["claim"].strip() if i else ""
    return ("【整套叙事与构图】\n"
            f"全套读完能做什么：{promise}\n全套系统的标题、正文、读数层级：{type_scale}\n"
            f"共同的版心与对齐骨架：{grid}\n视觉强调只用于：{emphasis}\n"
            f"本页角色：{role}。这一页用独立的构图动作：{shape}\n"
            f"承接上一页已建立的判断：{previous_claim or '无，先让读者看到全貌'}\n"
            f"下一页才展开的判断：{next_claim or '无，收束到可执行的选择'}\n"
            "前后页判断供构图使用，不排上屏。不复制母版中的内容块或主体位置。")

