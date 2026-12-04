"""Build the offline style and motion picker from curated rendered pages."""
from base64 import b64encode
from html import escape
from io import BytesIO
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT/"assets/visual-catalog.json"
SAMPLES = ROOT/"examples"
PPTX_MIME = "application/vnd.openxmlformats-officedocument.presentationml.presentation"


def photo_uri(path):
    with Image.open(path) as opened:
        img = opened.convert("RGB")
        img.thumbnail((960, 540), Image.Resampling.LANCZOS)
        data = BytesIO()
        img.save(data, "JPEG", quality=90, optimize=True)
    return b64encode(data.getvalue()).decode("ascii")


def card(case):
    style_id, title, use, desc, source, group = (case[k] for k in ("id","title","use","desc","source","group"))
    img = photo_uri(ROOT/source)
    compare = ""
    if case.get("compare"):
        earlier=photo_uri(ROOT/case["compare"])
        compare = f'<button class="compare" type="button" data-baseline="{earlier}">看同内容对照</button>'
    return f'''<article class="style" data-group="{escape(group)}">
  <button class="zoom" type="button" aria-label="放大{escape(title)}"><img width="960" height="540" alt="{escape(title)}实渲" src="data:image/jpeg;base64,{img}"></button>
  <div class="body"><span class="use">{escape(use)} · PowerPoint 实渲</span><h3>{escape(title)}</h3><p>{escape(desc)}</p>{compare}
  <label class="option"><input type="radio" name="style" value="{escape(title)}（{escape(style_id)}）">选作参考</label></div></article>'''


def uri(path, mime):
    return f"data:{mime};base64,{b64encode(path.read_bytes()).decode('ascii')}"


def motion(case):
    id_, title, desc = (case[k] for k in ("id","title","desc"))
    directory=SAMPLES/"native-motion"
    video=uri(directory/f"{id_}.mp4","video/mp4")
    poster=uri(directory/f"{id_}.jpg","image/jpeg")
    editable=uri(directory/f"{id_}.pptx",PPTX_MIME)
    static=uri(directory/f"{id_}-static.pptx",PPTX_MIME)
    return f'''<article class="demo"><video controls playsinline preload="none" poster="{poster}" src="{video}" aria-label="{escape(title)}的 PowerPoint 实播"></video>
  <div class="body"><h3>{escape(title)}</h3><p>{escape(desc)}</p>
  <div class="actions"><a download="{id_}.pptx" href="{editable}">可编辑样件</a><a download="{id_}-static.pptx" href="{static}">静态版</a></div>
  <label class="option"><input type="radio" name="motion" value="{escape(title)}（{id_}）">选作参考</label></div></article>'''


