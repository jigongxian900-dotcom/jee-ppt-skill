#!/usr/bin/env python3
"""Attach Slide-Master's explicit HTML editing layer without redesigning a deck."""
from __future__ import annotations

import argparse
import base64
import hashlib
import html
from html.parser import HTMLParser
import json
import math
import mimetypes
import os
from pathlib import Path
import re
import sys
import tempfile
from urllib.parse import unquote, unquote_to_bytes, urlsplit

ASSETS = Path(__file__).resolve().parents[1] / "assets" / "html-editable"
VOID = set("area base br col embed hr img input link meta param source track wbr".split())
BOUND = {"data-bound", "data-source-id", "data-binding"}
RESERVED = {"sm-editable-config", "sm-editable-runtime", "sm-editable-style", "sm-editable-license", "sm-chart-runtime", "sm-object-runtime"}
MAX_RESOURCE_BYTES = 32 * 1024 * 1024
CSS_TOKEN = re.compile(
    r"""/\*.*?\*/|@import\s+(?:url\(\s*(?:"[^"]*"|'[^']*'|[^)]*)\s*\)|"[^"]*"|'[^']*')\s*[^;]*;|url\(\s*(?:"[^"]*"|'[^']*'|[^)]*)\s*\)|"[^"]*"|'[^']*'""",
    re.I | re.S,
)
DYNAMIC_JS = re.compile(
    r"\b(?:fetch|importScripts)\s*\(|\b(?:XMLHttpRequest|WebSocket|EventSource)\b"
    r"|\bnew\s+(?:Worker|SharedWorker)\s*\(|\bimport\s*\("
    r"|\b(?:import|export)\s+[^;\n]*\bfrom\s*['\"]",
    re.M,
)


class PackagingError(ValueError):
    pass


def require(ok, message):
    if not ok:
        raise PackagingError(message)


def utf8(path):
    try:
        return path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as exc:
        raise PackagingError(f"无法读取 UTF-8 文件 {path}: {exc}") from exc


def render_tag(tag, attrs, closing=False):
    attributes = "".join(
        " " + key if value is None else f' {key}="{html.escape(str(value), quote=True)}"'
        for key, value in attrs.items()
    )
    return f"<{tag}{attributes}{' /' if closing else ''}>"


