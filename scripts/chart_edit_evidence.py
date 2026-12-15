"""Read-only consistency check for a saved native bar edit and its two slide renders.

This tests a specific chart in a copy. It does not drive Office, infer the
renderer, or prove that separately placed captions update automatically.
"""
from hashlib import sha256
from math import isclose
import re

from PIL import Image
from pptx.oxml.ns import qn

from reconstruction_evidence import compact, need, shapes_in


def bars(prs, i):
    """Only ungrouped, single-series, two-dimensional clustered bars."""
    from pptx.enum.chart import XL_CHART_TYPE as T
    result, other = {}, []
    for shape in shapes_in(prs.slides[i].shapes):
        if not shape.has_chart:
            continue
        chart = shape.chart
        if (shape._element.getparent().tag == qn("p:spTree")
                and len(chart.plots) == 1 and len(chart.series) == 1
                and chart.chart_type in (T.BAR_CLUSTERED, T.COLUMN_CLUSTERED)):
            need(shape.shape_id not in result, "Duplicate chart shape ID")
            result[shape.shape_id] = shape
        else:
            other.append(shape.shape_id)
    return result, other


def points(cache, n):
    need(cache is not None, "Missing chart cache")
    pts = cache.findall(qn("c:pt"))
    count = cache.find(qn("c:ptCount"))
    need(count is not None and int(count.get("val")) == len(pts) == n
         and sorted(int(p.get("idx")) for p in pts) == list(range(n)),
         "Incomplete or duplicate chart cache indices")
    return [p.findtext(qn("c:v")) for p in sorted(pts, key=lambda p: int(p.get("idx")))]


def snapshot(shape):
    from chart_bindings import _chart_snapshot, _number
    source = _chart_snapshot(shape)
    series = source["series"][0]
    values = [_number(v) for v in series["values"]]
    cats = source["categories"]
    need(cats and len(set(cats)) == len(cats) and all(isinstance(x, str) and x.strip() for x in cats),
         "Use distinct text categories for this bar proof")
    plot = shape.chart.plots[0]._element
    ser = plot.find(qn("c:ser"))
    val = ser.find(qn("c:val") + "/" + qn("c:numRef"))
    cat = ser.find(qn("c:cat") + "/" + qn("c:strRef"))
    need(val is not None and cat is not None, "Expected explicit source ranges for bars")
    cache = points(val.find(qn("c:numCache")), len(values))
    need(all(isclose(float(a), b, rel_tol=1e-12) for a, b in zip(cache, values)),
         "Chart value cache differs from embedded workbook")
    need(points(cat.find(qn("c:strCache")), len(cats)) == cats,
         "Category cache differs from embedded workbook")
    return {"categories": cats, "series": series["name"], "values": values,
            "value_range": val.findtext(qn("c:f")), "category_range": cat.findtext(qn("c:f")),
            "workbook_sha256": sha256(source["blob"]).hexdigest()}


def layout(prs, shape):
    chart = shape.chart
    plot = chart.plots[0]._element
    ser = plot.find(qn("c:ser"))
    column = plot.find(qn("c:barDir")).get("val") == "col"
    axis = chart._chartSpace.find(".//" + qn("c:catAx"))
    orientation = axis.find(qn("c:scaling") + "/" + qn("c:orientation")) if axis is not None else None
    reverse = orientation is not None and orientation.get("val") == "maxMin"
    fill_path = "/".join(map(qn, ("c:spPr", "a:solidFill", "a:srgbClr")))
    default = ser.find(fill_path)
    colors = {int(p.find(qn("c:idx")).get("val")): p.find(fill_path) for p in ser.findall(qn("c:dPt"))}
    palette = []
    for i in range(len(chart.series[0].values)):
        fill = colors.get(i, default)
        need(fill is not None and re.fullmatch("[0-9a-fA-F]{6}", fill.get("val", "")),
             "Bar proof needs an explicit solid RGB series or point fill")
        palette.append(fill.get("val").upper())
    w, h = prs.slide_width, prs.slide_height
    box = (shape.left / w, shape.top / h, (shape.left + shape.width) / w, (shape.top + shape.height) / h)
    need(0 <= box[0] < box[2] <= 1 and 0 <= box[1] < box[3] <= 1 and not shape.rotation,
         "Expected unrotated on-slide chart")
    return box, column, reverse, palette


