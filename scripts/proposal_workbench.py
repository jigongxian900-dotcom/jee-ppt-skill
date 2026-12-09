"""Serve a local manuscript, rendered slides and versioned presentation review."""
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
from threading import Lock, BoundedSemaphore
from time import monotonic, sleep
from urllib.parse import parse_qs, urlsplit
from webbrowser import open_new_tab
from workbench_versions import keep, version, versions
from grill_me_lite import action as lite_action, view as lite_view, gate as lite_gate
from outline_review import action as outline_action, state as outline_state
from workbench_media import (
    MIME, RenderedDeck, notes_markdown, offline_presenter, pptx_with_notes,
    screen_version, validate_region,
)


SCHEMA = "slide-master/manuscript-v1"
ASSET = Path(__file__).resolve().parents[1] / "assets/proposal-workbench.html"
FIELDS = ("title", "body", "notes")
EDITABLE = (*FIELDS, "guide", "notes_en")
LIMIT = 1_000_000


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def digest(value):
    return sha256(encode(value)).hexdigest()


def page_version(page):
    copy = {key: page[key] for key in ("id", *FIELDS)}
    copy.update({key: page[key] for key in ("guide", "notes_en") if page.get(key)})
    return digest(copy)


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
            if any(not isinstance(page.get(key, ""), str) for key in EDITABLE):
                raise ValueError("讲稿和讲解稿需要使用文字")
            cues = page.get("cues", [])
            if not isinstance(cues, list):
                raise ValueError("讲解步骤需要按播放顺序填写")
            for cue in cues:
                if not isinstance(cue, dict) or not isinstance(cue.get("label"), str) or not cue["label"].strip():
                    raise ValueError("讲解步骤缺少提示文字")
                validate_region(cue.get("region"))
    doc.setdefault("review", {})
    for key, empty in (("threads", []), ("pages", {}), ("chapters", {}), ("history", []), ("visual", {})):
        doc["review"].setdefault(key, empty)
    return doc, sha256(raw).hexdigest()


def page_pending(doc, page_id, visual=False):
    return any(
        thread["page_id"] == page_id and not thread.get("resolved_at")
        and (thread.get("kind") == "visual") == visual
        for thread in doc["review"]["threads"]
    )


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


def copy_batch(doc):
    """The exact visible pending manuscript revisions, never a visual approval."""
    lite, outline = lite_view(doc), outline_state(doc)
    pending, blocked = [], []
    for ch in doc["chapters"]:
        for p in ch["pages"]:
            pid = p["id"]
            current = page_version(p)
            receipt = doc["review"]["pages"].get(pid, {})
            if page_pending(doc, pid):
                blocked.append(pid)
            elif receipt.get("sha256") != current:
                pending.append({"id": pid, "chapter": ch["title"], "sha256": current})
    mark = digest([doc["project_id"], doc["owner"], [chapter_version(ch) for ch in doc["chapters"]],
                   lite.get("brief_sha256") if lite else None,
                   outline.get("sha256") if outline else None, pending])
    return {"pending": pending, "blocked": blocked, "sha256": mark,
            "ready": bool(pending and not blocked and (lite is None or lite["brief_confirmed"])
                          and (outline is None or outline["approved"]))}


def keep_page_confirmation(review, page, timestamp):
    pid, mark = page["id"], page_version(page)
    prior = review["pages"].get(pid)
    if not prior or prior["sha256"] != mark:
        review["pages"][pid] = {"sha256":mark,"record_id":token_urlsafe(10),"at":timestamp}