class Document(HTMLParser):
    """Keep original byte-for-byte text except explicitly patched resource tags."""
    def __init__(self, source):
        super().__init__(convert_charrefs=False)
        self.source = source
        self.offsets = [0]
        self.offsets.extend(m.end() for m in re.finditer("\n", source))
        self.nodes, self.stack, self.closes = [], [], {}
        self.feed(source)
        self.close()

    def source_offset(self):
        line, column = self.getpos()
        return self.offsets[line - 1] + column

    def start(self, tag, attrs, self_closing):
        raw = self.get_starttag_text()
        names = [k for k, _ in attrs]
        require(len(names) == len(set(names)), f"<{tag}> 有重复属性，请先修复 HTML。")
        node = {"tag": tag, "attrs": dict(attrs), "start": self.source_offset(),
                "end": self.source_offset() + len(raw), "parent": self.stack[-1] if self.stack else None,
                "self_closing": self_closing}
        self.nodes.append(node)
        if tag not in VOID and not self_closing:
            self.stack.append(node)

    def handle_starttag(self, tag, attrs):
        self.start(tag, attrs, False)

    def handle_startendtag(self, tag, attrs):
        self.start(tag, attrs, True)

    def handle_endtag(self, tag):
        pos = self.source_offset()
        if tag in ("head", "body", "html"):
            self.closes[tag] = pos
        for index in range(len(self.stack) - 1, -1, -1):
            node = self.stack[index]
            if node["tag"] == tag:
                node["content_end"] = pos
                del self.stack[index:]
                break

    @staticmethod
    def ancestors(node):
        while node is not None:
            yield node
            node = node["parent"]

    def validate_contract(self):
        roots = [n for n in self.nodes if n["tag"] == "html"]
        require(len(roots) == 1 and "head" in self.closes and "body" in self.closes,
                "请输入含显式 html、head、body 及结束标签的完整 HTML。")
        require(self.closes["head"] < self.closes["body"], "head/body 标签顺序无效。")
        require(not any(n["attrs"].get("id") in RESERVED or
                        "data-sm-editor-chrome" in n["attrs"] for n in self.nodes),
                "输入已含 HTML 编辑层；请使用未注入的主稿，避免重复运行时。")
        decks = [n for n in self.nodes if n["attrs"].get("id") == "deck"]
        require(len(decks) == 1 and "slides-offset" in (decks[0]["attrs"].get("class") or "").split(),
                "需要唯一 #deck.slides-offset 容器。")
        deck = decks[0]
        pages = [n for n in self.nodes if n["parent"] is deck and n["tag"] == "section"
                 and "slide" in (n["attrs"].get("class") or "").split()]
        require(pages, "需要 #deck.slides-offset > section.slide。")
        page_ids = [n["attrs"].get("data-page-id", "") for n in pages]
        require(all(x and not re.search(r"\s", x) for x in page_ids)
                and len(page_ids) == len(set(page_ids)), "每页 data-page-id 必须非空、无空白且唯一。")
        slots = [n for n in self.nodes if "data-edit-slot" in n["attrs"]]
        require(slots, "没有 data-edit-slot；请先显式标记允许编辑的 HTML 对象。")
        slot_ids = [n["attrs"]["data-edit-slot"] or "" for n in slots]
        require(all(x and not re.search(r"\s", x) for x in slot_ids)
                and len(slot_ids) == len(set(slot_ids)), "data-edit-slot 必须在全稿唯一、非空且无空白。")
        for node in slots:
            attrs = node["attrs"]
            identity = attrs["data-edit-slot"]
            lineage = list(self.ancestors(node))
            require(any(p in lineage for p in pages), f"槽位 {identity} 不在 slide 内。")
            require(not any(a["tag"] in ("svg", "canvas", "script", "style") for a in lineage),
                    f"槽位 {identity} 不是可编辑 HTML；SVG/canvas 请走原数据或独立制作流程。")
            kind = attrs.get("data-slot-type")
            require(kind in ("text", "image", "metric", "table-cell", "chart", "shape"),
                    f"槽位 {identity} 需要 data-slot-type=text/image/metric/table-cell/chart/shape。")
            require(kind != "chart" or bool(attrs.get("data-sm-chart")), f"图表槽位 {identity} 缺少 data-sm-chart。")
            require(kind != "image" or node["tag"] == "img", f"图片槽位 {identity} 必须标在 img 上。")
            require(kind != "table-cell" or node["tag"] in ("td", "th"),
                    f"表格槽位 {identity} 必须标在真实 td/th 上。")
            require(not any("data-edit-slot" in a["attrs"] for a in lineage[1:]),
                    f"槽位 {identity} 嵌套在另一槽位中；只标独立对象。")
            bound = any(BOUND.intersection(a["attrs"]) for a in lineage)
            locked = any(a["attrs"].get("data-edit-locked") == "true" for a in lineage)
            require(not bound or locked,
                    f"绑定数据槽位 {identity} 必须 data-edit-locked=\"true\"，或移除编辑标记并从原数据重算。")
        charts = [n for n in self.nodes if "data-sm-chart" in n["attrs"]]
        chart_ids = [n["attrs"]["data-sm-chart"] for n in charts]
        require(all(x and not re.search(r"\s", x) for x in chart_ids) and len(chart_ids) == len(set(chart_ids)),
                "data-sm-chart 必须全稿唯一、非空且无空白。")
        for chart in charts:
            require(chart in slots and chart["attrs"].get("data-slot-type") == "chart",
                    "每个 data-sm-chart 须声明独立 chart 编辑槽位。")
            models = [n for n in self.nodes if n["parent"] is chart and n["tag"] == "script"
                      and "data-sm-chart-model" in n["attrs"] and n["attrs"].get("type") == "application/json"]
            require(len(models) == 1, f"图表 {chart['attrs']['data-sm-chart']} 需要一个直接子级 JSON 模型。")
            node = models[0]
            try:
                model = json.loads(self.source[node["end"]:node.get("content_end", node["end"])],
                                   parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))
            except (ValueError, TypeError) as exc:
                raise PackagingError("图表模型不是有效有限数值 JSON。") from exc
            require(isinstance(model, dict) and model.get("schema") == 1 and
                    model.get("type") in ("bar", "line", "donut"), "图表需要 schema=1 和 bar/line/donut 类型。")
            cats, series = model.get("categories"), model.get("series")
            require(isinstance(cats, list) and 1 <= len(cats) <= 24 and all(isinstance(x, str) and x.strip() for x in cats),
                    "图表类别需要 1–24 项非空文字。")
            require(isinstance(series, list) and 1 <= len(series) <= 6, "图表系列需要 1–6 项。")
            ids = []
            for item in series:
                require(isinstance(item, dict) and isinstance(item.get("id"), str) and item["id"].strip(),
                        "每个系列需要非空稳定 id。")
                ids.append(item["id"])
                values = item.get("values")
                require(isinstance(values, list) and len(values) == len(cats) and
                        all(isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) and abs(x) <= 1e15 for x in values),
                        "图表系列值须与类别等长，且全部为有限数值；缺失值不能冒充零。")
            require(len(ids) == len(set(ids)), "图表系列 id 不得重复。")
            if model["type"] == "donut":
                require(len(series) == 1 and all(x >= 0 for x in series[0]["values"]),
                        "环形图仅支持一个非负系列；请更换类型保留比较。")
        return roots[0], len(pages), len(slots)


