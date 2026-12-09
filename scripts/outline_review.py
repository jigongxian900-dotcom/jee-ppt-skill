
"""Review the argument and page plan before freezing a formal proposal."""
from grill_me_lite import action as decide, digest, txt, view as question_view


def state(doc):
    outline = doc.get("outline_review")
    if outline is None:
        return None
    if not isinstance(outline, dict):
        raise ValueError("大纲须是一个对象")
    strategy = outline.get("strategy")
    parts = ("fact", "tension", "choice", "decision")
    if not isinstance(strategy, dict) or not all(txt(strategy.get(k)) for k in parts):
        raise ValueError("大纲总策略须写明事实、矛盾、选择及希望听众决定什么")
    if len(outline.get("queue", [])) > 5:
        raise ValueError("大纲最多保留五项会改变论证的关键决定")
    # The same small decision engine, but different state, stage and receipt.
    qdoc = {**doc, "grill_me_lite": outline}
    questions = question_view(qdoc)
    plan = outline.get("chapters")
    if not isinstance(plan, dict):
        raise ValueError("大纲缺少章节论证")
    chapters = []
    issues = []
    previous = None
    for chapter in doc["chapters"]:
        item = plan.get(chapter["id"])
        keys = ("question","claim","input","output","why_next")
        if not isinstance(item, dict) or not all(txt(item.get(k)) for k in keys):
            raise ValueError("大纲缺少章节问题、命题、承接、结论或下一步："+chapter["title"])
        if previous is not None and item["input"].strip() != previous:
            issues.append("「"+chapter["title"]+"」没有承接上一章结论")
        previous = item["output"].strip()
        planned_pages = item.get("pages")
        if not isinstance(planned_pages, dict):
            raise ValueError("大纲缺少逐页论证："+chapter["title"])
        pages = []
        for page in chapter["pages"]:
            row=planned_pages.get(page["id"])
            if not isinstance(row,dict) or not all(txt(row.get(k)) for k in ("role","evidence","handoff")):
                raise ValueError("大纲页需要说明作用、证据、下一步："+page["title"])
            status=row.get("evidence_status")
            if status not in {"verified","planned","missing","not_applicable"}:
                raise ValueError("大纲页证据状态无效："+page["title"])
            if status=="missing":
                issues.append("「"+page["title"]+"」缺支撑证据")
            pages.append({"id":page["id"],"title":page["title"],**{k:row[k] for k in ("role","evidence","evidence_status","handoff")}})
        chapters.append({"id":chapter["id"],"title":chapter["title"],**{k:item[k] for k in keys},"pages":pages})
    plan_sha = digest([strategy, chapters])
    if outline.get("custom_answer_plan_sha256") == plan_sha and not questions["next"]:
        issues.append("自定义决定尚未写进策略、章节或页面，请先更新大纲")
    lite=question_view(doc)
    brief_sha = lite["brief_sha256"] if lite else None
    mark = digest([doc["owner"],brief_sha,strategy,chapters,questions["brief_sha256"]])
    receipt = outline.get("outline_confirmation")
    approved = not issues and not questions["next"] and (lite is None or lite["brief_confirmed"]) and isinstance(receipt,dict) and receipt.get("sha256")==mark
    return {"strategy":strategy,"chapters":chapters,"questions":questions,"issues":issues,
            "brief_ready":lite is None or lite["brief_confirmed"],"sha256":mark,"plan_sha256":plan_sha,"approved":bool(approved)}


def action(doc, command, at):
    review = state(doc)
    if review is None or not review["brief_ready"]:
        raise ValueError("先确认简报，再审大纲")
    record = doc["outline_review"]
    if command["action"] == "outline_decide":
        decide({**doc,"grill_me_lite":record},{**command,"action":"lite_decide"},at)
        q=review["questions"]["next"]
        if command["answer"].strip()!=q["recommendation"].strip():
            record["custom_answer_plan_sha256"]=review["plan_sha256"]
        return
    if command["action"] in {"outline_edit_strategy", "outline_edit_chapter"}:
        fields=command.get("fields")
        keys=("fact","tension","choice","decision") if command["action"]=="outline_edit_strategy" else ("question","claim","input","output","why_next")
        if not isinstance(fields,dict) or set(fields)!=set(keys) or not all(txt(v) for v in fields.values()):
            raise ValueError("请补齐大纲字段")
        target=record["strategy"] if command["action"]=="outline_edit_strategy" else record["chapters"][command["id"]]
        target.update({k:v.strip() for k,v in fields.items()})
        return
    if review["questions"]["next"] or review["issues"]:
        raise ValueError("先处理关键问题和大纲断点，再确认大纲")
    if command.get("outline_sha256") != review["sha256"]:
        raise ValueError("大纲已更新，请先看当前标题链")
    if not review["approved"]:
        record["outline_confirmation"] = {"sha256":review["sha256"],"owner":doc["owner"],"at":at}
