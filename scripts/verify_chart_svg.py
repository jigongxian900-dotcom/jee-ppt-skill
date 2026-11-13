"""Verify explicitly annotated bump-chart circles and horizontal SVG bars.

Input is an independently prepared JSON chart contract plus the actual SVG.
This checks only supported marks and labels. It is not an Office rendering,
source provenance, line interpolation, or visual-quality test.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import xml.etree.ElementTree as ET
from pathlib import Path



# The checker compares authored SVG coordinates, not a computed browser scene.
# Large tolerances can erase meaningful chart differences; the default stays 0.75.
MAX_TOLERANCE = 5.0
CHECKER_PATH = Path(__file__).resolve()
CHECKER_SHA256 = hashlib.sha256(CHECKER_PATH.read_bytes()).hexdigest()


def unresolved_rendering(root, scope, svg_bytes):
    """Return unparsed rendering mechanisms instead of certifying raw attributes."""
    reasons = set()
    if b"<?xml-stylesheet" in svg_bytes.lower():
        reasons.add("external XML stylesheet")
    for el in root.iter():
        name = local_name(el)
        if name == "style" and text_content(el):
            reasons.add("SVG stylesheet")
        elif name in {"script", "animate", "animateMotion", "animateTransform", "set"}:
            reasons.add("dynamic SVG content")
        elif name == "link":
            reasons.add("linked style or external content")
    for el in scope:
        name = local_name(el)
        if el.get("transform"):
            reasons.add("SVG transform")
        if (el.get("style") or "").strip():
            reasons.add("inline CSS")
        if el.get("hidden") is not None:
            reasons.add("hidden content")
        if name in {"defs", "symbol", "clipPath", "mask", "pattern", "marker", "use", "switch", "foreignObject"}:
            reasons.add("non-direct or conditional SVG content")
        if name == "svg" and el is not root:
            reasons.add("nested SVG viewport")
        for attr, default in (("display", "inline"), ("visibility", "visible")):
            value = el.get(attr)
            if value is not None and value.strip().lower() != default:
                reasons.add("visibility or display override")
        for attr in ("opacity", "fill-opacity", "stroke-opacity"):
            value = el.get(attr)
            if value is not None:
                try:
                    opaque = number(value, attr) == 1
                except ValueError:
                    opaque = False
                if not opaque:
                    reasons.add("opacity override")
        for attr in ("clip-path", "mask", "filter"):
            value = el.get(attr)
            if value is not None and value.strip().lower() != "none":
                reasons.add("clipping, mask or filter")
        fill = (el.get("fill") or "").strip().lower()
        if fill in {"none", "transparent"} or fill.startswith(("url(", "rgba(", "hsla(")):
            reasons.add("unresolved or invisible fill")
    return sorted(reasons)

def local_name(el):
    return el.tag.rsplit("}", 1)[-1]


def number(value, field):
    if isinstance(value, bool):
        raise ValueError(f"{field} must be a finite number")
    try:
        v = float(value)
    except (ValueError, TypeError) as exc:
        raise ValueError(f"{field} must be a finite number") from exc
    if not math.isfinite(v):
        raise ValueError(f"{field} must be a finite number")
    return v


def close(a, b, tolerance):
    return abs(number(a, "actual coordinate") - number(b, "expected coordinate")) <= tolerance


def text_content(el):
    return "".join(el.itertext()).strip()


def one_by_id(root, chart_id):
    matches = [el for el in root.iter() if el.get("id") == chart_id]
    if len(matches) != 1:
        raise ValueError(f"chart id {chart_id!r}: expected one SVG object, got {len(matches)}")
    return matches[0]


def keyed(elements, attributes, label, errors):
    result = {}
    for el in elements:
        key = tuple(el.get(a) for a in attributes)
        if any(v is None for v in key):
            errors.append(f"{label}: missing {attributes}")
        elif key in result:
            errors.append(f"{label}: duplicate key {key}")
        else:
            result[key] = el
    return result


def font_fit(font_path, font_size, label, radius, padding):
    if not font_path:
        return None, "font path not supplied"
    try:
        from PIL import ImageFont
        # Using a scaled font retains precision for small SVG sizes.
        scale = 4
        font = ImageFont.truetype(str(font_path), max(1, round(font_size * scale)))
        left, top, right, bottom = font.getbbox(label)
        width, height = (right - left) / scale, (bottom - top) / scale
        needed = math.hypot(width / 2 + padding, height / 2 + padding)
        return needed <= radius, f"text={width:.2f}x{height:.2f}px, radius={radius:.2f}px, needed={needed:.2f}px"
    except (ImportError, OSError, ValueError) as exc:
        return None, f"font measurement unavailable: {exc}"


def validate_bump(group, spec, tolerance, font_path):
    errors, font_notes = [], []
    periods = spec["periods"]
    if not isinstance(periods, list) or len(periods) < 2 or len(set(periods)) != len(periods):
        raise ValueError("bump periods must have at least two unique entries")
    limit_value = number(spec["rank_limit"], "rank_limit")
    if not limit_value.is_integer() or limit_value < 2:
        raise ValueError("rank_limit must be at least 2")
    limit = int(limit_value)
    plot = spec["plot"]
    x0, y0, width, height = (number(plot[k], "plot." + k) for k in ("x", "y", "w", "h"))
    if width <= 0 or height <= 0:
        raise ValueError("plot dimensions must be positive")
    source = {}
    for point in spec["values"]:
        key = (str(point["series"]), str(point["period"]))
        if key in source:
            raise ValueError(f"duplicate source point: {key}")
        if key[1] not in periods:
            raise ValueError(f"unknown period: {key[1]}")
        rank = point.get("rank")
        if rank is not None:
            rank_num = number(rank, "rank")
            if not rank_num.is_integer() or rank_num < 1:
                raise ValueError(f"invalid rank for {key}")
            rank = int(rank_num)
        source[key] = rank
    expected = {key: rank for key, rank in source.items() if rank is not None and rank <= limit}
    circles = keyed((e for e in group.iter() if local_name(e) == "circle" and e.get("data-role") == "rank-point"),
                    ("data-series", "data-period"), "rank point", errors)
    labels = keyed((e for e in group.iter() if local_name(e) == "text" and e.get("data-role") == "rank-label"),
                   ("data-series", "data-period"), "rank label", errors)
    if set(circles) != set(expected):
        errors.append(f"rank points differ: missing={sorted(set(expected)-set(circles))}; extra={sorted(set(circles)-set(expected))}")
    if set(labels) != set(expected):
        errors.append(f"rank labels differ: missing={sorted(set(expected)-set(labels))}; extra={sorted(set(labels)-set(expected))}")
    for key, rank in expected.items():
        if key not in circles or key not in labels:
            continue
        circle, label = circles[key], labels[key]
        x = x0 + width * periods.index(key[1]) / (len(periods) - 1)
        y = y0 + height * (rank - 1) / (limit - 1)
        if not close(circle.get("cx"), x, tolerance) or not close(circle.get("cy"), y, tolerance):
            errors.append(f"{key}: rank {rank} has wrong center")
        if not close(label.get("x"), circle.get("cx"), tolerance) or not close(label.get("y"), circle.get("cy"), tolerance):
            errors.append(f"{key}: rank label not centered on point")
        if label.get("text-anchor") != "middle" or label.get("dominant-baseline") not in ("middle", "central"):
            errors.append(f"{key}: rank label requires centered anchor and baseline")
        if text_content(label) != str(rank) or len(list(label)) > 0:
            errors.append(f"{key}: rank label wrong or split into spans")
        size = number(label.get("font-size"), "font-size")
        radius = number(circle.get("r"), "radius")
        if size <= 0 or radius <= 0:
            errors.append(f"{key}: non-positive label size or circle radius")
            continue
        fit, detail = font_fit(font_path, size, str(rank), radius, number(spec.get("label_padding", 1), "label_padding"))
        font_notes.append({"key": list(key), "status": "pass" if fit else "not_run" if fit is None else "fail", "detail": detail})
        if fit is False:
            errors.append(f"{key}: rank label does not fit its circle ({detail})")
    font_status = "fail" if any(x["status"] == "fail" for x in font_notes) else (
        "not_run" if not font_notes or any(x["status"] == "not_run" for x in font_notes) else "pass")
    return {"status": "fail" if errors else "not_run" if font_status != "pass" else "pass",
            "kind": "bump", "points": len(expected), "errors": errors,
            "font_check": font_status, "font_evidence": font_notes,
            "not_checked": ["line interpolation and gaps", "Office rendering", "data provenance"]}


def validate_bars(group, spec, tolerance):
    errors = []
    plot = spec["plot"]
    x0, width = number(plot["x"], "plot.x"), number(plot["w"], "plot.w")
    maximum = number(spec["max_value"], "max_value")
    if width <= 0 or maximum <= 0:
        raise ValueError("bar plot width and max_value must be positive")
    source = {}
    for record in spec["values"]:
        key = (str(record["key"]),)
        if key in source:
            raise ValueError(f"duplicate source bar: {key}")
        value = number(record["value"], "bar value")
        if value < 0 or value > maximum:
            raise ValueError(f"bar value outside declared range: {key}")
        source[key] = record
    bars = keyed((e for e in group.iter() if local_name(e) == "rect" and e.get("data-role") == "bar"),
                 ("data-key",), "bar", errors)
    if set(bars) != set(source):
        errors.append(f"bars differ: missing={sorted(set(source)-set(bars))}; extra={sorted(set(bars)-set(source))}")
    labels = keyed((e for e in group.iter() if local_name(e) == "text" and e.get("data-role") == "bar-label"),
                   ("data-key",), "bar label", errors)
    declared_labels = {key for key, record in source.items() if "label" in record}
    if set(labels) != declared_labels:
        errors.append(f"value labels differ: missing={sorted(declared_labels-set(labels))}; extra={sorted(set(labels)-declared_labels)}")
    for key, record in source.items():
        if key not in bars:
            continue
        bar = bars[key]
        expected_width = width * float(record["value"]) / maximum
        if not close(bar.get("x"), x0, tolerance) or not close(bar.get("width"), expected_width, tolerance):
            errors.append(f"{key}: bar geometry does not match source value")
        if "label" in record and (key not in labels or text_content(labels[key]) != str(record["label"])):
            errors.append(f"{key}: value label does not match declared label")
    return {"status": "fail" if errors else "pass", "kind": "bar_h", "bars": len(source), "errors": errors,
            "not_checked": ["vertical alignment across panels", "Office rendering", "data provenance"]}


def verify(source_path, svg_path, font_path=None, tolerance=0.75):
    tolerance = number(tolerance, "tolerance")
    if not 0 <= tolerance <= MAX_TOLERANCE:
        raise ValueError(f"tolerance must be between 0 and {MAX_TOLERANCE} SVG units")
    # Hash the same byte snapshots used by parsing, not a later reread.
    source_bytes = Path(source_path).read_bytes()
    svg_bytes = Path(svg_path).read_bytes()
    hashes = {"source": hashlib.sha256(source_bytes).hexdigest(),
              "svg": hashlib.sha256(svg_bytes).hexdigest(),
              "checker": CHECKER_SHA256}
    if font_path:
        try:
            hashes["font"] = hashlib.sha256(Path(font_path).read_bytes()).hexdigest()
        except OSError:
            pass  # font_fit records unavailable font measurement as not_run.
    contract = json.loads(source_bytes.decode("utf-8-sig"))
    root = ET.fromstring(svg_bytes)
    parents = {child: parent for parent in root.iter() for child in parent}
    specs = contract.get("charts")
    if not isinstance(specs, list) or not specs:
        raise ValueError("at least one chart contract is required")
    ids = [s["id"] for s in specs]
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate chart ids in source")
    results = []
    for spec in specs:
        chart_id = spec["id"]
        try:
            group = one_by_id(root, chart_id)
            ancestors = []
            current = group
            while current in parents:
                current = parents[current]
                ancestors.append(current)
            unsupported = unresolved_rendering(root, [*ancestors, *group.iter()], svg_bytes)
            if unsupported:
                result = {"kind": spec.get("type"), "status": "not_run", "errors": [],
                          "reason": "Unparsed rendering features: " + ", ".join(unsupported),
                          "unsupported_features": unsupported}
            elif spec["type"] == "bump":
                result = validate_bump(group, spec, tolerance, font_path)
            elif spec["type"] == "bar_h":
                result = validate_bars(group, spec, tolerance)
            else:
                result = {"kind": spec.get("type"), "status": "not_run", "errors": [],
                          "reason": "unsupported chart type"}
        except (KeyError, ValueError, TypeError) as exc:
            result = {"kind": spec.get("type"), "status": "fail", "errors": [str(exc)]}
        results.append({"id": chart_id, **result})
    status = "fail" if any(c["status"] == "fail" for c in results) else (
        "not_run" if any(c["status"] == "not_run" for c in results) else "pass")
    return {"status": status, "source": str(Path(source_path)), "svg": str(Path(svg_path)),
            "checker": str(CHECKER_PATH), "hash_algorithm": "sha256", "hashes": hashes,
            "parameters": {"tolerance": tolerance, "font": str(font_path) if font_path else None},
            "charts": results, "boundary": "Only declared SVG marks and labels without CSS or unresolved rendering features are checked; actual Office and visual QA remain separate."}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", help="independent JSON chart contract")
    parser.add_argument("svg", help="actual authored SVG")
    parser.add_argument("--font", help="local font file for measuring rank labels")
    parser.add_argument("--tolerance", type=float, default=0.75, help="coordinate tolerance in SVG units; finite range 0..5")
    parser.add_argument("--out", help="optional JSON result path")
    args = parser.parse_args()
    try:
        result = verify(args.source, args.svg, args.font, args.tolerance)
    except (OSError, ET.ParseError, ValueError, KeyError, TypeError) as exc:
        result = {"status": "fail", "errors": [str(exc)]}
    report = json.dumps(result, ensure_ascii=False, indent=2)
    if args.out:
        Path(args.out).write_text(report + "\n", encoding="utf-8")
    print(report)
    return {"pass": 0, "fail": 2, "not_run": 3}[result["status"]]


if __name__ == "__main__":
    sys.exit(main())