class Resources:
    def __init__(self):
        self.embedded = set()

    @staticmethod
    def decode_data(value):
        match = re.match(r"^data:([^,]*),(.*)$", value, re.I | re.S)
        require(match, "无效 data URL：缺少逗号。")
        meta, payload = match.groups()
        media = (meta.split(";")[0] or "text/plain").lower()
        try:
            data = base64.b64decode(payload, validate=True) if re.search(r";base64$", meta, re.I) else unquote_to_bytes(payload)
        except (ValueError, TypeError) as exc:
            raise PackagingError("无效 data URL 编码。") from exc
        require(len(data) <= MAX_RESOURCE_BYTES, "单个 data 资源超过 32 MiB。")
        return media, data

    @staticmethod
    def local_path(value, base):
        require(value and not re.search(r"[\r\n\0]", value), "资源 URL 为空或含控制字符。")
        require(not value.startswith(("//", "\\\\")), f"不支持网络共享资源：{value[:160]}")
        if re.match(r"^[A-Za-z]:[/\\]", value):
            return Path(value).resolve(), ""
        parsed = urlsplit(value)
        require(parsed.scheme.lower() in ("", "file"),
                f"无法离线内嵌 {parsed.scheme or '未知'} 资源：{value[:160]}；请先提供本地资源。")
        require(not parsed.netloc or parsed.netloc.lower() == "localhost", "file URL 不得指向网络共享。")
        filename = unquote(parsed.path)
        if os.name == "nt" and re.match(r"^/[A-Za-z]:/", filename):
            filename = filename[1:]
        require(filename and not filename.startswith(("//", "\\\\")), f"本地资源路径无效：{value[:160]}")
        candidate = Path(filename)
        return (candidate if candidate.is_absolute() else base / candidate).resolve(), parsed.fragment

    @staticmethod
    def verify_svg(data, origin):
        text = data.decode("utf-8-sig")
        require(not re.search(r"<(?:script|foreignObject)\b|<!ENTITY|<!DOCTYPE", text, re.I),
                f"SVG 资源含脚本、外部实体或 foreignObject，不能直接打包：{origin}")
        refs = re.findall(r"(?:href|xlink:href)\s*=\s*['\"]([^'\"]+)['\"]", text, re.I)
        refs += [m.group(1).strip(" '\"") for m in re.finditer(r"url\(([^)]+)\)", text, re.I)]
        require(all(v.startswith("#") for v in refs),
                f"SVG 资源含嵌套资源引用，请先转为自包含 SVG：{origin}")
        require(not re.search(r"@import", text, re.I), f"SVG 含 CSS import：{origin}")

    def embed(self, value, base):
        value = value.strip()
        if value.startswith("#"):
            return value
        if value.lower().startswith("data:"):
            media, data = self.decode_data(value.split("#", 1)[0])
            if media == "image/svg+xml":
                self.verify_svg(data, "data:image/svg+xml")
            return value
        path, fragment = self.local_path(value, base)
        require(path.is_file(), f"找不到本地资源：{path}")
        require(path.stat().st_size <= MAX_RESOURCE_BYTES, f"资源超过 32 MiB：{path}")
        data = path.read_bytes()
        media = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        if path.suffix.lower() == ".svg":
            self.verify_svg(data, path)
        self.embedded.add(str(path))
        encoded = "data:" + media + ";base64," + base64.b64encode(data).decode("ascii")
        return encoded + ("#" + fragment if fragment else "")

    def text_resource(self, value, base):
        if value.lower().startswith("data:"):
            _, data = self.decode_data(value)
            try:
                return data.decode("utf-8-sig"), base, value[:80]
            except UnicodeError as exc:
                raise PackagingError("文本 data URL 必须为 UTF-8。") from exc
        path, fragment = self.local_path(value, base)
        require(not fragment, f"文本依赖不能含 URL fragment：{value}")
        text = utf8(path)
        self.embedded.add(str(path))
        return text, path.parent, str(path)

    def css(self, text, base, seen=()):
        require(not re.search(r"</style", text, re.I), "CSS 含 </style，不能安全内联。")
        require(not re.search(r"(?:-webkit-)?image-set\s*\(", text, re.I),
                "暂不打包 CSS image-set；请改为普通 url() 或先内嵌资源。")
        def rewrite(match):
            token = match.group()
            if token.startswith(("/*", '"', "'")):
                return token
            if token.lower().startswith("@import"):
                parsed = re.match(r"""@import\s+(url\(\s*(?:"[^"]*"|'[^']*'|[^)]*)\s*\)|"[^"]*"|'[^']*')\s*(.*);$""", token, re.I | re.S)
                require(parsed, "无法解析 CSS @import。")
                raw, media = parsed.groups()
                value = raw[raw.find("(")+1:-1].strip() if raw.lower().startswith("url(") else raw
                value = value.strip("'\"")
                imported, directory, identity = self.text_resource(value, base)
                require(identity not in seen, f"CSS @import 循环：{identity}")
                require(not re.search(r"\b(?:layer|supports)\b", media, re.I),
                        "CSS @import 的 layer/supports 暂不自动转换；请先合并样式。")
                imported = self.css(imported, directory, (*seen, identity))
                return "@media " + media.strip() + "{\n" + imported + "\n}" if media.strip() else imported
            value = token[token.find("(")+1:-1].strip().strip("'\"")
            require("\\" not in value, "CSS URL 含转义；请使用普通或百分号编码的本地路径。")
            return 'url("' + self.embed(value, base) + '")'
        return CSS_TOKEN.sub(rewrite, text)

    def srcset(self, value, base):
        require("data:" not in value.lower(), "输入 srcset 的 data URL 暂不自动拆分；请用单 src，或带描述符的本地图片候选。")
        result = []
        for part in value.split(","):
            tokens = part.strip().split()
            require(1 <= len(tokens) <= 2, "无法解析 srcset；本地路径有空格时请用 %20。")
            require(len(tokens) == 1 or re.fullmatch(r"(?:\d+(?:\.\d+)?x|\d+w)", tokens[1]),
                    f"无效 srcset 描述符：{part[:100]}")
            result.append(self.embed(tokens[0], base) + (" " + tokens[1] if len(tokens) == 2 else ""))
        return ", ".join(result)

    @staticmethod
    def check_js(text, origin):
        require(not DYNAMIC_JS.search(text),
                f"脚本含动态资源/模块加载，不能静态保证离线：{origin}；请先改成自包含经典脚本。")