HTML = '''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>风格与动效选型 · slide-master</title>
<style>
:root{--paper:#f4efe5;--ink:#132d40;--muted:#4e5a5f;--line:#d6cab8;--accent:#923c45;--white:#fffdf8}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font-family:"Microsoft YaHei","PingFang SC",sans-serif}
main{max-width:1312px;margin:auto;padding:46px clamp(18px,5vw,66px) 70px}
header{border-top:5px solid var(--ink);padding:26px 0 23px;border-bottom:1px solid var(--line)}
h1,h2,h3,p{margin:0}h1{font-size:clamp(31px,5vw,62px);line-height:1.15;letter-spacing:-.045em}
p{font-size:15px;line-height:1.6;color:var(--muted)}header p{margin-top:15px;max-width:810px}
section{margin-top:44px}h2{font-size:27px;margin-bottom:16px}h3{font-size:21px;margin:5px 0}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,290px),1fr));gap:18px}
.style,.demo{min-width:0;border:1px solid var(--line);background:var(--white);border-radius:12px;overflow:hidden}
.filters{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:16px}
.filter,.compare{padding:6px 12px;border:1px solid var(--line);border-radius:6px;background:var(--white);font-size:14px}
.filter[aria-pressed="true"]{background:var(--ink);color:white}.compare{margin-top:8px}
video{width:100%;aspect-ratio:16/9;display:block;background:var(--ink)}
.body{padding:16px 17px 18px}.use{color:var(--accent);font-size:13px;font-weight:bold}.style p{min-height:47px}
button{font:inherit;color:inherit;cursor:pointer}button:focus-visible,input:focus-visible,textarea:focus-visible,a:focus-visible{outline:2px solid #1a6396;outline-offset:3px}
.zoom{border:0;padding:0;width:100%;display:block;background:var(--ink)}img{width:100%;height:auto;display:block}
.option{margin-top:13px;display:flex;gap:7px;align-items:center;font-size:14px;cursor:pointer}input{accent-color:var(--accent)}
.demo .body p{min-height:47px}.stage{aspect-ratio:16/7;background:#172f45;padding:7% 8%;position:relative;color:#fff;overflow:hidden}
.stage strong{font-size:clamp(15px,2vw,20px);display:block;margin-bottom:9px}.pill{display:inline-block;background:#f6ecdb;border-radius:4px;color:#172f45;padding:5px 8px;margin:0 4px 4px 0;font-size:12px}
.actions{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-top:10px}
.replay,.copy,.close{padding:7px 13px;border:1px solid #af9f89;border-radius:6px;background:var(--white)}
.status{margin-top:12px;font-size:14px}.external{margin:13px 0 0}a{color:#224c64;text-underline-offset:3px}
textarea{display:block;width:100%;max-width:750px;min-height:83px;resize:vertical;border:1px solid #9e907d;border-radius:7px;padding:12px;font:inherit;background:var(--white);color:var(--ink)}
dialog{max-width:min(1100px,94vw);padding:12px;border:1px solid var(--line);border-radius:10px;background:var(--white);color:var(--ink)}
dialog::backdrop{background:#122132dd}dialog img{margin-top:9px}.single[hidden]{display:none}
.compare-grid{display:grid;grid-template-columns:1fr 1fr;gap:10px}.compare-grid[hidden]{display:none}
.compare-grid figure{margin:12px 0 0}.compare-grid figcaption{font-weight:bold;font-size:14px}
@media(max-width:730px){.compare-grid{grid-template-columns:1fr}}
@media(max-width:650px){main{padding-top:22px}section{margin-top:30px}.style p,.demo .body p{min-height:0}}
</style>
<main><header><h1>风格与动效选型</h1><p>先看实际页面，再选一项作为参考。已有母版或明确风格时，沿用当前选择。动效可独立选择，自读稿推荐静态。</p></header>
<section><h2>风格样张</h2><div class="filters" role="group" aria-label="按用途筛选">
<button class="filter" data-filter="全部" aria-pressed="true">全部</button><button class="filter" data-filter="经营" aria-pressed="false">经营</button><button class="filter" data-filter="学术" aria-pressed="false">学术</button><button class="filter" data-filter="提案" aria-pressed="false">提案</button><button class="filter" data-filter="产品" aria-pressed="false">产品</button>
</div><div class="grid">@@CARDS@@</div><p class="external">想探索更多排印和视觉方向，可看 <a href="https://github.com/zarazhangrui/frontend-slides#bold-template-gallery">Frontend Slides 的 34 种原作预览</a>。</p></section>
<section><h2>原生动效</h2><p style="margin-bottom:14px">视频由 Windows PowerPoint 导出。可以播放实测样件，也可以下载原生 PPTX 或静态版。</p>
<div class="grid">
<article class="demo"><div class="stage"><strong>结果与证据同时可读</strong><span class="pill">结论</span><span class="pill">证据</span><span class="pill">解释</span></div>
<div class="body"><h3>静态读页</h3><p>全页一次呈现，适合经营自读、附录与 PDF。</p><label class="option"><input name="motion" type="radio" value="静态读页" checked>选用静态</label></div></article>
@@MOTIONS@@
</div><p class="external">真实播放参考可看 <a href="https://github.com/cchhm8888-ctrl/ppt-ing#现有项目案例">PPT-ING 作者的视频案例</a>，PowerPoint 实现可查 <a href="https://github.com/hugohe3/ppt-master/blob/main/skills/ppt-master/references/animations.md">PPT Master 动效说明</a>。</p></section>
<section><h2>带回制作要求</h2><textarea id="choice" aria-label="已选风格与动效" readonly></textarea><div class="actions"><button class="copy" type="button">复制参考组合</button><span class="status" aria-live="polite" id="status"></span></div></section>
</main><dialog aria-label="样张放大预览"><form method="dialog"><button class="close">关闭</button></form>
<img class="single" alt="" width="960" height="540"><div class="compare-grid" hidden>
<figure><figcaption>A · 同内容基线</figcaption><img alt="同内容基线" width="960" height="540"></figure>
<figure><figcaption>B · 新的构图候选</figcaption><img alt="新的构图候选" width="960" height="540"></figure></div></dialog>
<script>
const picker = document.querySelector("#choice");
const status = document.querySelector("#status");
const dialog = document.querySelector("dialog");
const single = dialog.querySelector(".single");
const comparison = dialog.querySelector(".compare-grid");
function refresh() {
  const style = document.querySelector('input[name="style"]:checked')?.value || "沿用已确认风格，也可按题材重新设计";
  const motion = document.querySelector('input[name="motion"]:checked').value;
  picker.value = "风格参考：" + style + "。动效参考：" + motion + "。先用当前任务真实内容做代表页。";
}
document.addEventListener("change", refresh);
refresh();
document.querySelectorAll(".zoom").forEach(button => button.addEventListener("click", () => {
  const source = button.querySelector("img");
  comparison.hidden = true;
  single.hidden = false;
  single.src = source.src;
  single.alt = source.alt;
  dialog.showModal();
}));
document.querySelectorAll(".compare").forEach(button => button.addEventListener("click", () => {
  const [a,b] = comparison.querySelectorAll("img");
  a.src = "data:image/jpeg;base64," + button.dataset.baseline;
  b.src = button.closest("article").querySelector("img").src;
  single.hidden = true;
  comparison.hidden = false;
  dialog.showModal();
}));
document.querySelectorAll(".filter").forEach(button => button.addEventListener("click", () => {
  document.querySelectorAll(".filter").forEach(item => item.setAttribute("aria-pressed",item===button));
  document.querySelectorAll(".style").forEach(card => {
    card.hidden = button.dataset.filter !== "全部" && card.dataset.group !== button.dataset.filter;
  });
}));
document.querySelectorAll("video").forEach(video => video.addEventListener("play", () => {
  document.querySelectorAll("video").forEach(other => {if(other!==video) other.pause()});
}));
document.querySelector(".copy").addEventListener("click", async () => {
  refresh();
  try { await navigator.clipboard.writeText(picker.value); }
  catch {
    picker.focus(); picker.select();
    if (!document.execCommand("copy")) { status.textContent = "已选中文本，可直接复制。"; return; }
  }
  status.textContent = "已复制。";
});
</script></html>'''


if __name__ == "__main__":
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    result = HTML.replace("@@CARDS@@", "".join(card(entry) for entry in catalog["styles"]))
    result = result.replace("@@MOTIONS@@", "".join(motion(entry) for entry in catalog["motion"]))
    (ROOT/"assets/style-motion-picker.html").write_text(result, encoding="utf-8")