def measure(image, geometry):
    """Find solid, parallel runs along the actual value axis inside the native frame."""
    import numpy as np

    box, column, reverse, palette = geometry
    cut = tuple(round(x * image.size[i % 2]) for i, x in enumerate(box))
    rgb = np.asarray(image.crop(cut).convert("RGB"), dtype=np.int16)
    # Reduce both directions to rows of pixels growing right from zero.
    if column:
        rgb = rgb[::-1].transpose(1, 0, 2)
    rects = []
    for color in sorted(set(palette)):
        ink = np.all(np.abs(rgb - list(bytes.fromhex(color))) <= 12, axis=2)
        starts = ink.argmax(axis=1)
        ends = ink.shape[1] - ink[:, ::-1].argmax(axis=1)
        spans = ends - starts
        solid = (spans >= 4) & (ink.sum(axis=1) >= 0.95 * spans)
        # Ignore glyph strokes. Require a block of adjacent scans with matching ends.
        cuts = np.flatnonzero(np.diff(np.r_[False, solid, False]))
        for lo, hi in cuts.reshape(-1, 2):
            if hi - lo < 4:
                continue
            left = int(np.median(starts[lo:hi]))
            right = int(np.median(ends[lo:hi]))
            stable = (abs(starts[lo:hi] - left) <= 2) & (abs(ends[lo:hi] - right) <= 2)
            if stable.sum() >= max(4, (hi - lo) * 0.8):
                rects.append((int(lo), int(hi), left, right, color))
    rects.sort(reverse=(reverse == column))
    need([r[4] for r in rects] == palette, "Cannot locate a distinct rendered bar for every category")
    return rects


def verify_pair(original, edited, first, second, render, edited_render):
    before, after = snapshot(first), snapshot(second)
    for key in ("categories", "series", "category_range", "value_range"):
        need(before[key] == after[key], "Edited chart changed its source mapping: " + key)
    old, new = before["values"], after["values"]
    if old == new:
        return None
    need(before["workbook_sha256"] != after["workbook_sha256"], "Embedded workbook unchanged")
    need(min(old + new) > 0, "Positive, nonzero bars required for automatic length measurement")
    need(edited_render is not None, "Missing edited_render for a changed native chart")
    geometry = layout(original, first)
    need(geometry == layout(edited, second), "Chart frame, orientation or fill changed during edit")
    with Image.open(render) as a, Image.open(edited_render) as b:
        need(a.size == b.size, "Re-render both decks at the same size")
        left, right = measure(a, geometry), measure(b, geometry)
    need(all(max(abs(u - v) for u, v in zip(x[:3], y[:3])) <= 2 for x, y in zip(left, right)),
         "Rendered bars moved between exports")
    origins = [r[2] for r in left + right]
    need(max(origins) - min(origins) <= 2, "Rendered bars lack a common zero")
    lengths = [r[3] - r[2] for r in left + right]
    # One scale across BOTH renders. A new crop or an auto-rescaled axis cannot pass.
    scale = max(lengths) / max(old + new)
    need(all(abs(v * scale - n) <= 3 for v, n in zip(old + new, lengths)),
         "Rendered bar lengths disagree with workbook values on a common scale")
    events = []
    for i, (x, y) in enumerate(zip(old, new)):
        if x == y:
            continue
        m, n = lengths[i], lengths[i + len(old)]
        need(abs(n - m) >= 4 and (n - m) * (y - x) > 0,
             "Change too small or opposite to the movement of the rendered bar")
        events.append({"category": before["categories"][i], "before": x, "after": y,
                       "before_px": m, "after_px": n})
    return {"shape_id": first.shape_id, "kind": "column" if geometry[1] else "bar",
            "before": before, "after": after, "matched_caches": True, "changes": events}


def page_edits(original, edited, i, render, edited_render):
    first, other = bars(original, i)
    second, remaining = bars(edited, i)
    need(first.keys() == second.keys() and other == remaining, "Native chart coverage changed")
    checked, unchecked = [], list(other)
    for key, shape in first.items():
        event = verify_pair(original, edited, shape, second[key], render, edited_render)
        if event is None:
            unchecked.append(key)
        else:
            checked.append(event)
    return checked, unchecked, bool(first)


def direct_labels(rows, copy, edited_text, events):
    """Check literal single-unit category/value labels placed outside a native chart."""
    need(len(events) == 1 and isinstance(rows, list), "Bind direct labels to exactly one changed chart")
    event = events[0]
    before, after = event["before"], event["after"]
    need(len(rows) == len(before["categories"]), "Missing chart source row")
    native = "".join(edited_text.values())
    for raw, cat, x, y in zip(rows, before["categories"], before["values"], after["values"]):
        need(raw in copy and compact(raw).startswith(compact(cat)), "Category missing from frozen source row")
        suffix = compact(raw)[len(compact(cat)):]
        match = re.fullmatch(r"([0-9]+(?:,[0-9]{3})*(?:\.[0-9]+)?)([^0-9%]*)", suffix)
        need(match and isclose(float(match[1].replace(",", "")), x, rel_tol=1e-12),
             "Workbook value differs from frozen direct label")
        pattern = (re.escape(compact(cat)) + r"([0-9]+(?:,[0-9]{3})*(?:\.[0-9]+)?)(?![0-9.,])"
                   + re.escape(match[2]))
        values = re.findall(pattern, native)
        need(len(values) == 1 and isclose(float(values[0].replace(",", "")), y, rel_tol=1e-12),
             f"Edited direct label is missing, stale or ambiguous: {cat}")
    event["direct_labels_matched"] = True
