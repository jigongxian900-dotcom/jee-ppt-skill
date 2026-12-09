"""Optional Grill Me Lite decision intake for the proposal workbench."""
import re
from hashlib import sha256
import json

KEY=re.compile(r"[a-zA-Z0-9_-]{1,48}\Z")
def txt(v,limit=2000):
    return isinstance(v,str) and 0<len(v.strip())<=limit

def record(doc):
    g=doc.get("grill_me_lite")
    if g is None:return None
    if not isinstance(g,dict) or not isinstance(g.get("queue"),list) or not isinstance(g.get("decisions"),dict):
        raise ValueError("Lite 需要已有资料提取和决策队列")
    if "scope" in g and not txt(g["scope"]):
        raise ValueError("Lite 简报范围需使用非空文字")
    if len(g["queue"])>8:raise ValueError("Lite 最多保留八个会改变交付的决定")
    ids=set()
    for item in g["queue"]:
        if not isinstance(item,dict) or not all(txt(item.get(k)) for k in ("id","facts","question","recommendation","reason","impact")):
            raise ValueError("每题明确已有事实、问题、推荐、理由和影响")
        k=item["id"]
        if not KEY.fullmatch(k) or k in ids:raise ValueError("Lite 题号重复或无效")
        ids.add(k)
    # Removed questions can retain historical decisions, but never count toward the current brief.
    return g

def digest(value):
    return sha256(json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()


def view(doc):
    g=record(doc)
    if g is None:return None
    def decision(q):
        row = g["decisions"].get(q["id"])
        return row if isinstance(row, dict) and row.get("question_sha256") == digest(q) else None

    rows = [row for q in g["queue"] if (row := decision(q)) is not None]
    pending = next((q for q in g["queue"] if decision(q) is None), None)
    scope = g.get("scope", "")
    brief = digest([doc["project_id"], doc["owner"], scope, g["queue"], rows])
    receipt = g.get("brief_confirmation")
    confirmed = pending is None and isinstance(receipt, dict) and receipt.get("brief_sha256") == brief
    return {"next":pending,"next_sha256":digest(pending) if pending else None,"decisions":rows,
            "scope":scope,"brief_sha256":brief,"brief_confirmed":confirmed,"total":len(g["queue"])}

def action(doc, command, at):
    g=record(doc)
    if g is None:raise ValueError("此项目没有开启 Lite 需求确认")
    current=view(doc)
    q=current["next"]
    if command["action"]=="lite_decide":
        answer=command.get("answer")
        if q is None or command.get("id")!=q["id"] or not txt(answer):
            raise ValueError("只能确认当前这一题，请写清选择")
        chosen = answer.strip()
        adopted = chosen == q["recommendation"].strip()
        g["decisions"][q["id"]]={"id":q["id"],"question":q["question"],"question_sha256":current["next_sha256"],
            "decision":chosen,"reason":q["reason"] if adopted else None,
            "scope_impact":q["impact"],"owner_confirmation":doc["owner"],"at":at}
    else:
        if q is not None:raise ValueError("仍有影响范围的决定未处理")
        if current["brief_confirmed"]:return
        g["brief_confirmation"]={"owner":doc["owner"],"at":at,"brief_sha256":current["brief_sha256"]}

def gate(doc):
    v=view(doc)
    if v is not None and not v["brief_confirmed"]:
        raise ValueError("先单独确认 Lite 简报，再冻结母稿")
    return v
