"""Serve a local proposal manuscript with revision checks and chapter confirmation."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
from secrets import compare_digest, token_urlsafe
from tempfile import NamedTemporaryFile
from threading import Lock
from webbrowser import open_new_tab


SCHEMA = "slide-master/manuscript-v1"
ASSET = Path(__file__).resolve().parents[1] / "assets/proposal-workbench.html"
FIELDS = ("title", "body", "notes")
LIMIT = 1_000_000


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def digest(value):
    return sha256(encode(value)).hexdigest()


def page_version(page):
    return digest({key: page[key] for key in ("id", *FIELDS)})


def chapter_version(chapter):
    return digest([chapter["id"], chapter["title"], [page_version(p) for p in chapter["pages"]]])


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def read(path):
    raw = path.read_bytes()
    doc = json.loads(raw.decode("utf-8-sig"))
    if not isinstance(doc, dict) or doc.get("schema") != SCHEMA:
        raise ValueError("母稿格式不正确")
    if not all(isinstance(doc.get(key), str) and doc[key].strip() for key in ("project_id", "title", "owner")):
        raise ValueError("母稿缺项目、标题或确认人")
    chapters = doc.get("chapters")
    if not isinstance(chapters, list) or not chapters:
        raise ValueError("母稿至少需要一章")
    ids = set()
    for chapter in chapters:
        if not isinstance(chapter.get("pages"), list) or not chapter["pages"]:
            raise ValueError("每章至少需要一页")
        for item in [chapter, *chapter["pages"]]:
            if not isinstance(item.get("id"), str) or not item["id"] or item["id"] in ids:
                raise ValueError("章节与页面需要唯一标识")
            ids.add(item["id"])
        if not isinstance(chapter.get("title"), str) or not chapter["title"].strip():
            raise ValueError("缺章节标题")
        for page in chapter["pages"]:
            if not all(isinstance(page.get(key), str) for key in FIELDS) or not page["title"].strip():
                raise ValueError("页面需要标题、正文和讲稿字段")
    doc.setdefault("review", {})
    for key, empty in (("threads", []), ("pages", {}), ("chapters", {}), ("history", [])):
        doc["review"].setdefault(key, empty)
    return doc, sha256(raw).hexdigest()


def page_pending(doc, page_id):
    return any(thread["page_id"] == page_id and not thread.get("resolved_at") for thread in doc["review"]["threads"])


def chapter_receipt(doc, chapter):
    pages = chapter["pages"]
    if any(page_pending(doc,page["id"]) for page in pages):
        return None
    sha = chapter_version(chapter)
    stored = doc["review"]["chapters"].get(chapter["id"])
    if stored and stored["sha256"] == sha:
        return stored
    approved = [doc["review"]["pages"].get(page["id"]) for page in pages]
    if all(record and record["sha256"]==page_version(page) for page, record in zip(pages,approved,strict=True)):
        ids = [record["record_id"] for record in approved]
        return {"sha256":sha,"record_id":digest(ids),"at":max(record["at"] for record in approved),"page_records":ids}
    return None


def inspect(doc, revision):
    reviews = doc["review"]
    statuses = {}
    chapters = {}
    for chapter in doc["chapters"]:
        for page in chapter["pages"]:
            old = reviews["pages"].get(page["id"])
            current = page_version(page)
            status = "confirmed" if old and old["sha256"] == current else ("stale" if old else "pending")
            statuses[page["id"]] = {"sha256": current, "status": "discussion" if page_pending(doc,page["id"]) else status}
        old = reviews["chapters"].get(chapter["id"])
        current = chapter_version(chapter)
        matched = chapter_receipt(doc,chapter)
        chapters[chapter["id"]] = {"sha256": current, "status": "confirmed" if matched else ("stale" if old else "pending")}
    return {"document": doc, "revision": revision, "pages": statuses, "chapters": chapters}


def update(doc, action):
    review = doc["review"]
    name = action.get("action")
    target = action.get("id")
    chapter_map = {chapter["id"]:chapter for chapter in doc["chapters"]}
    page_map = {page["id"]:page for chapter in doc["chapters"] for page in chapter["pages"]}
    timestamp = now()
    if name == "save":
        page = page_map[target]
        fields = action.get("fields", {})
        if set(fields) != set(FIELDS) or not all(isinstance(text, str) for text in fields.values()) or not fields["title"].strip():
            raise ValueError("标题、正文和讲稿格式不正确")
        before = {key:page[key] for key in FIELDS}
        if before != fields:
            review["history"].append({"page_id":target,"before":before,"sha256":page_version(page),"at":timestamp})
        page.update(fields)
    elif name == "note":
        page = page_map[target]
        field, start, end, quote = (action.get(k) for k in ("field","start","end","quote"))
        if field not in FIELDS or type(start) is not int or type(end) is not int or not 0 <= start <= end <= len(page[field]):
            raise ValueError("选区无效")
        if quote != page[field][start:end]:
            raise ValueError("引文已变化，请重新选中文字")
        text = action.get("text", "").strip()
        if not text:
            raise ValueError("批注内容为空")
        review["threads"].append({"id":token_urlsafe(10), "page_id":target, "sha256":page_version(page),
            "field":field, "start":start, "end":end, "quote":quote, "messages":[{"author":doc["owner"], "text":text, "at":timestamp}]})
        review["pages"].pop(target, None)
        for chapter in doc["chapters"]:
            if page in chapter["pages"]:
                review["chapters"].pop(chapter["id"], None)
                break
    elif name in ("reply", "resolve"):
        thread = next((record for record in review["threads"] if record["id"]==target), None)
        if thread is None or thread.get("resolved_at"):
            raise ValueError("批注不存在或已结案")
        if name == "resolve":
            thread["resolved_at"] = timestamp
        else:
            message = action.get("text", "").strip()
            author = action.get("author", "制作者").strip()
            if not message or not author:
                raise ValueError("回复需要署名及内容")
            thread["messages"].append({"author":author,"text":message,"at":timestamp})
    elif name in ("confirm_page", "confirm_chapter"):
        approved = (chapter_map[target]["pages"] if name=="confirm_chapter" else [page_map[target]])
        if any(page_pending(doc,page["id"]) for page in approved):
            raise ValueError("请先核对待处理批注")
        for page in approved:
            review["pages"][page["id"]] = {"sha256":page_version(page),"record_id":token_urlsafe(10),"at":timestamp}
        if name == "confirm_chapter":
            review["chapters"][target] = {"sha256":chapter_version(chapter_map[target]),"record_id":token_urlsafe(10),"at":timestamp}
    else:
        raise ValueError("不支持的操作")


def frozen(doc):
    state = inspect(doc,"")
    if any(ch["status"]!="confirmed" for ch in state["chapters"].values()):
        raise ValueError("全部章节确认后才能下载冻结母稿")
    snapshot = {"project_id":doc["project_id"], "title":doc["title"], "chapters":doc["chapters"]}
    receipts = {chapter["id"]:chapter_receipt(doc,chapter) for chapter in doc["chapters"]}
    mark = digest(snapshot)
    pages = [{"slide_id":page["id"],"content_sha256":page_version(page)}
             for chapter in doc["chapters"] for page in chapter["pages"]]
    return {"schema":"slide-master/project-v1","project_id":doc["project_id"],"task_mode":doc.get("task_mode","standalone_module"),"owner":doc["owner"],
            "content":{"freeze_id":doc["project_id"]+"-"+mark[:12],"sha256":mark,"approved":True,
            "approved_by":doc["owner"],"approved_sha256":mark,"record_id":digest(receipts)},
            "pages":pages,"snapshot":snapshot,"chapter_records":receipts}


def save(path, doc, expected_revision):
    with NamedTemporaryFile(dir=path.parent, prefix=path.stem+".", suffix=".pending", delete=False) as stream:
        temp = Path(stream.name)
        stream.write(encode(doc))
    try:
        if sha256(path.read_bytes()).hexdigest()!=expected_revision:
            raise ValueError("磁盘版本已更新，当前输入保留")
        os.replace(temp,path)
    finally:
        temp.unlink(missing_ok=True)


def serve(path, port, open_browser=False):
    path = path.resolve(strict=True)
    read(path)
    token = token_urlsafe(32)
    lock = Lock()
    template = ASSET.read_text(encoding="utf-8").replace("%%TOKEN%%",token).encode("utf-8")

    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*_):
            pass

        def send_body(self,status,body,kind="application/json; charset=utf-8",filename=None):
            self.send_response(status)
            self.send_header("Content-Type",kind)
            self.send_header("Content-Length",str(len(body)))
            self.send_header("Cache-Control","no-store")
            self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("X-Frame-Options","DENY")
            if filename:
                self.send_header("Content-Disposition",f'attachment; filename="{filename}"')
            self.end_headers()
            self.wfile.write(body)

        def local(self):
            host=f"127.0.0.1:{self.server.server_port}"
            origin=self.headers.get("Origin")
            return self.headers.get("Host")==host and (not origin or origin=="http://"+host)

        def do_GET(self):
            if not self.local():
                return self.send_body(403,encode({"error":"仅本机工作台可用"}))
            if self.path=="/":
                return self.send_body(200,template,"text/html; charset=utf-8")
            if self.path not in ("/state","/freeze"):
                return self.send_body(404,encode({"error":"入口不存在"}))
            try:
                with lock:
                    doc, revision = read(path)
                    if self.path=="/freeze":
                        return self.send_body(200,encode(frozen(doc)),filename="frozen-manuscript.json")
                    self.send_body(200,encode(inspect(doc,revision)))
            except (OSError, ValueError, TypeError, KeyError) as exc:
                self.send_body(409,encode({"error":str(exc)}))

        def do_POST(self):
            if self.path!="/action" or not self.local() or not compare_digest(self.headers.get("X-Workbench-Token",""),token):
                return self.send_body(403,encode({"error":"会话已失效，请重新打开工作台"}))
            try:
                length=int(self.headers.get("Content-Length","0"))
                if not 0<length<=LIMIT:
                    return self.send_body(413,encode({"error":"请求太大或无内容"}))
                command=json.loads(self.rfile.read(length))
                if not isinstance(command,dict):
                    raise ValueError("操作格式不正确")
                with lock:
                    doc, revision = read(path)
                    if command.get("revision")!=revision:
                        return self.send_body(409,encode({"error":"文件已更新。当前输入保留，确认新版后再保存。"}))
                    update(doc,command)
                    save(path,doc,revision)
                    updated, revision = read(path)
                    self.send_body(200,encode(inspect(updated,revision)))
            except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
                self.send_body(400,encode({"error":str(exc)}))

    with ThreadingHTTPServer(("127.0.0.1", port), Handler) as server:
        url=f"http://127.0.0.1:{server.server_port}/"
        print(url,flush=True)
        if open_browser:
            open_new_tab(url)
        server.serve_forever()


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("manuscript",type=Path)
    parser.add_argument("--port",type=int,default=0)
    parser.add_argument("--open",action="store_true")
    config=parser.parse_args()
    serve(config.manuscript,config.port,config.open)
