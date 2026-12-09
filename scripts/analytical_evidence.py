"""Machine-check the source/period/delta contract for decisive before/after bars."""
from decimal import Decimal, DecimalException, ROUND_HALF_UP
import re
from urllib.parse import urlparse


PROFILE = "source_delta_v1"
MONTH = re.compile(r"^\d{4}-(?:0[1-9]|1[0-2])$")


def _text(d, k):
    x = d.get(k)
    if not isinstance(x, str) or not x.strip():
        raise ValueError(f"Record analytics_evidence.{k}.")
    return x.strip()


def _num(x):
    if type(x) not in (str, int, float):
        raise ValueError("An unknown observation must not be used as zero.")
    try:
        d = Decimal(str(x))
    except DecimalException as e:
        raise ValueError("Invalid raw value.") from e
    if not d.is_finite():
        raise ValueError("A raw value must be finite.")
    return d


def contract(e):
    if not isinstance(e, dict) or e.get("kind") != PROFILE:
        raise ValueError("Provide a source_delta_v1 analytical record.")
    metric, scope, unit = (_text(e, k) for k in ("metric", "scope", "unit"))
    old, new, comp = (_text(e, k) for k in ("prior_period", "current_period", "comparison"))
    if not MONTH.fullmatch(old) or not MONTH.fullmatch(new):
        raise ValueError("Use exact YYYY-MM observation periods, not a fiscal or YTD label.")
    oy, om = [int(x) for x in old.split("-")]
    ny, nm = [int(x) for x in new.split("-")]
    distance = (ny - oy) * 12 + nm - om
    if distance != {"yoy": 12, "mom": 1}.get(comp):
        raise ValueError("Comparison basis does not match the documented periods.")
    parsed = urlparse(_text(e, "source"))
    if parsed.scheme not in {"https", "http", "asset"} or not parsed.netloc:
        raise ValueError("Give the inspectable source URL or local asset ID.")
    _text(e, "source_location")
    state = _text(e, "source_state")
    if state not in {"observed", "synthetic"}:
        raise ValueError("Do not report a pending period, forecast, or unknown field as an observed fact.")
    conflicts = e.get("source_conflicts")
    if not isinstance(conflicts, list):
        raise ValueError("Record source_conflicts, even when none were found.")
    for c in conflicts:
        if not isinstance(c, dict):
            raise ValueError("Each source conflict needs its decision and basis.")
        _text(c, "issue")
        _text(c, "resolution")
        _text(c, "basis")
    divisor = _num(e.get("display_divisor"))
    if divisor <= 0:
        raise ValueError("Display scale must be positive.")
    rows = e.get("rows")
    if not isinstance(rows, list) or len(rows) < 2:
        raise ValueError("Record all categories making up the control total.")
    seen, entries = set(), []
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Each raw source category must be an object.")
        name = _text(row, "name")
        if name in seen:
            raise ValueError("Do not repeat a category or add a separate plotted total.")
        seen.add(name)
        a, b = _num(row.get("prior")), _num(row.get("current"))
        entries.append((name, a, b, b-a))
    prior, current = _num(e.get("prior_total")), _num(e.get("current_total"))
    if (sum(r[1] for r in entries), sum(r[2] for r in entries)) != (prior, current):
        raise ValueError("Categories do not reconcile to both source totals.")
    if "growth_denominator" in e and e["growth_denominator"] != "prior_total":
        raise ValueError("Use previous-period total for overall growth, not net growth or current volume.")
    return {"metric": metric, "scope": scope, "unit": unit, "prior":old, "current":new,
            "comp":comp, "state":state, "divisor": divisor, "rows":entries, "total_delta":current-prior}


def verify_chart_values(page, chart):
    evidence = page.get("analytics_evidence")
    if evidence is None:
        if page.get("first_draft_standard") == "source_exact_v1":
            raise ValueError("The source-exact route needs raw analytical evidence.")
        return None
    a = contract(evidence)
    chart_data = chart.get("spec", {}).get("data", {})
    ordered = [r[0] for r in a["rows"]]
    values = [r[3]/a["divisor"] for r in a["rows"]]
    ss = chart_data.get("series", [])
    if (chart_data.get("categories") != ordered or len(ss) != 1
        or [_num(v) for v in ss[0].get("values", [])] != values):
        raise ValueError("Chart order or values disagree with source-derived, unrounded changes.")
    return {"series": ordered, "values": [str(v) for v in values],
            "total_delta": str(a["total_delta"]), "periods": [a["prior"], a["current"]],
            "source_state": a["state"], "unit": a["unit"]}


def compile_data_authority(brief, *, plate=False):
    route = brief.get("source_data_authority")
    if route is None:
        return ""
    if route != PROFILE:
        raise ValueError("Unknown source_data_authority.")
    a = contract(brief.get("analytics_evidence"))
    if plate:
        return ("这是一张无字无图表底板。数据区连续低纹理，不能画参考刻度、表格、可计数图标或伪柱。"
                "精准图表将由源数据渲染并作为独立前景放回。")
    return (f"【分析口径（供核查，不上屏）】\n{a['scope']}；{a['metric']}；原始单位 {a['unit']}；"
            f"对比 {a['prior']} → {a['current']}，口径 {a['comp']}，来源状态 {a['state']}。\n"
            "此为全幅构图探索，图形仅校准空间。真实数据柱、刻度、正负方向和读数由同一源表在下一步生成，"
            "不得直接把手绘模型几何作为正式精准证据。")