def inspect(doc, revision, previews=None, pptx=False):
    reviews = doc["review"]
    statuses = {}
    chapters = {}
    visual = {}
    for chapter in doc["chapters"]:
        for page in chapter["pages"]:
            old = reviews["pages"].get(page["id"])
            current = page_version(page)
            status = "confirmed" if old and old["sha256"] == current else ("stale" if old else "pending")
            statuses[page["id"]] = {"sha256": current, "status": "discussion" if page_pending(doc,page["id"]) else status}
            render = (previews or {}).get(page["id"])
            if render:
                approved = reviews.get("visual", {}).get(page["id"], {})
                fresh = screen_version(page) == render["screen_sha256"]
                if not fresh:
                    view_status = "outdated"
                elif page_pending(doc, page["id"], visual=True):
                    view_status = "discussion"
                elif approved.get("sha256") == render["sha256"] and approved.get("screen_sha256") == render["screen_sha256"]:
                    view_status = "confirmed"
                else:
                    view_status = "stale" if approved else "pending"
                visual[page["id"]] = {**render, "status": view_status}
        old = reviews["chapters"].get(chapter["id"])
        current = chapter_version(chapter)
        matched = chapter_receipt(doc,chapter)
        chapters[chapter["id"]] = {"sha256": current, "status": "confirmed" if matched else ("stale" if old else "pending")}
    return {"document": doc, "revision": revision, "pages": statuses, "chapters": chapters,
            "visual": visual, "render_revision": digest(visual), "has_pptx": pptx, "lite": lite_view(doc), "outline": outline_state(doc), "copy_batch": copy_batch(doc)}


def update(doc, action, previews=None):
    review = doc["review"]
    name = action.get("action")
    target = action.get("id")
    chapter_map = {chapter["id"]:chapter for chapter in doc["chapters"]}
    page_map = {page["id"]:page for chapter in doc["chapters"] for page in chapter["pages"]}
    timestamp = now()
    if name in {"lite_decide","lite_confirm_brief"}:
        lite_action(doc, action, timestamp)
        return
    if name in {"outline_decide","outline_confirm","outline_edit_strategy","outline_edit_chapter"}:
        outline_action(doc, action, timestamp)
        return
    if name == "save":
        page = page_map[target]
        fields = action.get("fields", {})
        if (not isinstance(fields, dict) or not set(FIELDS) <= set(fields) <= set(EDITABLE)
                or not all(isinstance(value, str) for value in fields.values()) or not fields["title"].strip()):
            raise ValueError("标题、正文和讲稿格式不正确")
        before = {key: page.get(key, "") for key in fields}
        if before != fields:
            review["history"].append({"page_id":target,"before":before,"sha256":page_version(page),"at":timestamp})
            page.update(fields)
    elif name in ("note_visual", "confirm_visual", "add_cue"):
        page = page_map[target]
        render = (previews or {}).get(target)
        if not render or action.get("render_sha256") != render["sha256"]:
            raise ValueError("画面已换版，请重新看稿")
        if name == "note_visual":
            region = validate_region(action.get("region"))
            message = action.get("text", "").strip()
            if not message:
                raise ValueError("批注内容为空")
            review["threads"].append({"id": token_urlsafe(10), "page_id": target, "kind": "visual",
                "render_sha256": render["sha256"], "region": region,
                "messages": [{"author": doc["owner"], "text": message, "at": timestamp}]})
            review["visual"].pop(target, None)
        elif name == "confirm_visual":
            if screen_version(page) != render["screen_sha256"] or page_pending(doc, target, visual=True):
                raise ValueError("请同步当前画面并核对待处理的画面批注")
            review["visual"][target] = {"sha256": render["sha256"], "screen_sha256": render["screen_sha256"],
                                        "record_id": token_urlsafe(10), "at": timestamp}
        else:
            region = validate_region(action.get("region"))
            label = action.get("text", "").strip()
            if not label:
                raise ValueError("请为讲解步骤写一句提示")
            if screen_version(page) != render["screen_sha256"]:
                raise ValueError("请先同步当前上屏文案")
            cues = page.setdefault("cues", [])
            if cues and page.get("cue_render_sha256") != render["sha256"]:
                raise ValueError("请在讲解稿中移除旧版讲解步骤，再为新版框选")
            cues.append({"label": label, "region": region})
            page["cue_render_sha256"] = render["sha256"]
    elif name == "remove_cue":
        page = page_map[target]
        index = action.get("index")
        cues = page.get("cues", [])
        if type(index) is not int or not 0 <= index < len(cues):
            raise ValueError("讲解步骤不存在")
        del cues[index]
    elif name == "note":
        page = page_map[target]
        field, start, end, quote = (action.get(k) for k in ("field","start","end","quote"))
        if field not in EDITABLE or type(start) is not int or type(end) is not int or not 0 <= start <= end <= len(page.get(field, "")):
            raise ValueError("选区无效")
        if quote != page.get(field, "")[start:end]:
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
    elif name == "reanchor_visual":
        thread = next((record for record in review["threads"] if record["id"] == target), None)
        if not thread or thread.get("kind") != "visual" or thread.get("resolved_at"):
            raise ValueError("没有待核对的画面批注可重新定位")
        page_id = thread["page_id"]
        page = page_map[page_id]
        render = (previews or {}).get(page_id)
        old_sha = thread["render_sha256"]
        if (not render or screen_version(page) != render["screen_sha256"]
                or action.get("render_sha256") != render["sha256"]
                or action.get("previous_sha256") != old_sha or old_sha == render["sha256"]):
            raise ValueError("画面或批注版本已变，请重新框选")
        region = validate_region(action.get("region"))
        thread.setdefault("anchor_history", []).append(
            {"render_sha256": old_sha, "region": thread["region"], "replaced_at": timestamp}
        )
        thread.update(render_sha256=render["sha256"], region=region)
        review["visual"].pop(page_id, None)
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
    elif name == "confirm_copy_batch":
        batch = copy_batch(doc)
        if not batch["ready"] or action.get("copy_batch_sha256") != batch["sha256"]:
            raise ValueError("待确认文案或前置状态已变，请重新查看清单")
        for item in batch["pending"]:
            keep_page_confirmation(review, page_map[item["id"]], timestamp)
    elif name in ("confirm_page", "confirm_chapter"):
        approved = (chapter_map[target]["pages"] if name=="confirm_chapter" else [page_map[target]])
        if any(page_pending(doc,page["id"]) for page in approved):
            raise ValueError("请先核对待处理批注")
        for page in approved:
            keep_page_confirmation(review, page, timestamp)
        if name == "confirm_chapter":
            chapter = chapter_map[target]
            prior = review["chapters"].get(target)
            current = chapter_version(chapter)
            if not prior or prior["sha256"] != current:
                review["chapters"][target] = {"sha256":current,"record_id":token_urlsafe(10),"at":timestamp}
    else:
        raise ValueError("不支持的操作")


