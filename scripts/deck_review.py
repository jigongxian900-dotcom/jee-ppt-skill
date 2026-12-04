"""Build a portable, offline review surface from source JSON and Office PNGs.

This tool records human feedback. It neither judges visual quality nor approves a deck.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import struct
import zlib
from pathlib import Path


def _json(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def _load(value):
    return value if isinstance(value, dict) else json.loads(Path(value).read_text(encoding="utf-8-sig"))


def _list(value):
    return [] if value is None else value if isinstance(value, list) else [value]


def _source_page(value):
    """Qualified source pages are supported without conflating two documents."""
    if isinstance(value, dict):
        return _json([str(value.get("source_id", "")), str(value.get("page", value.get("source_page", "")))])
    return str(value)


def _flow_metadata(deck):
    flow = deck.get("deck_flow", {})
    rows = flow.get("pages", []) if isinstance(flow, dict) else flow if isinstance(flow, list) else []
    result = rows if isinstance(rows, dict) else {str(row.get("page_id", row.get("id", ""))): row for row in rows if isinstance(row, dict)}
    result = {str(k): dict(v) for k, v in result.items() if isinstance(v, dict)}
    if isinstance(flow, dict):
        for chapter in flow.get("chapters", []):
            if isinstance(chapter, dict):
                for pid in _list(chapter.get("page_ids")):
                    result.setdefault(str(pid), {}).setdefault("chapter", chapter.get("title", chapter.get("name", chapter.get("id", ""))))
    for row in result.values():
        # Aliases in flow metadata override either alias in the original page.
        if "layout" in row or "layout_name" in row:
            row["layout"] = row["layout_name"] = row.get("layout_name", row.get("layout"))
    return result


def _valid_png(data):
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        return False
    pos, chunks = 8, []
    while pos + 12 <= len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        end = pos + 12 + length
        if end > len(data):
            return False
        kind = data[pos + 4:pos + 8]
        content = data[pos + 8:pos + 8 + length]
        crc = struct.unpack(">I", data[pos + 8 + length:end])[0]
        if zlib.crc32(kind + content) & 0xffffffff != crc:
            return False
        if not chunks and (kind != b"IHDR" or length != 13 or not all(struct.unpack(">II", content[:8]))):
            return False
        chunks.append(kind)
        pos = end
        if kind == b"IEND":
            return length == 0 and pos == len(data) and b"IDAT" in chunks
    return False


def collect_renders(deck, render_dir):
    root = Path(render_dir)
    result = []
    for i, page in enumerate(deck.get("pages", []), 1):
        # Positional Office export is explicit. Never glob-and-sort lexically (1,10,2).
        candidates = [root / f"office-{i}.png", root / f"page-{i:02d}.png", root / f"page-{i}.png"]
        found = next((p for p in candidates if p.is_file()), None)
        item = {"page_id": str(page.get("id", "")), "index": i,
                "file": found.name if found else None, "render_sha256": None,
                "render_status": "missing", "data_url": None}
        if found:
            data = found.read_bytes()
            # A .png suffix alone is not evidence of a usable Office render.
            if _valid_png(data):
                item.update(render_sha256=hashlib.sha256(data).hexdigest(), render_status="available",
                            data_url="data:image/png;base64," + base64.b64encode(data).decode("ascii"))
            else:
                item["render_status"] = "invalid_png"
        result.append(item)
    return result


def normalize_reviews(reviews, renders, final_pptx_sha256=None):
    """Keep only actual nonblank comments and preserve their original render binding."""
    rows = reviews.get("reviews", []) if isinstance(reviews, dict) else _list(reviews)
    current = {r["page_id"]: r["render_sha256"] for r in renders}
    result = []
    for row in rows:
        if not isinstance(row, dict) or not str(row.get("comment", "")).strip():
            continue
        item = {k: row[k] for k in ("id", "page_id", "render_sha256", "comment", "shape_id", "created_at", "updated_at", "commitment_id", "final_pptx_sha256", "visual_review_status", "reviewer", "reviewed_at") if k in row}
        item["page_id"] = str(row.get("page_id", ""))
        item["comment"] = str(row["comment"]).strip()
        item["render_sha256"] = row.get("render_sha256")
        item["status"] = "resolved" if row.get("status") == "resolved" else "open"
        if not item.get("id"):
            identity = [item.get(k) for k in ("page_id", "render_sha256", "comment", "shape_id", "created_at")]
            item["id"] = "import-" + hashlib.sha256(_json(identity).encode()).hexdigest()[:24]
        item["stale"] = not current.get(item["page_id"]) or current[item["page_id"]] != item["render_sha256"]
        if row.get("commitment_id"):
            item["stale"] = item["stale"] or not final_pptx_sha256 or row.get("final_pptx_sha256") != final_pptx_sha256
        item["effective_status"] = "stale" if item["stale"] else item["status"]
        result.append(item)
    return result


def audit_design_commitments(deck, renders, reviews, final_pptx_sha256=None):
    """Validate bindings, never aesthetics. Human status is explicitly recorded, not inferred."""
    pages = {str(p.get("id")): p for p in deck.get("pages", [])}
    images = {r["page_id"]: r.get("render_sha256") for r in renders}
    rows = normalize_reviews(reviews or [], renders, final_pptx_sha256)
    commitments = deck.get("design_commitments", [])
    if not isinstance(commitments, list):
        return [{"machine_status": "fail", "errors": ["design_commitments must be a list"], "visual_review_status": "not_run"}]
    def ids(page):
        # Only renderable component/primitive IDs, not IDs inside data or metadata.
        result = []
        for c in page.get("components", []):
            result.append(str(c.get("id", "")))
            if c.get("type") == "primitives":
                result.extend(str(o.get("id", "")) for o in c.get("ops", []))
        return result
    out, seen = [], set()
    for c in commitments:
        if not isinstance(c, dict):
            out.append({"machine_status": "fail", "errors": ["commitment must be an object"], "visual_review_status": "not_run"}); continue
        cid, pid = str(c.get("id", "")), str(c.get("page_id", ""))
        objects = c.get("object_ids", [])
        errors = []
        if not cid or cid in seen: errors.append("missing or duplicate commitment id")
        seen.add(cid)
        if not str(c.get("statement", "")).strip(): errors.append("missing statement")
        if pid not in pages: errors.append("unknown page")
        available = ids(pages.get(pid, {}))
        if not isinstance(objects, list) or not objects: errors.append("object_ids must be a nonempty list")
        elif any(available.count(str(o)) != 1 for o in objects): errors.append("unknown or ambiguous object")
        if not images.get(pid): errors.append("missing final PNG")
        if not final_pptx_sha256: errors.append("missing final PPTX")
        explicit = [v for v in rows if v.get("commitment_id") == cid and v.get("page_id") == pid
                    and v.get("visual_review_status") in ("reviewed", "needs_revision")
                    and str(v.get("reviewer", "")).strip() and str(v.get("reviewed_at", "")).strip()]
        current = [v for v in explicit if not v["stale"]]
        # Conservatively retain any unresolved explicit needs_revision, rather than selecting by file order.
        state = "not_run" if errors else "needs_revision" if any(v["visual_review_status"] == "needs_revision" for v in current) else "reviewed" if current else "stale" if explicit else "not_run"
        out.append({"id": cid, "page_id": pid, "object_ids": objects, "statement": c.get("statement"),
                    "machine_refs": c.get("machine_refs", []), "machine_refs_status": "declared_not_executed_here",
                    "machine_scope": "source page/object declarations and artifact/review hash binding only",
                    "machine_status": "fail" if errors else "checked", "errors": errors,
                    "render_sha256": images.get(pid), "final_pptx_sha256": final_pptx_sha256,
                    "visual_review_status": state, "review_records": explicit,
                    "aesthetic_acceptance": "not_inferred"})
    return out


def audit_deck(deck, renders, reviews=None, final_pptx_sha256=None):
    pages = deck.get("pages", [])
    findings = []
    def finding(code, severity, message, **kwargs):
        findings.append(dict(code=code, severity=severity, message=message, **kwargs))
    if deck.get("schema") != "slide-master/v1":
        finding("unsupported_schema", "error", "Expected slide-master/v1.")
    if not pages:
        finding("no_pages", "error", "No pages supplied.")
    seen = set()
    sources = deck.get("sources", {})
    if isinstance(sources, list):
        sources = {str(s.get("id")): s for s in sources if isinstance(s, dict)}
    for page in pages:
        pid = str(page.get("id", ""))
        if not pid or pid in seen:
            finding("page_id_not_unique", "error", "Page IDs must be nonempty and unique.", page_id=pid)
        seen.add(pid)
        for sid in _list(page.get("source_ids")):
            if sid not in sources:
                finding("unknown_source_id", "error", "Declared source_id does not exist.", page_id=pid, source_id=sid)
    flow = deck.get("deck_flow", {})
    contract = deck.get("reading_contract", deck.get("reading_task_contract", {}))
    declarations = [deck.get("required_source_pages"), flow.get("required_source_pages") if isinstance(flow, dict) else None,
                    contract.get("required_source_pages") if isinstance(contract, dict) else None]
    required = {_source_page(p) for d in declarations for p in _list(d)}
    covered = {_source_page(p) for page in pages for key in ("source_page", "coverage_source_pages") for p in _list(page.get(key))}
    missing = sorted(required - covered)
    if missing:
        finding("source_page_coverage_missing", "error", "Required source-page declarations are missing from the deck.", source_pages=missing)
    metadata = _flow_metadata(deck)
    for a, b in zip(pages, pages[1:]):
        am = {**a, **metadata.get(str(a.get("id")), {})}
        bm = {**b, **metadata.get(str(b.get("id")), {})}
        same_group = bool(am.get("comparison_group")) and am.get("comparison_group") == bm.get("comparison_group")
        for field in ("layout", "density"):
            av = am.get(field, am.get("layout_name") if field == "layout" else None)
            bv = bm.get(field, bm.get("layout_name") if field == "layout" else None)
            if av is not None and av == bv and not same_group:
                finding("consecutive_" + field, "review", "Consecutive matching declarations: inspect rhythm in context; repetition is allowed.", page_ids=[str(a.get("id")), str(b.get("id"))], value=av)
    for render in renders:
        if render["render_status"] != "available":
            finding("render_" + render["render_status"], "error", "Actual PNG render is unavailable; visual review cannot be completed.", page_id=render["page_id"])
    normalized = normalize_reviews(reviews or [], renders, final_pptx_sha256)
    commitments = audit_design_commitments(deck, renders, reviews, final_pptx_sha256)
    for c in commitments:
        if c["machine_status"] == "fail":
            finding("design_commitment_binding_invalid", "error", "Design commitment binding is invalid.", commitment_id=c.get("id"), errors=c["errors"])
    stale = [r for r in normalized if r["stale"]]
    if stale:
        finding("stale_reviews", "review", "Feedback refers to a changed, missing or unknown render; previous resolution does not clear the current page.", count=len(stale))
    current_open = sum(r["effective_status"] == "open" for r in normalized)
    if current_open:
        finding("open_reviews", "review", "Actual feedback remains open on the current render.", count=current_open)
    return {"schema": "slide-master/deck-flow-audit/v1", "status": "fail" if any(f["severity"] == "error" for f in findings) else "review" if findings else "checked",
            "visual_acceptance": "not_run", "approval": "not_recorded",
            "final_pptx_sha256": final_pptx_sha256, "design_commitments": commitments,
            "coverage": {"scope": "declared_source_pages_only", "semantic_completeness": "not_assessed", "declared": bool(required),
                         "required_source_pages": sorted(required), "covered_source_pages": sorted(covered), "missing_source_pages": missing},
            "review_summary": {"actual_comments": len(normalized), "current_open": sum(r["effective_status"] == "open" for r in normalized),
                               "current_resolved": sum(r["effective_status"] == "resolved" for r in normalized), "stale": len(stale),
                               "status": "feedback_recorded" if normalized else "not_run"},
            "renders": [{k: v for k, v in r.items() if k != "data_url"} for r in renders], "findings": findings}


HTML = r'''<!doctype html>
<html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>整本审阅</title><style>
*{box-sizing:border-box}body{margin:0;background:#f5f5f3;color:#252525;font:14px/1.55 system-ui,"Microsoft YaHei",sans-serif}button,input,textarea,select{font:inherit}button{cursor:pointer;background:white;border:1px solid #bbb;padding:6px 11px}button:focus-visible,a:focus-visible{outline:3px solid #1e64b5}header{padding:17px 24px;background:#fff;border-bottom:1px solid #ccc;display:flex;gap:10px;align-items:center;flex-wrap:wrap}h1{font-size:20px;margin:0 20px 0 0}small,.muted{color:#666}.banner{padding:12px 24px;background:#fff5dc}.tools{padding:12px 24px;display:flex;gap:8px;flex-wrap:wrap}.workspace{display:grid;grid-template-columns:minmax(270px,1fr) minmax(450px,2.3fr) minmax(270px,1fr);gap:16px;padding:0 24px 24px}.overview{display:grid;grid-template-columns:1fr 1fr;gap:10px;align-content:start}.thumb{text-align:left;padding:8px;min-width:0}.thumb.active{border:2px solid #245f99}.thumb img{width:100%;display:block;aspect-ratio:auto 16/9;object-fit:contain;background:#eee}.thumb .label{display:block;overflow-wrap:anywhere;margin-top:5px}.thumb small{display:block}.viewer,.feedback{background:white;padding:16px;min-width:0;align-self:start;overflow-wrap:anywhere}.viewer img{width:100%;max-height:70vh;object-fit:contain;display:block;cursor:zoom-in}.large{display:none;position:fixed;inset:0;background:#fff;z-index:3;padding:18px;overflow:auto}.large img{width:100%;height:calc(100vh - 70px);object-fit:contain}.large.open{display:block}.missing{padding:35px 12px;background:#fff0e9;color:#8b3120}h2{font-size:18px;margin:5px 0 12px}h3{font-size:15px}textarea{width:100%;min-height:100px;resize:vertical}input[type=text]{width:100%;padding:6px}label{display:block;margin:10px 0 4px}.entry{border-top:1px solid #ddd;padding:12px 0;overflow-wrap:anywhere}.entry p{white-space:pre-wrap;margin:5px 0}.stale{color:#9c3a17}.ok{color:#206745}details{margin:14px 0}summary{cursor:pointer}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:12px/1.5 monospace;max-height:350px;overflow:auto}.chain{padding-left:23px}.chain li{margin-bottom:8px}#notice{min-height:22px;color:#7a3c08}button:disabled{cursor:default;opacity:.5}.badge{font-size:12px}#shape-list{font-size:12px;overflow-wrap:anywhere}.flowline{margin:6px 0}.empty{color:#777}.feedback-actions{display:flex;gap:5px;flex-wrap:wrap}@media(max-width:1100px){.workspace{grid-template-columns:260px 1fr}.feedback{grid-column:2}.overview{grid-row:span 2}}@media(max-width:720px){.workspace{display:block;padding:0 12px}.overview{grid-template-columns:repeat(3,1fr);margin-bottom:12px}.viewer,.feedback{margin-bottom:12px}.tools,header,.banner{padding:12px}.thumb{font-size:12px}h1{width:100%}}
</style>
<header><h1 id="deck-title">整本审阅</h1><button id="export">导出 reviews.json</button><button id="source">下载源数据</button><button id="audit-download">下载审计</button><label style="margin:0"><button id="import-button">导入反馈</button><input id="import" type="file" accept=".json,application/json" hidden></label><span id="save-status" aria-live="polite"></span></header>
<div class="banner">实际导出图与反馈按 SHA-256 绑定。缺图或图像改变后，旧反馈不算当前版本已处理。覆盖检查只核对声明，不判断内容语义完整，也不构成视觉批准。</div>
<div class="tools"><button id="prev">← 上一页</button><button id="next">下一页 →</button><span id="position"></span><span id="notice" aria-live="polite"></span></div>
<main class="workspace"><nav class="overview" id="overview" aria-label="整本缩略图"></nav><section class="viewer"><h2 id="page-title"></h2><div id="page-meta"></div><div id="render"></div><small id="hash"></small><details><summary>备注与页任务</summary><pre id="notes"></pre></details><details><summary>标题链 · 章节与页序</summary><ol id="chain" class="chain"></ol></details><details><summary>整本节奏与覆盖提示</summary><pre id="audit"></pre></details><details><summary>源数据（已内嵌）</summary><pre id="source-preview"></pre></details></section>
<aside class="feedback"><h2>逐页 / 对象反馈</h2><div id="shape-list"></div><label for="shape">Shape ID（可选；留空为整页）</label><input id="shape" type="text" list="shape-options" placeholder="例如 chart-1"><datalist id="shape-options"></datalist><label for="comment">反馈内容</label><textarea id="comment" placeholder="描述实际发现的问题与修改建议"></textarea><button id="add">保存反馈</button><p class="muted">空白内容不会生成记录。状态只表示该条反馈的处理情况，不代表页面获批。</p><div id="entries"></div></aside></main>
<div class="large" id="large" role="dialog" aria-modal="true" aria-label="大图"><button id="close-large">关闭大图（Esc）</button><img id="large-image" alt="页面大图"></div>
<script id="review-payload" type="application/json">__PAYLOAD__</script>
<script>
'use strict';
const DATA=JSON.parse(document.getElementById('review-payload').textContent), $=id=>document.getElementById(id);
const pages=DATA.deck.pages||[], renders=DATA.renders, byId=new Map(renders.map(r=>[r.page_id,r]));
let cursor=0, reviews=[], storageOK=true;
const key='slide-master.deck-review.v1.'+DATA.review_key;
function normalize(rows){return (Array.isArray(rows)?rows:[]).filter(r=>r&&typeof r==='object'&&String(r.comment||'').trim()).map(r=>{const x={...r,page_id:String(r.page_id||''),comment:String(r.comment).trim(),status:r.status==='resolved'?'resolved':'open'};const cur=byId.get(x.page_id);x.stale=!cur||!cur.render_sha256||cur.render_sha256!==x.render_sha256;if(x.commitment_id)x.stale=x.stale||!DATA.final_pptx_sha256||x.final_pptx_sha256!==DATA.final_pptx_sha256;x.effective_status=x.stale?'stale':x.status;return x})}
try{const cached=JSON.parse(localStorage.getItem(key)||'null'), merged=new Map();normalize(DATA.reviews).forEach(r=>merged.set(r.id,r));normalize(cached?.reviews).forEach(r=>merged.set(r.id,r));reviews=[...merged.values()]}catch(e){storageOK=false;reviews=normalize(DATA.reviews)}
function persist(){reviews=normalize(reviews);try{localStorage.setItem(key,JSON.stringify({reviews}));$('save-status').textContent='已保存在本机浏览器'}catch(e){storageOK=false;$('save-status').textContent='本机保存不可用，请导出反馈'} }
function downloadable(name,value){const blob=new Blob([JSON.stringify(value,null,2)],{type:'application/json'}),url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)}
function exportReviews(){return {schema:'slide-master/reviews/v1',deck_id:DATA.review_key,exported_at:new Date().toISOString(),approval:'not_recorded',reviews:normalize(reviews)}}
function ids(value,result=[]){if(Array.isArray(value))value.forEach(v=>ids(v,result));else if(value&&typeof value==='object'){if(value.id!==undefined)result.push(String(value.id));Object.values(value).forEach(v=>{if(typeof v==='object')ids(v,result)})}return [...new Set(result)]}
function text(tag,value,cls){const e=document.createElement(tag);e.textContent=value??'';if(cls)e.className=cls;return e}
function metadata(page){return {...page,...(DATA.flow_metadata[String(page.id)]||{})}}
function line(label,value){if(value===undefined||value===null||value==='')return '';return label+'：'+(typeof value==='object'?JSON.stringify(value):value)}
function show(index){if(!pages.length)return;cursor=Math.max(0,Math.min(index,pages.length-1));const p=pages[cursor],r=renders[cursor],m=metadata(p);$('page-title').textContent=p.title||p.id;$('position').textContent=`${cursor+1} / ${pages.length}`;
$('prev').disabled=cursor===0;$('next').disabled=cursor===pages.length-1;
$('page-meta').textContent=[line('页 ID',p.id),line('章节',m.chapter||m.section||'未声明'),line('任务',m.reading_task||m.task||'未声明'),line('密度',m.density??'未声明'),line('布局',m.layout_name||m.layout||'未声明'),line('共形对照',m.comparison_group)].filter(Boolean).join(' · ');
$('render').replaceChildren();if(r.data_url){const img=text('img','');img.src=r.data_url;img.alt=p.title||p.id;img.addEventListener('click',()=>{$('large-image').src=r.data_url;$('large').classList.add('open')});$('render').append(img)}else $('render').append(text('div','缺少可用 PNG 渲染：'+r.render_status,'missing'));
$('hash').textContent=r.render_sha256?'SHA-256 '+r.render_sha256:'渲染哈希：不可用';$('notes').textContent=JSON.stringify({notes:p.notes||p.speaker_notes||'',reading_task:m.reading_task||m.task||null,contract:p.content_contract||p.reading_contract||null},null,2);
document.querySelectorAll('.thumb').forEach((e,i)=>e.classList.toggle('active',i===cursor));const objects=ids(p.components||[]);$('shape-list').textContent=objects.length?'源对象 ID：'+objects.join('、'):'源文件未声明对象 ID，可留空评论整页';$('shape-options').replaceChildren(...objects.map(v=>{const o=document.createElement('option');o.value=v;return o}));$('shape').value='';$('comment').value='';renderEntries();}
function renderEntries(){const pid=String(pages[cursor]?.id||'');$('entries').replaceChildren();const list=normalize(reviews).filter(r=>r.page_id===pid);if(!list.length)$('entries').append(text('p','当前页还没有实际反馈。','empty'));
list.forEach(row=>{const item=text('div','','entry');item.append(text('strong',(row.stale?'旧图反馈 · 需重审':row.status==='resolved'?'已处理':'待处理')+(row.shape_id?' · '+row.shape_id:''),row.stale?'stale':row.status==='resolved'?'ok':''),text('p',row.comment),text('small',row.render_sha256?'绑定 '+row.render_sha256.slice(0,16):'无渲染绑定'));
const actions=text('div','','feedback-actions'),toggle=text('button',row.status==='resolved'?'重新打开':'标记已处理');toggle.disabled=row.stale;toggle.onclick=()=>{const original=reviews.find(x=>x.id===row.id);if(original){original.status=original.status==='resolved'?'open':'resolved';original.updated_at=new Date().toISOString();persist();renderEntries()}};actions.append(toggle);item.append(actions);$('entries').append(item)});const stale=normalize(reviews).filter(r=>r.stale).length;$('notice').textContent=stale?`${stale} 条反馈已过期，不能作为当前图已处理的证据。`:'';}
function addComment(){const comment=$('comment').value.trim(),p=pages[cursor],r=renders[cursor];if(!comment)return;if(!r.render_sha256){$('notice').textContent='缺少实际渲染，无法登记与当前图绑定的反馈。';return}const shape=$('shape').value.trim(),objects=ids(p.components||[]);if(shape&&!objects.includes(shape)){$('notice').textContent='Shape ID 不在本页源对象中，请核对或留空。';return}reviews.push({id:globalThis.crypto?.randomUUID?.()||'review-'+Date.now()+'-'+Math.random().toString(16).slice(2),page_id:String(p.id),render_sha256:r.render_sha256,comment,status:'open',...(shape?{shape_id:shape}:{}),created_at:new Date().toISOString()});$('comment').value='';persist();renderEntries()}
$('export').onclick=()=>downloadable('reviews.json',exportReviews());$('source').onclick=()=>downloadable('deck-source.json',DATA.deck);$('audit-download').onclick=()=>downloadable('deck-flow-audit.json',DATA.audit);$('add').onclick=addComment;
$('import-button').onclick=()=>$('import').click();$('import').onchange=async e=>{try{const v=JSON.parse(await e.target.files[0].text());if(!Array.isArray(v.reviews))throw Error('缺少 reviews 数组');const added=normalize(v.reviews);const existing=new Map(reviews.map(r=>[r.id,r]));added.forEach(r=>existing.set(r.id||'import-'+Date.now()+'-'+Math.random(),r));reviews=[...existing].map(([id,r])=>({...r,id}));persist();renderEntries()}catch(err){$('notice').textContent='导入失败：'+err.message}e.target.value=''};
$('prev').onclick=()=>show(cursor-1);$('next').onclick=()=>show(cursor+1);$('close-large').onclick=()=>$('large').classList.remove('open');document.addEventListener('keydown',e=>{if(e.key==='Escape')$('large').classList.remove('open');if(['INPUT','TEXTAREA','SELECT'].includes(e.target.tagName))return;if(e.key==='ArrowRight'){e.preventDefault();show(cursor+1)}if(e.key==='ArrowLeft'){e.preventDefault();show(cursor-1)}});
pages.forEach((p,i)=>{const m=metadata(p),b=text('button','','thumb'),r=renders[i];if(r.data_url){const img=document.createElement('img');img.src=r.data_url;img.alt='第 '+(i+1)+' 页';b.append(img)}else b.append(text('div','缺少渲染','missing'));b.append(text('span',`${i+1}. ${p.title||p.id}`,'label'),text('small',[m.chapter||m.section,m.layout_name||m.layout,m.density].filter(Boolean).join(' · ')));b.onclick=()=>show(i);$('overview').append(b);const li=document.createElement('li'),a=text('button',p.title||p.id);a.onclick=()=>show(i);li.append(a,text('small',' '+(m.chapter||m.section||'')));$('chain').append(li)});
$('deck-title').textContent=DATA.deck.title||DATA.deck.name||'整本审阅';$('source-preview').textContent=JSON.stringify(DATA.deck,null,2);$('audit').textContent=JSON.stringify(DATA.audit,null,2);$('save-status').textContent=storageOK?'本机自动保存已就绪':'本机保存不可用，请导出反馈';show(0);
// Read-only export interface supports repeatable integration verification.
window.deckReview={exportReviews,normalize,goTo:show,getCurrentPage:()=>pages[cursor]?.id};
</script></html>'''


def build_review(deck_json, render_dir, out, reviews=None, final_pptx=None):
    """Write review.html + deck-flow-audit.json; ``out`` may be HTML or a directory."""
    deck = _load(deck_json)
    loaded_reviews = _load(reviews) if isinstance(reviews, (str, Path)) else reviews or []
    renders = collect_renders(deck, render_dir)
    final_path = Path(final_pptx) if final_pptx else Path(render_dir) / "office-final.pptx"
    final_hash = hashlib.sha256(final_path.read_bytes()).hexdigest() if final_path.is_file() else None
    audit = audit_deck(deck, renders, loaded_reviews, final_hash)
    dest = Path(out)
    html_path = dest if dest.suffix.lower() == ".html" else dest / "review.html"
    html_path.parent.mkdir(parents=True, exist_ok=True)
    review_key = str(deck.get("id") or deck.get("deck_id") or hashlib.sha256(_json([p.get("id") for p in deck.get("pages", [])]).encode()).hexdigest()[:24])
    payload = {"deck": deck, "renders": renders, "audit": audit, "reviews": normalize_reviews(loaded_reviews, renders, final_hash),
               "final_pptx_sha256": final_hash,
               "review_key": review_key, "flow_metadata": _flow_metadata(deck)}
    # JSON is a script data block: escape HTML delimiters to keep source strings inert.
    serialized = _json(payload).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    html_path.write_text(HTML.replace("__PAYLOAD__", serialized), encoding="utf-8")
    audit_path = html_path.parent / "deck-flow-audit.json"
    audit_path.write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"html": str(html_path.resolve()), "audit_path": str(audit_path.resolve()), "audit": audit}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("deck_json")
    parser.add_argument("render_dir")
    parser.add_argument("--out", required=True)
    parser.add_argument("--reviews", help="Optional previous reviews.json; stale records remain visibly stale")
    parser.add_argument("--final-pptx", help="Final saved/reopened artifact; defaults to render_dir/office-final.pptx")
    args = parser.parse_args(argv)
    result = build_review(args.deck_json, args.render_dir, args.out, args.reviews, args.final_pptx)
    print(json.dumps({k: v for k, v in result.items() if k != "audit"}, ensure_ascii=False))
    return 1 if result["audit"]["status"] == "fail" else 0


if __name__ == "__main__":
    raise SystemExit(main())

