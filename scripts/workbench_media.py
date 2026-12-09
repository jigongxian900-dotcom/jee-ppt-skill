"""Connect the manuscript workbench to existing Jee PPT production output."""
from __future__ import annotations

from base64 import b64encode
from hashlib import sha256
from io import BytesIO
import html
from html.parser import HTMLParser
import json
from pathlib import Path
from zipfile import ZipFile


ASSETS = Path(__file__).resolve().parents[1] / "assets"
MIME = {".png": "image/png", ".svg": "image/svg+xml"}


def payload(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def screen_version(page):
    return sha256(payload([page["title"], page["body"]]).encode("utf-8")).hexdigest()


def validate_region(region):
    if not isinstance(region, dict) or set(region) != {"x", "y", "w", "h"}:
        raise ValueError("框选需要位置与大小")
    x, y, w, h = (region[key] for key in ("x", "y", "w", "h"))
    if not all(type(value) in (int, float) and 0 <= value <= 1 for value in (x, y, w, h)):
        raise ValueError("框选必须在页面内")
    if not w or not h or x + w > 1.000001 or y + h > 1.000001:
        raise ValueError("框选必须在页面内")
    return region


def slide_copy(page):
    body = page.get("on_slide")
    if not isinstance(body, str):
        body = "\n".join(
            op["text"] for component in page.get("components", [])
            if component.get("type") == "primitives"
            for op in component.get("ops", [])
            if op.get("kind") == "text" and isinstance(op.get("text"), str)
        )
    return {"id": page["id"], "title": page["title"], "body": body, "notes": page.get("notes") or ""}


class RenderedDeck:
    def __init__(self, directory):
        self.root = Path(directory).resolve(strict=True)
        self.cache = {}
        self.source()

    def file(self, name):
        path = (self.root / name).resolve()
        if path.parent != self.root:
            raise ValueError("实渲文件必须在制作目录内")
        return path

    def cached(self, name, read, default=None):
        path = self.file(name)
        try:
            stat = path.stat()
        except FileNotFoundError:
            return default
        key = (stat.st_mtime_ns, stat.st_size)
        if name not in self.cache or self.cache[name][0] != key:
            self.cache[name] = (key, read(path.read_bytes()))
        return self.cache[name][1]

    def source(self):
        source = self.cached("source.json", json.loads)
        if not isinstance(source, dict) or not source.get("pages"):
            raise ValueError("制作目录缺少 Jee PPT 输出的 source.json")
        return source

    def draft(self, owner):
        source = self.source()
        chapters = []
        page_ids = {page["id"] for page in source["pages"]}
        for item in source["pages"]:
            section = item.get("section") or "逐页稿"
            if not isinstance(section, str):
                section = "逐页稿"
            if not chapters or section != chapters[-1]["title"]:
                chapter_id = "section-" + str(len(chapters) + 1)
                while chapter_id in page_ids:
                    chapter_id = "_" + chapter_id
                chapters.append({"id": chapter_id, "title": section, "pages": []})
            chapters[-1]["pages"].append(slide_copy(item))
        return {"schema": "slide-master/manuscript-v1", "project_id": self.root.name,
                "title": source.get("title") or "演示文稿", "owner": owner, "chapters": chapters}

    def previews(self):
        source = self.source()
        production = self.cached("production.json", json.loads, {})
        if production.get("status") == "building":
            return {}, False
        office = self.cached("office-render.json", json.loads, {})
        renders = office.get("render_hashes", {})
        current_office = bool(
            office.get("generation_id") and office["generation_id"] == production.get("generation_id")
            and office.get("pptx_sha256") == production.get("final_pptx_sha256")
            and office.get("page_count") == len(source["pages"])
        )
        previews = {}
        for index, page in enumerate(source["pages"], 1):
            name = f"office-{index}.png" if current_office else f"page-{index:02}.svg"
            digest = self.cached(name, lambda data: sha256(data).hexdigest())
            if current_office and (not digest or digest != renders.get(str(index))):
                name = f"page-{index:02}.svg"
                digest = self.cached(name, lambda data: sha256(data).hexdigest())
            if digest:
                previews[page["id"]] = {"file": name, "sha256": digest, "index": index,
                                       "screen_sha256": screen_version(slide_copy(page)),
                                       "kind": "PowerPoint" if name.endswith(".png") else "HTML"}
        pptx = self.cached("office-final.pptx", lambda data: sha256(data).hexdigest()) if current_office else None
        return previews, pptx is not None and pptx == office.get("pptx_sha256")


def ordered_pages(doc):
    return [slide for chapter in doc["chapters"] for slide in chapter["pages"]]


def notes_markdown(doc):
    output = [f"# {doc['title']}"]
    for index, page in enumerate(ordered_pages(doc), 1):
        output.extend(["", f"## {index:02}  {page['title']}", "", page["notes"]])
        if page.get("guide"):
            output.extend(["", "### 讲解稿", "", page["guide"]])
    return ("\n".join(output) + "\n").encode("utf-8")


def matched_pages(doc, previews):
    pages = ordered_pages(doc)
    if not pages or any(
        p["id"] not in previews or screen_version(p) != previews[p["id"]]["screen_sha256"]
        for p in pages
    ):
        raise ValueError("有页面还缺当前实渲，请同步上屏文案后再导出")
    return pages


def pptx_with_notes(rendered, doc):
    from pptx import Presentation

    previews, available = rendered.previews()
    if not available:
        raise ValueError("需要当前的 PowerPoint 实渲版本")
    pages = matched_pages(doc, previews)
    original = rendered.file("office-final.pptx").read_bytes()
    office = rendered.cached("office-render.json", json.loads, {})
    if sha256(original).hexdigest() != office.get("pptx_sha256"):
        raise ValueError("PowerPoint 版本已更新，请重新导出讲稿")
    prs = Presentation(BytesIO(original))
    if [slide.name for slide in prs.slides] != [p["id"] for p in pages]:
        raise ValueError("母稿页序与 PowerPoint 不一致")
    updates = {}
    added_part = False
    for slide, page in zip(prs.slides, pages, strict=True):
        text = page["notes"]
        if page.get("guide"):
            text += "\n\n讲解稿\n" + page["guide"]
        if not slide.has_notes_slide:
            if not text:
                continue
            added_part = True
        notes = slide.notes_slide
        if text != notes.notes_text_frame.text:
            notes.notes_text_frame.text = text
            updates[str(notes.part.partname).lstrip("/")] = notes.part.blob
    if not updates:
        return original
    output = BytesIO()
    if added_part:
        prs.save(output)
    else:
        # Existing notes can be replaced without reserializing slide or chart XML.
        with ZipFile(BytesIO(original)) as old, ZipFile(output, "w") as new:
            for member in old.infolist():
                data = updates[member.filename] if member.filename in updates else old.read(member)
                new.writestr(member, data)
    return output.getvalue()


class StageSlideOrder(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key == "data-sm-slide-id":
                self.ids.append(value)


def offline_presenter(rendered, doc, authored_stage=None):
    previews, _ = rendered.previews()
    pages = matched_pages(doc, previews)
    items = []
    for page in pages:
        record = previews[page["id"]]
        path = rendered.file(record["file"])
        data = path.read_bytes()
        if sha256(data).hexdigest() != record["sha256"]:
            raise ValueError("生成的画面已经更新，请重新打开")
        preview = "data:" + MIME[path.suffix] + ";base64," + b64encode(data).decode("ascii")
        notes = page["notes"]
        if page.get("guide"):
            notes += "\n\n讲解稿\n" + page["guide"]
        cues = page.get("cues", []) if page.get("cue_render_sha256") == record["sha256"] else []
        items.append({"id": page["id"], "title": page["title"], "preview": preview,
                      "notes": {"zh": notes, "en": page.get("notes_en", "")}, "cues": cues})
    width, height = rendered.source().get("size", [1600, 900])
    config = {"title": doc["title"], "slides": items, "aspect": width / height}
    if authored_stage is not None:
        from enable_speaker_console import attach_console

        raw = authored_stage.read_text(encoding="utf-8-sig")
        order = StageSlideOrder()
        order.feed(raw)
        if order.ids != [item["id"] for item in items]:
            raise ValueError("动效 HTML 的页 ID 或顺序与母稿不一致")
        sidecar = authored_stage.with_suffix(".motion.json")
        if sidecar.exists():
            lock = json.loads(sidecar.read_text(encoding="utf-8-sig"))
            pages_lock = {p["id"]:{k:previews[p["id"]][k] for k in ("screen_sha256","sha256")} for p in pages}
            if not isinstance(lock,dict) or lock.get("stage_sha256")!=sha256(authored_stage.read_bytes()).hexdigest() or lock.get("pages")!=pages_lock:
                raise ValueError("动效或上屏证据已换版，请重新生成并审核真实动效")
        config["bundle_id"] = sha256((raw+payload(config)).encode("utf-8")).hexdigest()[:16]
        return attach_console(raw, config).encode("utf-8")
    config["bundle_id"] = sha256(payload(config).encode("utf-8")).hexdigest()[:16]
    frame = (ASSETS / "workbench-presenter.html").read_text(encoding="utf-8")
    stage = (ASSETS / "workbench-presenter.js").read_text(encoding="utf-8")
    speaker = (ASSETS / "speaker-console.js").read_text(encoding="utf-8")
    body = frame.replace("%%TITLE%%", html.escape(doc["title"]))
    body = body.replace("%%PRESENTER_JS%%", stage).replace("%%SPEAKER_JS%%", speaker)
    return body.replace("%%CONFIG%%", payload(config).replace("<", "\\u003c")).encode("utf-8")