def package(source, output, deck_id=None):
    source, output = Path(source).resolve(), Path(output).resolve()
    require(source.is_file() and source.suffix.lower() in (".html", ".htm"), "INPUT 必须是已存在的 HTML 文件。")
    require(source != output and not (output.exists() and os.path.samefile(source, output)),
            "INPUT 与 OUTPUT 必须是不同文件，禁止覆盖主稿。")
    require(output.suffix.lower() in (".html", ".htm"), "OUTPUT 必须以 .html 或 .htm 结尾。")
    text = utf8(source)
    document = Document(text)
    root, page_count, slot_count = document.validate_contract()
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    identity = deck_id or root["attrs"].get("data-deck-id") or "sm-" + hashlib.sha256(
        (str(source) + "\n" + digest).encode("utf-8")).hexdigest()[:20]
    require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,95}", identity),
            "deck-id 请使用 1–96 位字母、数字、点、下划线或连字符。")
    resources, patches = Resources(), []
    for node in document.nodes:
        tag, attrs = node["tag"], dict(node["attrs"])
        original = dict(attrs)
        require(not any(isinstance(value, str) and value.strip().lower().startswith("blob:")
                        for value in attrs.values()), "输入含临时 blob URL；请先保存为本地资源或 data URL。")
        require(tag not in ("base", "iframe", "object", "embed", "applet"),
                f"<{tag}> 不属于本单文件打包范围，请先转换或移除。")
        if tag == "meta":
            require((attrs.get("http-equiv") or "").lower() not in ("content-security-policy", "refresh"),
                    "输入含 CSP/refresh meta；请先显式适配后再接入编辑器。")
        if tag == "script":
            kind = (attrs.get("type") or "").lower()
            require(kind not in ("module", "importmap"), "ES modules/importmap 需要先离线构建，本命令不引入打包框架。")
            if "src" in attrs:
                code, _, origin = resources.text_resource(attrs["src"], source.parent)
                resources.check_js(code, origin)
                attrs["src"] = "data:text/javascript;base64," + base64.b64encode(code.encode("utf-8")).decode("ascii")
            elif kind in ("", "text/javascript", "application/javascript"):
                resources.check_js(text[node["end"]:node.get("content_end", node["end"])], "内联 script")
        elif tag == "style":
            end = node.get("content_end")
            require(end is not None, "style 缺少结束标签。")
            patches.append((node["end"], end, resources.css(text[node["end"]:end], source.parent)))
        elif tag == "link" and attrs.get("href"):
            rel = set((attrs.get("rel") or "").lower().split())
            if "stylesheet" in rel:
                require("alternate" not in rel and "disabled" not in attrs
                        and not any(k.startswith("on") for k in attrs),
                        "alternate/disabled/带加载事件的 stylesheet 需要先显式合并。")
                css, directory, origin = resources.text_resource(attrs["href"], source.parent)
                css = resources.css(css, directory, (origin,))
                keep = {k: v for k, v in attrs.items() if k in ("id", "media", "title", "nonce", "type")}
                patches.append((node["start"], node["end"], render_tag("style", keep) + css + "</style>"))
                continue
            elif rel.intersection({"icon", "apple-touch-icon", "mask-icon"}):
                attrs["href"] = resources.embed(attrs["href"], source.parent)
            else:
                raise PackagingError(f"不支持自动内嵌 link rel={' '.join(rel)}；请先去掉预加载/清单依赖。")
        if tag in ("img", "audio", "video", "source", "track", "input") and attrs.get("src"):
            attrs["src"] = resources.embed(attrs["src"], source.parent)
        if tag in ("img", "source") and attrs.get("srcset"):
            attrs["srcset"] = resources.srcset(attrs["srcset"], source.parent)
        if tag == "video" and attrs.get("poster"):
            attrs["poster"] = resources.embed(attrs["poster"], source.parent)
        if tag == "image":
            for key in ("href", "xlink:href"):
                if attrs.get(key):
                    attrs[key] = resources.embed(attrs[key], source.parent)
        if tag == "use":
            for key in ("href", "xlink:href"):
                require(not attrs.get(key) or attrs[key].startswith("#"), "SVG use 只支持本文件内 #id；请先内联符号。")
        if "style" in attrs:
            attrs["style"] = resources.css(attrs["style"], source.parent)
        if node is root:
            attrs["data-deck-id"] = identity
        if attrs != original:
            patches.append((node["start"], node["end"], render_tag(tag, attrs, node["self_closing"])))
    css = "\n".join(utf8(ASSETS / name) for name in ("editor.css", "chart-editor.css", "object-inspector.css"))
    runtime = utf8(ASSETS / "runtime.js")
    chart_runtime = utf8(ASSETS / "chart-editor.js")
    object_runtime = utf8(ASSETS / "object-inspector.js")
    chrome = utf8(ASSETS / "chrome.html")
    license_text = utf8(ASSETS / "LICENSE-source.txt")
    provenance = json.loads(utf8(ASSETS / "provenance.json"))
    require(not re.search(r"</style", css, re.I), "编辑器 CSS 含非法结束标签。")
    config = {"schema": "slide-master/html-editable/v1", "deckId": identity, "sourceSha256": digest}
    safe_json = lambda value: json.dumps(value, ensure_ascii=False).replace("<", "\\u003c")
    runtime = re.sub(r"</script", r"<\\/script", runtime, flags=re.I)
    chart_runtime = re.sub(r"</script", r"<\\/script", chart_runtime, flags=re.I)
    object_runtime = re.sub(r"</script", r"<\\/script", object_runtime, flags=re.I)
    head = '\n<style id="sm-editable-style">\n' + css + '\n</style>\n'
    body = (
        '\n<script id="sm-editable-config" type="application/json">' + safe_json(config) + '</script>\n'
        '<script id="sm-editable-license" type="application/json">' +
        safe_json({"license": license_text, "provenance": provenance}) + '</script>\n' +
        chrome + '\n<script id="sm-editable-runtime">\n' + runtime + '\n</script>\n' +
        '<script id="sm-chart-runtime">\n' + chart_runtime + '\n</script>\n' +
        '<script id="sm-object-runtime">\n' + object_runtime + '\n</script>\n'
    )
    patches += [(document.closes["head"], document.closes["head"], head),
                (document.closes["body"], document.closes["body"], body)]
    for start, end, replacement in sorted(patches, reverse=True):
        text = text[:start] + replacement + text[end:]
    output.parent.mkdir(parents=True, exist_ok=True)
    temp = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="", suffix=".html",
                                         dir=output.parent, delete=False) as stream:
            temp = Path(stream.name)
            stream.write(text)
        os.replace(temp, output)
    finally:
        if temp and temp.exists():
            temp.unlink()
    return {"status": "packaged", "output": str(output), "deck_id": identity,
            "pages": page_count, "slots": slot_count, "embedded_local_resources": len(resources.embedded),
            "source_sha256": digest, "output_sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
            "browser_acceptance": "not_run; verify actual download in a fresh offline browser context"}


def main():
    parser = argparse.ArgumentParser(description="为显式标记的 HTML 主稿接入 Slide-Master 编辑层。")
    parser.add_argument("input")
    parser.add_argument("--out", required=True)
    parser.add_argument("--deck-id")
    args = parser.parse_args()
    try:
        result = package(args.input, args.out, args.deck_id)
    except (PackagingError, OSError, UnicodeError, json.JSONDecodeError) as exc:
        print(json.dumps({"status": "error", "message": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