def frozen(doc):
    lite = lite_gate(doc)
    outline = outline_state(doc)
    if outline is not None and not outline["approved"]:
        raise ValueError("先确认当前大纲，再冻结母稿")
    state = inspect(doc,"")
    if any(ch["status"]!="confirmed" for ch in state["chapters"].values()):
        raise ValueError("全部章节确认后才能下载冻结母稿")
    snapshot = {"project_id":doc["project_id"], "title":doc["title"], "chapters":doc["chapters"], **({"grill_me_lite":lite} if lite else {})}
    if outline is not None:
        snapshot["outline_review"] = outline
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
        previous = path.read_bytes()
        if sha256(previous).hexdigest()!=expected_revision:
            raise ValueError("磁盘版本已更新，当前输入保留")
        keep(path, previous)
        keep(path, temp.read_bytes())
        if sha256(path.read_bytes()).hexdigest()!=expected_revision:
            raise ValueError("记录版本时磁盘已更新，保留原文件和当前输入")
        os.replace(temp,path)
    finally:
        temp.unlink(missing_ok=True)


def serve(path, port, open_browser=False, deck_dir=None, owner="审阅者", authored_stage=None):
    rendered = RenderedDeck(deck_dir) if deck_dir else None
    if authored_stage:
        if not rendered:
            raise ValueError("绑定动效 HTML 时请同时指定制作目录")
        authored_stage = authored_stage.resolve(strict=True)
    if rendered and not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(encode(rendered.draft(owner)))
    path = path.resolve(strict=True)
    read(path)
    token = token_urlsafe(32)
    lock = Lock()
    feeds = BoundedSemaphore(8)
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
            if kind == MIME[".svg"]:
                self.send_header("Content-Security-Policy", "sandbox; default-src 'none'; img-src data:")
            if filename:
                self.send_header("Content-Disposition",f'attachment; filename="{filename}"')
            self.end_headers()
            self.wfile.write(body)

        def local(self):
            host=f"127.0.0.1:{self.server.server_port}"
            origin=self.headers.get("Origin")
            return self.headers.get("Host")==host and (not origin or origin=="http://"+host)

        def feed(self):
            if self.headers.get("Sec-Fetch-Site") not in (None,"same-origin","none"):
                return self.send_body(403,encode({"error":"仅本机工作台可用"}))
            if not feeds.acquire(blocking=False):
                return self.send_body(503,encode({"error":"请使用自动轮询"}))
            try:
                self.connection.settimeout(4)
                self.send_response(200)
                self.send_header("Content-Type","text/event-stream; charset=utf-8")
                self.send_header("Cache-Control","no-store")
                self.send_header("Connection","close")
                self.end_headers()
                last = None
                deadline = monotonic()+35
                heartbeat = monotonic()
                while monotonic()<deadline:
                    try:
                        doc, version_id = read(path)
                        status = {"revision":version_id}
                    except (OSError, ValueError, UnicodeError):
                        status = None
                    if status and status!=last:
                        self.wfile.write(b"event: manuscript\ndata: "+encode(status)+b"\n\n")
                        self.wfile.flush()
                        last=status
                        heartbeat=monotonic()
                    elif monotonic()-heartbeat>=5:
                        self.wfile.write(b": alive\n\n")
                        self.wfile.flush()
                        heartbeat=monotonic()
                    sleep(.45)
            except OSError:
                pass
            finally:
                feeds.release()

        def do_GET(self):
            if not self.local():
                return self.send_body(403,encode({"error":"仅本机工作台可用"}))
            request = urlsplit(self.path)
            route = request.path
            if route=="/events":
                return self.feed()
            if route=="/":
                return self.send_body(200,template,"text/html; charset=utf-8")
            if route not in ("/state", "/freeze", "/preview", "/notes", "/presenter", "/notes-pptx", "/versions", "/version"):
                return self.send_body(404,encode({"error":"入口不存在"}))
            try:
                with lock:
                    doc, revision = read(path)
                    if route=="/versions":
                        return self.send_body(200,encode({"versions":versions(path),"active":revision}))
                    if route=="/version":
                        key=parse_qs(request.query).get("sha",[""])[0]
                        return self.send_body(200,version(path,key),filename="manuscript-"+key[:12]+".json")
                    if route=="/freeze":
                        return self.send_body(200,encode(frozen(doc)),filename="frozen-manuscript.json")
                    if route=="/notes":
                        return self.send_body(200, notes_markdown(doc), "text/markdown; charset=utf-8", "speaker-notes.md")
                    if route=="/presenter" and rendered:
                        filename = None if parse_qs(request.query).get("play") == ["1"] else "presenter.html"
                        stage = authored_stage if filename else None
                        return self.send_body(200, offline_presenter(rendered, doc, stage), "text/html; charset=utf-8", filename)
                    if route=="/notes-pptx" and rendered:
                        return self.send_body(200, pptx_with_notes(rendered, doc),
                            "application/vnd.openxmlformats-officedocument.presentationml.presentation", "with-speaker-notes.pptx")
                    previews, pptx = rendered.previews() if rendered else ({}, False)
                    if route=="/preview" and rendered:
                        key = parse_qs(request.query)
                        render = previews.get(key.get("page", [""])[0])
                        if not render or render["sha256"] != key.get("v", [""])[0]:
                            return self.send_body(404, encode({"error":"画面已更新或尚未生成"}))
                        image = rendered.file(render["file"])
                        data = image.read_bytes()
                        if sha256(data).hexdigest() != render["sha256"]:
                            raise ValueError("画面已更新，请重新载入")
                        return self.send_body(200, data, MIME[image.suffix])
                    if route != "/state":
                        return self.send_body(404, encode({"error":"尚未绑定制作目录"}))
                    self.send_body(200,encode(inspect(doc,revision,previews,pptx)))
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
                    previews, pptx = rendered.previews() if rendered else ({}, False)
                    update(doc,command,previews)
                    save(path,doc,revision)
                    updated, revision = read(path)
                    self.send_body(200,encode(inspect(updated,revision,previews,pptx)))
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
    parser.add_argument("--deck", type=Path, help="Jee PPT 制作目录。母稿不存在时从当前页序创建。")
    parser.add_argument("--owner", default="审阅者", help="新建母稿的确认人名称")
    parser.add_argument("--stage", type=Path, help="将本项目的离线动效 HTML 与当前讲稿一起下载")
    config=parser.parse_args()
    serve(config.manuscript,config.port,config.open,config.deck,config.owner,config.stage)
