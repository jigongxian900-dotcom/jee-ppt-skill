"""Advisory copy review for slide briefs. Reads visible lines only, never rewrites."""
import argparse
import json
from pathlib import Path
import re
from unicodedata import normalize

from content_review import _LOW_INFO

# Match explanations that qualify an inference. A negative operational decision
# ("不加班", "不授权付款") is a decision in its own right.
QUALIFIES = re.compile(
    r"不(?:意味着|等同于|等于|代表)|(?:尚不|难以|并不|不宜|未能|无法|不足以|不能|不可)"
    r"(?:直接|据此|仅凭.{1,12}?)?(?:认定|说明|推断|推出|推算|判断|证明|确定|断定|估算|算出|视作|当作|当成|代表)|"
    r"算不出|判断不了|不构成.{0,10}(?:结论|证明|依据)"
)
MISSING = re.compile(r"缺少|缺乏|资料不足|尚无|未提供|没有.{0,8}(?:数据|记录|样本)|缺.{1,6}(?:明细|样本|收支|记录)")
FILLER = re.compile(r"^(?:需要(?:特别)?(?:说明|指出|强调|注意)的是|值得(?:注意|关注)的是|综上所述|本页(?:旨在|主要|将)|下面我们来看)")
QUESTION = re.compile(r"[?？]\s*$")
SCENARIO = re.compile(r"试算|测算|假设|假如|若|如果|情景|情形|预计|预测")
AMOUNT = re.compile(r"^[-+−]?\d+(?:[.,]\d+)*(?:[%％]|[万亿千百]?[一-鿿]{1,5})$")


def slim(line):
    return re.sub(r"\s+", "", normalize("NFKC", line))


def pair_question(prev, curr):
    # Ignore a source line that follows the actual closing question.
    for left in reversed(prev[-2:]):
        if QUESTION.search(left) and QUESTION.search(curr[0]):
            return left
    return None


def repeated_canvas(briefs):
    """A third identical text footprint merits a look even if shot names changed."""
    flags = []
    run, last = [], None
    for i, brief in enumerate(briefs, 1):
        plan = brief.get("jee_visual_preflight")
        if (not isinstance(plan, dict) or plan.get("scene_mode") != "full_scene"
                or plan.get("repeat_for_comparison")):
            run, last = [], None
            continue
        boxes = []
        regions = plan.get("regions")
        for obj in (regions if isinstance(regions, list) else []):
            coords = obj.get("box") if isinstance(obj, dict) else None
            if (isinstance(coords, list) and len(coords) == 4 and
                    all(type(x) in (int, float) for x in coords)):
                boxes.append(tuple(coords))
        shape = sorted(boxes)
        if not shape or shape != last:
            run = []
        last = shape
        run.append(brief.get("id") or brief.get("page_id") or str(i))
        if len(run) == 3:
            flags.append({"slides": list(run), "code": "same_footprint",
                          "review": "连续三页的内容区位置和大小相同。对照实图检查主体、数值与阅读方向是否也在重复。若为逐帧比较或沿用模板，保留原布局。"})
    return flags


def review(briefs):
    if isinstance(briefs, dict):
        briefs = briefs.get("pages", [briefs])
    if not isinstance(briefs, list) or not briefs:
        raise ValueError("Supply a nonempty array of slides or one slide brief")
    remarks = []
    previous = []
    for page, b in enumerate(briefs, 1):
        lines = b.get("on_slide") if isinstance(b, dict) else None
        if not isinstance(lines, list) or not lines or not all(isinstance(x, str) and slim(x) for x in lines):
            raise ValueError(f"Slide {page} needs an array of visible on_slide strings")
        sid = b.get("id") or b.get("page_id") or str(page)

        def note(code, indices, suggestion, **context):
            remarks.append({"slide": sid, "code": code, "lines": [i + 1 for i in indices],
                            "text": [lines[i] for i in indices], "review": suggestion, **context})

        if q := pair_question(previous, lines):
            note("questions_across_cut", [0], "上一页刚问完，核对这里能否直接给判断、试法或执行条件。", prior=q)
        previous = lines
        copy = list(map(slim, lines))
        scope = [len(QUALIFIES.findall(line)) for line in copy]
        cluster = []
        for i, n in enumerate(scope + [0]):
            if n:
                cluster.append(i)
                continue
            if not cluster:
                continue
            if sum(scope[j] for j in cluster) > 1 or any(MISSING.search(copy[j]) for j in cluster):
                note("stacked_qualifications", cluster,
                     "先核对具体误读风险。能说清记录范围时用带对象的短标签，把待确认的量接到下一步。必要的推断限制、成本和决策条件仍要读得到。")
            cluster = []

        for i, line in enumerate(copy):
            if FILLER.search(line):
                note("preamble", [i], "试读去掉开场铺垫后的原句。先说对象、变化或决定。")
            for code, pattern, why in _LOW_INFO:
                if pattern.search(line):
                    note(code, [i], why)
            if AMOUNT.fullmatch(line):
                amount = re.compile(r"(?<![\d.,+−-])" + re.escape(line))
                if any(amount.search(earlier) for earlier in copy[:i]):
                    note("echoed_amount", [i],
                         "这处大数字是否只是重排已有读数？优先留给决定取舍的差额、例外或结果。核对图中必要直标后再动。")
                if not any(SCENARIO.search(x) for x in copy[max(0, i-1):i+2]):
                    same = [j for j, other in enumerate(copy) if amount.search(other)]
                    scenarios = [j for j, x in enumerate(copy) if SCENARIO.search(x)]
                    if len(same) > 1 and scenarios:
                        note("scenario_distance", sorted(set([i, *scenarios])),
                             "核实大数字是否属于试算。若是，条件、单位和结果连读，实绩另列。")

    layout = repeated_canvas(briefs)
    return {"status": "review" if remarks or layout else "no_pattern_found", "pages": len(briefs),
            "findings": remarks, "layout": layout,
            "limits": "仅定位有上下文的语句，未改写原文。另核原题要求、合规措辞、语义、数值和实渲位置。"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("briefs", type=Path)
    args = parser.parse_args()
    try:
        result = review(json.loads(args.briefs.read_text(encoding="utf-8-sig")))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
