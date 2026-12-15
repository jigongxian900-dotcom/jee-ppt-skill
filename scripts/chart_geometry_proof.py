"""Check a saved edit to one native line or doughnut and two full-slide renders.

Usage: python chart_geometry_proof.py old.pptx edit.pptx 2 old.png edit.png
Use fixed value bounds and straight lines, or solid un-exploded doughnut sectors.
The check measures the visible trace or sectors. Verify captions separately.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from PIL import Image
from pptx import Presentation
from pptx.enum.chart import XL_CHART_TYPE as T
from pptx.oxml.ns import qn

from chart_edit_evidence import snapshot
from reconstruction_evidence import need


def _color(node, path):
    node = node.find("/".join(map(qn, path + ["a:solidFill", "a:srgbClr"])))
    need(node is not None and not len(node), "Use unmodified solid RGB colors")
    return node.get("val").upper()


def _style(shape, count):
    chart = shape.chart
    plot = chart.plots[0]._element
    ser = plot.find(qn("c:ser"))
    if chart.chart_type in (T.LINE, T.LINE_MARKERS):
        axis = chart.value_axis
        low, high = axis.minimum_scale, axis.maximum_scale
        need(low is not None and high is not None and low < high, "Set both value-axis bounds")
        need(not any(x.get("val") == "maxMin" for x in chart._chartSpace.iter(qn("c:orientation")))
             and not list(chart._chartSpace.iter(qn("c:logBase"))), "Use normal linear axes")
        smooth = ser.find(qn("c:smooth"))
        if smooth is None:
            smooth = plot.find(qn("c:smooth"))
        need(smooth is None or smooth.get("val") in ("0", "false"), "Use straight line segments")
        return "line", _color(ser, ["c:spPr", "a:ln"]), low, high
    need(chart.chart_type == T.DOUGHNUT, "Use a native line or doughnut")
    need(not any(int(e.get("val")) for e in ser.iter(qn("c:explosion"))), "Use joined sectors")
    colors = {int(pt.find(qn("c:idx")).get("val")): _color(pt, ["c:spPr"])
              for pt in ser.findall(qn("c:dPt"))}
    need(set(colors) == set(range(count)), "Set every sector fill")
    palette = [colors[i] for i in range(count)]
    for i, col in enumerate(palette):
        need(all(max(abs(x-y) for x, y in zip(bytes.fromhex(col), bytes.fromhex(other))) > 24
                 for other in palette[:i]), "Sector colors too similar to identify")
    start, hole = (plot.find(qn("c:"+tag)) for tag in ("firstSliceAng", "holeSize"))
    return ("doughnut", palette, int(start.get("val")) if start is not None else 0,
            float(hole.get("val").rstrip("%")) / 100 if hole is not None else .5)


def _ink(rgb, color):
    return np.max(np.abs(rgb - np.frombuffer(bytes.fromhex(color), dtype="uint8")), axis=-1) <= 12


def _runs(b):
    return np.flatnonzero(np.diff(np.r_[False, b, False])).reshape(-1, 2)


def _segment(x, y, lo, hi):
    """Fit the interior stroke, away from marker glyphs at the ends."""
    span = hi - lo
    selected = (x >= lo + .17*span) & (x <= hi - .17*span)
    def supported(inliers):
        need(np.unique(x[inliers]).size >= max(9, .47*span), "Straight trace missing or obscured")
    supported(selected)
    # Labels in the same ink may lie above or below the trace. Estimate from
    # separated columns, then keep only a stroke supported across the segment.
    indices = np.flatnonzero(selected)
    sample = indices[::max(1, len(indices)//64)]
    rows, cols = np.where(x[sample, None] - x[sample] >= .25*span)
    need(len(rows), "No stable trend found")
    slopes = (y[sample[rows]] - y[sample[cols]]) / (x[sample[rows]] - x[sample[cols]])
    m = np.median(slopes)
    c = np.median(y[indices] - m*x[indices])
    for _ in range(3):
        selected &= np.abs(m*x + c - y) < 2.5
        supported(selected)
        m, c = np.polyfit(x[selected], y[selected], 1)
    return m, c


def _trace(rgb, color, n, x_limits=None):
    mask = _ink(rgb, color)
    x = np.flatnonzero(mask.any(axis=0))
    need(len(x) > n*16, "Not enough distinct columns to locate line")
    spans = np.diff(np.pad(mask.T, ((0,0), (1,1))), axis=1)
    runs, cuts = np.nonzero(spans)
    centers = (cuts[::2] + cuts[1::2] - 1) / 2
    if x_limits is None:
        # Isolated lettering may share the line ink. Join gaps smaller than a marker.
        groups = np.split(x, np.flatnonzero(np.diff(x) > max(10, .04*mask.shape[1]))+1)
        core = max(groups, key=len)
        x_limits = (core[0], core[-1])
    grid = np.linspace(*x_limits, n)
    need(0 <= grid[0] < grid[-1] < mask.shape[1] and grid[1]-grid[0] >= 20,
         "Use an unclipped, larger plot")
    parts = [_segment(runs[::2], centers, lo, hi) for lo, hi in zip(grid, grid[1:])]
    return grid, parts


def _lines(traces, style, values, offset, shape, fixed):
    _, _, low, high = style
    n = values.shape[1]
    need(values.min() >= low and values.max() <= high, "Values outside the fixed axis")
    # The same x positions and affine value scale must explain every segment in both exports.
    equations, results = [], []
    for row, (grid, segments) in zip(values, traces):
        for i, (slope, intercept) in enumerate(segments):
            for j in (i, i+1):
                equations.append([slope, slope*j, row[j], -1.])
                results.append(-intercept)
    for grid, _ in traces:
        for j in (0, n-1):
            weight = 20 if fixed else .035
            equations.append([weight, weight*j, 0., 0.])
            results.append(weight*grid[j])
    a, step, scale, base = np.linalg.lstsq(equations, results, rcond=None)[0]
    x = a + np.arange(n)*step
    height, width = shape[:2]
    need(scale > 0 and base-scale*low <= height+4 and base-scale*high >= -4
         and (high-low)*scale >= height*.35, "Rendered line scale differs from chart frame")
    need(step > 15 and 0 <= x[0] < x[-1] < width, "Line endpoints outside frame")
    measured = []
    for row, (grid, segments) in zip(values, traces):
        need(max(abs(x-grid)) <= max(8, min(38, step*.16)), "Line categories shifted")
        estimates = [[] for _ in row]
        for i, (slope, intercept) in enumerate(segments):
            for j in (i, i+1):
                val = slope*x[j] + intercept
                need(abs(val - (base - scale*row[j])) < 3.0,
                     "Observed line disagrees with the workbook on a common scale")
                estimates[j].append(val)
        measured.append([np.mean(v) for v in estimates])
    measured = np.array(measured)
    change = np.diff(values, axis=0)[0]
    delta = measured[0] - measured[1]
    need(np.all(np.where(change != 0, (change*delta > 0) & (np.abs(delta) >= 5),
                         np.abs(delta) <= 3)), "Line change is missing, too small or reversed")
    return {"x_px": (x+offset[0]).round(2).tolist(),
            "y_px": (measured+offset[1]).round(2).tolist(),
            "pixels_per_unit": round(float(scale), 6)}


def _angles(rgb, style, row, circle):
    """Measure the boundaries from ink transitions on three independent radii."""
    _, colors, start, hole = style
    need(min(row) > 0 and 0 < hole < .95, "Use positive values and a visible ring")
    expected = np.cumsum(row) / sum(row) * 360
    need(np.min(np.diff(np.r_[0, expected])) > 4, "Sector too narrow for reliable measurement")
    height, width = rgb.shape[:2]
    cx, cy, radius = circle or ((width-1)/2, (height-1)/2, min(width, height)*.47)
    need(radius*(1-hole) >= 12 and
         radius <= min(cx+1, cy+1, width-cx, height-cy), "Ring is clipped or too thin")
    theta = np.radians(start + np.arange(3600)*.1)
    spans = []
    for r in radius * (hole + np.array([.32, .53, .72])*(1-hole)):
        samples = rgb[np.rint(cy-r*np.cos(theta)).astype(int), np.rint(cx+r*np.sin(theta)).astype(int)]
        edges = []
        for i, color in enumerate(colors):
            # Rotate by the centre of the sector so a run crossing zero stays intact.
            mid = ((expected[i-1] if i else 0) + expected[i])/2
            shift = 1800-round(mid*10)
            mask = np.roll(_ink(samples, color), shift)
            runs = _runs(mask)
            need(len(runs) > 0, "Missing sector fill")
            a, b = max(runs, key=lambda pair: pair[1]-pair[0])
            need(a < 1800 < b and mask.sum() - (b-a) < 15, "Discontinuous or misplaced sector")
            edges.append(((a-shift)*.1, (b-shift)*.1))
        left, right = np.array(edges).T
        next_left = np.roll(left, -1)
        next_left[-1] += 360
        need(np.all(next_left-right < 4), "Sector gap too wide for reliable measurement")
        ends = (right+next_left)/2
        need(np.max(np.abs(ends-expected)) < 1.35, "Rendered sector angle differs from workbook")
        spans.append(np.diff(np.r_[ends[-1]-360, ends]))
    return np.median(spans, axis=0)


def _find(pres, page, shape_id):
    need(1 <= page <= len(pres.slides), "Page numbers start at 1")
    shapes = [s for s in pres.slides[page-1].shapes if s.has_chart and
              (shape_id is None or shape_id == s.shape_id)]
    need(len(shapes) == 1, "Specify one top-level chart with --shape-id")
    sh = shapes[0]
    need(not sh.rotation, "Expected unrotated chart")
    return sh


def verify(original, edited, page, render, edited_render, *, shape_id=None, x_limits=None, ring=None):
    """Pixel inputs refer to the whole slide. Reuse the same geometry for both files."""
    paths = list(map(Path, (original, edited, render, edited_render)))
    prs = [Presentation(p) for p in paths[:2]]
    charts = [_find(p, page, shape_id) for p in prs]
    frames = [(p.slide_width, p.slide_height, s.shape_id, s.left, s.top, s.width, s.height)
              for p, s in zip(prs, charts)]
    need(frames[0] == frames[1], "Native chart identity or position changed")
    w, h, sid, left, top, width, height = frames[0]
    need(0 <= left < left+width <= w and 0 <= top < top+height <= h, "Chart is off slide")
    for s in charts:
        need(len(s.chart.plots) == len(s.chart.series) == 1, "Use one native series and plot")
    before, after = (snapshot(s) for s in charts)
    for k in ["categories", "series", "category_range", "value_range"]:
        need(before[k] == after[k], f"Changed source mapping: {k}")
    values = np.array([before["values"], after["values"]], dtype=float)
    need(np.isfinite(values).all() and values.shape[1]>=2, "Provide finite category values")
    need(np.any(values[0] != values[1]) and before["workbook_sha256"] != after["workbook_sha256"],
         "No workbook change")
    style = _style(charts[0], values.shape[1])
    need(style == _style(charts[1], values.shape[1]), "Changed chart appearance or scale")
    with Image.open(render) as a, Image.open(edited_render) as b:
        need(a.size == b.size and abs(a.width*h/w-a.height) <= 2, "Use equal whole-slide renders")
        x0, y0, x1, y1 = (round(v*t) for v, t in zip((left, top, left+width, top+height),
                                                     (a.width/w, a.height/h)*2))
        rgb = [np.asarray(im.crop((x0,y0,x1,y1)).convert("RGB"), dtype=np.int16) for im in (a,b)]
    if style[0] == "line":
        limits = None if x_limits is None else tuple(x-x0 for x in x_limits)
        traces = [_trace(m, style[1], values.shape[1], limits) for m in rgb]
        evidence = _lines(traces, style, values, (x0, y0), rgb[0].shape, limits is not None)
    else:
        circle = None if ring is None else (ring[0]-x0, ring[1]-y0, ring[2])
        angles = np.array([_angles(m, style, row, circle) for m, row in zip(rgb, values)])
        diff = np.diff(angles, axis=0)[0]
        expected = np.diff(values / values.sum(axis=1, keepdims=True)*360, axis=0)[0]
        need(max(abs(diff)) >= 4 and max(abs(diff-expected)) < 2,
             "Missing or inconclusive change in rendered sector spans")
        evidence = {"degrees": angles.round(2).tolist(), "start_clockwise_deg": style[2]}
    return {"page": page, "shape_id": sid, "kind": style[0], "before": before, "after": after,
            "matched_caches": True, "geometry": evidence,
            "sha256": [sha256(p.read_bytes()).hexdigest() for p in paths]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("original", "edited", "page", "render", "edited_render"):
        parser.add_argument(arg, type=int if arg=="page" else str)
    parser.add_argument("--shape-id", type=int)
    parser.add_argument("--x-limits", type=float, nargs=2, metavar=("FIRST_PX", "LAST_PX"))
    parser.add_argument("--ring", type=float, nargs=3, metavar=("CX", "CY", "RADIUS"))
    try:
        print(json.dumps(verify(**vars(parser.parse_args())), ensure_ascii=False))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
