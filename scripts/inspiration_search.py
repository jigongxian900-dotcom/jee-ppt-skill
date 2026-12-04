"""Search a curated index of independent presentation and visualization sources.

The index is local and the tool never sends a query to a remote site. A result is
an invitation to inspect the actual work, not a claim that its assets are free.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

INDEX = Path(__file__).resolve().parents[1] / "assets" / "inspiration-sources.json"
RESEARCH_INDEX = INDEX.parents[1] / "references" / "inspiration-research.json"

CONCEPTS = {
    "产品表达": ("产品表达", "产品发布", "产品展示", "品牌", "材质", "摄影", "product", "launch", "brand"),
    "商业提案": ("商业提案", "提案", "说服", "路演", "pitch", "proposal", "sales deck"),
    "叙事": ("叙事", "story", "节奏", "教学", "培训"),
    "排名": ("排名", "rank", "bump", "凹凸", "榜单"),
    "趋势": ("趋势", "trend", "时间", "time", "周期", "生命周期"),
    "结构": ("结构", "占比", "构成", "份额", "share", "composition", "品类"),
    "零售": ("零售", "retail", "门店", "商品", "新品", "产品"),
    "经营": ("经营", "管理", "management", "business", "企业", "业绩"),
    "图表": ("图表", "chart", "可视化", "visualization", "数据图"),
    "版式": ("版式", "排版", "layout", "设计", "typography", "布局"),
    "字体": ("字体", "font", "typeface", "typography", "文字"),
    "高密度": ("密集", "多图", "高密度", "dense", "dashboard"),
    "信息图": ("信息图", "infographic", "数据新闻", "报道"),
    "交互": ("互动", "交互", "interactive", "html", "网页"),
    "流程": ("流程", "过程", "flow", "process", "装修", "时效"),
    "桑基": ("桑基", "sankey", "迁移", "流向", "转移"),
    "年报": ("年报", "annual", "report", "报告"),
    "对比": ("对比", "比较", "compare", "comparison"),
    "地图": ("地图", "区域", "map", "geographic"),
    "偏差": ("偏差", "差距", "deviation", "diverging"),
    "相关": ("相关", "散点", "correlation", "scatter"),
    "分布": ("分布", "箱线", "样本", "distribution", "violin", "histogram"),
    "规模": ("规模", "数量", "magnitude", "size"),
    "开源": ("开源", "open source", "opensource"),
    "阅读路径": ("阅读路径", "reading order", "reading flow", "saliency", "visual saliency", "注意力路径"),
}


SOURCE_TYPES = ("task_taxonomy", "code_gallery", "presentation_theme", "public_work_gallery", "skill_research", "dashboard_research")
REUSE_MODES = ("reference", "code", "assets")


def reusable(source: dict, mode: str = "reference") -> bool:
    """Conservative license metadata filter, not an asset-level legal clearance."""
    if mode not in REUSE_MODES:
        raise ValueError("Unknown reuse mode: " + mode)
    rights = source.get("rights", {})
    if mode == "reference":
        return rights.get("reference", True) is True
    return rights.get(mode) == "permissive" and bool(rights.get("license_url"))


def search(query: str, kind: str | None, limit: int | None = None, *, reuse: str = "reference", source_type: str | None = None, research: bool = False):
    if reuse not in REUSE_MODES:
        raise ValueError("Unknown reuse mode: " + reuse)
    if source_type is not None and source_type not in SOURCE_TYPES:
        raise ValueError("Unknown source type: " + source_type)
    if limit is not None and (type(limit) is not int or limit < 1):
        raise ValueError("limit must be a positive integer or None")
    payload = json.loads(INDEX.read_text(encoding="utf-8-sig"))
    sources = payload["sources"]
    if research or reuse != "reference" or source_type or kind in ("chart", "interactive", "skill"):
        sources += json.loads(RESEARCH_INDEX.read_text(encoding="utf-8-sig"))["sources"]
    q = query.casefold().strip()
    concepts = {key for key, aliases in CONCEPTS.items() if any(a in q for a in aliases)}
    terms = [t for t in q.replace("，", " ").replace(",", " ").split() if t]
    found = []
    for source in sources:
        if kind and kind not in source["kinds"]:
            continue
        if not reusable(source, reuse):
            continue
        if source_type and source.get("source_type") != source_type:
            continue
        searchable = " ".join([source["name"], source["strength"], *source["tags"], *[e.get("title", "") for e in source.get("examples", [])]]).casefold()
        score = 3 * len(concepts.intersection(source["tags"]))
        score += sum(1 for term in terms if term in searchable)
        if not q or score:
            found.append((score, source))
    found.sort(key=lambda item: (-item[0], item[1]["name"]))
    return [{**source, "match_score": score} for score, source in found[:limit]]


def search_pages(query: str, cases: list[dict], limit: int | None = None) -> list[dict]:
    """Rank observed pages by concrete reading tasks and evidence relationships."""
    q = query.casefold().strip()
    matches = []
    for page in cases:
        cues = set(term.casefold() for term in page["terms"])
        score = sum(len(term) for term in cues if term in q)
        if not q or score:
            matches.append({**page, "match_score": score})
    return sorted(matches, key=lambda page: -page["match_score"])[:limit]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="?", default="", help="中文或英文的阅读任务")
    parser.add_argument("--kind", choices=["ppt", "report", "chart", "interactive", "skill"])
    parser.add_argument("--reuse", choices=REUSE_MODES, default="reference", help="reference=研究参考; code=已核开放代码许可; assets=逐项已核素材许可")
    parser.add_argument("--source-type", choices=SOURCE_TYPES)
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--list", action="store_true", help="列出全部符合媒介的来源")
    parser.add_argument("--pages", action="store_true", help="按要回答的业务问题检索已拆解的页面")
    parser.add_argument("--research", action="store_true", help="同时检索非默认的图表工具、主题和方法研究")
    parser.add_argument("--json", action="store_true", help="输出可机读 JSON")
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("--limit must be positive")
    if args.pages:
        if args.reuse != "reference" or args.source_type or args.research or args.kind not in (None, "ppt"):
            parser.error("--pages 用于幻灯片研究参考")
        catalog = json.loads(INDEX.read_text(encoding="utf-8-sig"))
        pages = search_pages("" if args.list else args.query, catalog.get("page_cases", []),
                             None if args.list else args.limit)
        if args.json:
            print(json.dumps({"query": args.query, "results": pages}, ensure_ascii=False, indent=2))
            return
        if not pages:
            print("暂无匹配的实物页。换一个证据关系，或用网站来源继续查找。")
            return
        for page in pages:
            print(f"{page['title']}｜{page['locator']}")
            for key, label in [("question", "业务问题"), ("focus", "首眼焦点"), ("composition", "图文关系"),
                               ("condition", "适用条件"), ("pptx", "PPTX实现"), ("evidence", "观察范围")]:
                print(f"  {label}  {page[key]}")
            print(f"  原作（本地路径相对索引文件）  {page['url']}")
            if page.get("local_original"):
                print(f"  本地原件（相对索引文件）  {page['local_original']}")
        return
    matches = search("" if args.list else args.query, args.kind, None if args.list else args.limit,
                     reuse=args.reuse, source_type=args.source_type, research=args.research)
    if args.json:
        print(json.dumps({"query": args.query, "kind": args.kind, "reuse": args.reuse, "source_type": args.source_type, "results": matches}, ensure_ascii=False, indent=2))
        return
    if not matches:
        print("当前索引没有匹配项；请换一个阅读任务或继续搜索其他真实作品。")
        return
    for item in matches:
        print(f"{item['name']}  |  {', '.join(item['kinds'])}")
        print(f"  用途：{item['strength']}")
        rights = item.get("rights", {})
        print(f"  许可范围：{rights.get('license', '未逐项核验；仅作研究参考')}")
        print(f"  阅读状态：{item.get('review', {}).get('level', '历史观察记录，使用前复核')}")
        print(f"  作品库：{item['url']}")
        for example in item["examples"]:
            print(f"  案例：{example['title']} — {example['url']}")
            print(f"  观察：{example['look_for']}")
        print(f"  边界：{item['caveat']}\n")


if __name__ == "__main__":
    main()
