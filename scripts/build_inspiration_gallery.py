"""Build a self-contained, locally searchable index from the curated source JSON."""
import argparse
import json
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
INDEX = BASE / "assets" / "inspiration-sources.json"
OUTPUT = BASE / "assets" / "inspiration-library.html"

TEMPLATE = r'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>真实作品灵感索引｜slide-master</title>
<style>
:root{color-scheme:light;--ink:#19242a;--muted:#566767;--line:#cbd4ce;--paper:#f4f5ef;--white:#fff;--green:#0b574b;--blue:#234f7d;--gold:#b77024}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font-family:"Microsoft YaHei","PingFang SC",system-ui,sans-serif;line-height:1.55}
a{color:var(--green);text-decoration-thickness:1px;text-underline-offset:3px}a:hover{color:#063d35}button,input,select{font:inherit}button:focus-visible,input:focus-visible,a:focus-visible{outline:3px solid #297fdb;outline-offset:3px}
.top{background:#102c2a;color:#fff}.wrap{max-width:1440px;margin:auto;padding:0 48px}.bar{display:flex;justify-content:space-between;align-items:center;padding-top:24px;font-size:13px;letter-spacing:.08em;color:#c4dcd3}
.hero{display:grid;grid-template-columns:minmax(0,1fr) 290px;gap:64px;align-items:end;padding:38px 0 48px}.hero h1{font-size:clamp(30px,4vw,54px);line-height:1.2;margin:0 0 20px;letter-spacing:-.03em}.hero p{margin:0;max-width:760px;font-size:17px;color:#d5e5dc}.hero-note{border-left:2px solid #6fb6a2;padding-left:20px;font-size:14px;color:#d5e5dc}.hero-note strong{font-size:30px;color:#fff;display:block;line-height:1.2;margin-bottom:6px}
main{padding-top:34px;padding-bottom:64px}.controls{display:flex;flex-wrap:wrap;align-items:center;gap:12px;border-bottom:1px solid var(--line);padding-bottom:22px}.search{min-width:min(100%,320px);flex:1;max-width:520px;border:1px solid #a5b4aa;border-radius:6px;background:#fff;padding:11px 14px;color:var(--ink)}.filters{display:flex;flex-wrap:wrap;gap:7px}.filter{border:1px solid #a5b4aa;border-radius:999px;background:transparent;color:var(--ink);padding:8px 15px;cursor:pointer}.filter[aria-pressed="true"]{background:var(--green);border-color:var(--green);color:#fff}.subline{display:flex;justify-content:space-between;gap:20px;align-items:center;margin:23px 0 16px;color:var(--muted);font-size:14px}.download{border:0;background:none;padding:5px 0;color:var(--green);text-decoration:underline;cursor:pointer}
.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}.card{display:flex;flex-direction:column;background:var(--white);border:1px solid #d6ddd6;border-radius:8px;padding:23px;min-height:310px}.eyebrow{display:flex;gap:8px;align-items:center;color:var(--green);font-size:12px;font-weight:700;letter-spacing:.06em}.num{color:#91a59c}.card h2{font-size:21px;line-height:1.3;margin:13px 0 9px}.card p{font-size:15px;margin:0 0 12px}.card .caveat{font-size:13px;color:var(--muted);padding-top:12px;border-top:1px solid #e4e9e4}.cases{padding:12px 0 0;margin-top:auto;border-top:1px solid #e4e9e4}.cases h3{font-size:13px;color:var(--muted);margin:0 0 7px}.cases ul{padding:0;margin:0;list-style:none}.cases li{margin:7px 0}.cases a{font-size:14px;font-weight:700}.cases small{display:block;color:var(--muted);font-size:13px;margin-top:2px}.open{align-self:start;margin-top:12px;font-weight:700;font-size:14px}.empty{grid-column:1/-1;padding:35px;background:#fff;border:1px solid var(--line);color:var(--muted)}
footer{border-top:1px solid var(--line);padding-top:20px;margin-top:38px;color:var(--muted);font-size:13px}.disclaimer{max-width:960px} .visually-hidden{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap}
@media(max-width:1050px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}.hero{gap:25px}.wrap{padding-left:28px;padding-right:28px}}@media(max-width:660px){.wrap{padding-left:18px;padding-right:18px}.bar{align-items:start;gap:10px}.hero{grid-template-columns:1fr;padding:30px 0}.hero-note{margin-top:0}.grid{grid-template-columns:1fr}.controls{align-items:stretch}.search{max-width:none;min-width:100%}.subline{align-items:start;flex-direction:column;gap:4px}}
@media print{.top{background:#fff;color:#111}.hero p,.bar,.hero-note{color:#333}.controls,.download{display:none}.grid{grid-template-columns:repeat(2,1fr)}.card{break-inside:avoid}}
</style></head><body>
<header class="top"><div class="wrap"><div class="bar"><span>SLIDE MASTER / 设计研究</span><span>来源索引 · __UPDATED__</span></div>
<div class="hero"><div><h1>在真实作品里，<br>找到更好的表达</h1><p>从产品表达、商业提案、企业汇报、获奖年报、数据作品和交互案例出发。先看实际作品，再拆解它如何组织信息、图表与阅读路径。</p></div>
<div class="hero-note"><strong id="total">—</strong>个独立筛选的外部来源<br>案例链接直接指向原网站；列表中的内容是索引说明，不是原作品截图。</div></div></div></header>
<main class="wrap"><div class="controls"><div class="filters" role="group" aria-label="浏览方式"><button class="filter" data-view="pages" aria-pressed="true">按页面问题</button><button class="filter" data-view="sources" aria-pressed="false">按网站来源</button></div><label class="visually-hidden" for="search">搜索主题或任务</label><input class="search" id="search" type="search" placeholder="搜索：固定门店、活动复盘、现场图…"><div id="source-controls" hidden><div class="filters" role="group" aria-label="筛选用途"><button class="filter" data-kind="all" aria-pressed="true">全部</button><button class="filter" data-kind="ppt" aria-pressed="false">演示稿</button><button class="filter" data-kind="report" aria-pressed="false">年报与报告</button><button class="filter" data-kind="chart" aria-pressed="false">图表作品</button><button class="filter" data-kind="interactive" aria-pressed="false">互动叙事</button><button class="filter" data-kind="skill" aria-pressed="false">Skill研究</button></div></div></div>
<div class="subline"><label for="reuse" id="source-reuse" hidden>使用范围 <select id="reuse" aria-label="筛选复用权限"><option value="reference">研究参考（不授予素材权）</option><option value="code">已核开放代码许可</option><option value="assets">已核素材复用许可</option></select></label><span id="count" aria-live="polite"></span><button class="download" id="download">下载索引 JSON</button></div><section class="grid" id="cards" aria-label="灵感案例"></section>
<footer><p class="disclaimer">作品归原作者所有；本页仅索引及说明观察方向。原网站可能需要网络、登录或订阅，实际素材使用请核对原作者授权。目录离线可检索，打开外部作品需要联网。</p></footer></main>
<script id="catalog-data" type="application/json">__CATALOG__</script><script>
(()=>{
'use strict';
const data=JSON.parse(document.getElementById('catalog-data').textContent);
const list=data.sources, pages=data.page_cases||[];
let kind='all', view='pages';
const cards=document.getElementById('cards'),input=document.getElementById('search'),count=document.getElementById('count');
document.getElementById('total').textContent=list.length;
const synonyms=__SYNONYMS__;
function match(s,q){if(!q)return true;const all=(s.name+' '+s.strength+' '+s.tags.join(' ')).toLowerCase();const concepts=Object.entries(synonyms).filter(([,v])=>v.some(x=>q.includes(x))).map(([k])=>k);if(concepts.some(c=>s.tags.includes(c)))return true;return q.split(/[\s,，]+/).filter(Boolean).some(x=>all.includes(x))}
function el(tag,cls,text){const n=document.createElement(tag);if(cls)n.className=cls;if(text!==undefined)n.textContent=text;return n}function link(text,url,cls){const a=el('a',cls,text);a.href=url;a.target='_blank';a.rel='noopener noreferrer';return a}
function renderPages(q){
  const matches=pages.map(page=>{
    const terms=new Set(page.terms.map(term=>term.toLowerCase()));
    const score=[...terms].filter(term=>q.includes(term)).reduce((sum,term)=>sum+term.length,0);
    return {page,score};
  }).filter(item=>!q||item.score).sort((a,b)=>b.score-a.score);
  count.textContent=`显示 ${matches.length} / ${pages.length} 张页面`;
  if(!matches.length) cards.append(el('div','empty','暂无匹配页面。换一个证据关系，或切到网站来源查找。'));
  for(const {page} of matches){
    const card=el('article','card');
    card.append(el('div','eyebrow',page.locator),el('h2','',page.title),el('p','',page.question));
    for(const [field,label] of [['focus','首眼焦点'],['composition','图文关系'],['condition','适用条件'],['pptx','PPTX实现']]){
      const paragraph=el('p','');
      paragraph.append(el('strong','',label+' '),document.createTextNode(page[field]));
      card.append(paragraph);
    }
    card.append(el('p','caveat',page.evidence),link('打开原作',page.url,'open'));
    if(page.local_original) card.append(link('本地原件',page.local_original,'open'));
    if(page.fallback) card.append(link('打开施工例',page.fallback,'open'));
    cards.append(card);
  }
}
function render(){
  const q=input.value.trim().toLowerCase();
  cards.replaceChildren();
  if(view==='pages'){renderPages(q);return;}
  const mode=document.getElementById('reuse').value;
  const found=list.filter(s=>(kind==='all'||s.kinds.includes(kind))&&match(s,q)&&(mode==='reference'?s.rights?.reference!==false:(s.rights?.[mode]==='permissive'&&Boolean(s.rights?.license_url))));
  count.textContent=`显示 ${found.length} / ${list.length} 个来源`;
  if(!found.length){cards.append(el('div','empty','没有找到匹配项。可以换一个阅读任务，或继续搜索其他真实作品。'));return}
  for(const s of found){
    const c=el('article','card');
    c.append(el('div','eyebrow',s.kinds.join(' / ').toUpperCase()),el('h2','',s.name),el('p','',s.strength),el('p','caveat',s.caveat));
    c.append(el('small','',`许可：${s.rights?.license||'逐项核验；仅作研究参考'}`),el('small','',`阅读状态：${s.review?.level||'历史观察记录，使用前复核'}`));
    const block=el('div','cases'), ul=el('ul');
    block.append(el('h3','','打开具体案例'));
    for(const x of s.examples){
      const li=el('li');li.append(link(x.title,x.url),el('small','',x.look_for));ul.append(li);
    }
    block.append(ul);c.append(block,link('进入作品库',s.url,'open'));cards.append(c);
  }
}
for(const button of document.querySelectorAll('[data-view]')) button.addEventListener('click',()=>{
  view=button.dataset.view;
  for(const item of document.querySelectorAll('[data-view]')) item.setAttribute('aria-pressed',String(item===button));
  document.getElementById('source-controls').hidden=view==='pages';
  document.getElementById('source-reuse').hidden=view==='pages';
  input.placeholder=view==='pages'?'搜索：固定门店、活动复盘、现场图…':'搜索：产品表达、商业提案、趋势、排版…';
  render();
});
for(const button of document.querySelectorAll('[data-kind]')) button.addEventListener('click',()=>{
  kind=button.dataset.kind;
  for(const item of document.querySelectorAll('[data-kind]')) item.setAttribute('aria-pressed',String(item===button));
  render();
});
document.getElementById('reuse').addEventListener('change',render);
input.addEventListener('input',render);
document.getElementById('download').addEventListener('click',()=>{
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));
  a.download='inspiration-sources.json';a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),1000);
});
render();
})();
</script></body></html>'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default=str(OUTPUT))
    args = parser.parse_args()
    data = json.loads(INDEX.read_text(encoding="utf-8-sig"))
    encoded = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    from inspiration_search import CONCEPTS
    rendered = TEMPLATE.replace("__CATALOG__", encoded).replace("__SYNONYMS__", json.dumps(CONCEPTS, ensure_ascii=False)).replace("__UPDATED__", str(data.get("updated", "")))
    out.write_text(rendered, encoding="utf-8")
    print(f"Built {out} with {len(data['sources'])} sources")


if __name__ == "__main__":
    main()
