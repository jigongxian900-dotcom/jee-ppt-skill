#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""slide-master 结构示意图引擎：把结构关系编译为可编辑矢量图元。

与 engine.py 的 _chart_ops（数据图表）并列，本模块管**结构/关系**：
流程图、泳道图、树、思维导图、韦恩图、金字塔、时间轴、2x2 之外的层级图。

所有输出都是可选中、可移动、可改色的 text/rect/line/dot/path 图元，
与既有引擎一致：shape_editable=true, data_editable=false。

用法：
  python diagram_ops.py --spec diagram_spec.json --out ops.json
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

INK = '#292929'
MUTED = '#6F7075'
RED = '#C8102E'
DARK = '#861A32'
LIGHT = '#F2A9B7'
GRAY = '#8A8D93'
RULE = '#B9BBC0'


def _text(i, text, x, y, w, h, size, color, bold=False, align='left'):
    return {'id': i, 'kind': 'text', 'text': text, 'x': x, 'y': y, 'w': w, 'h': h,
            'size': size, 'color': color, 'bold': bold, 'align': align}


def _rect(i, x, y, w, h, color):
    return {'id': i, 'kind': 'rect', 'x': x, 'y': y, 'w': w, 'h': h, 'color': color}


def _line(i, x1, y1, x2, y2, color=RULE, width=2):
    return {'id': i, 'kind': 'path', 'points': [[x1, y1], [x2, y2]], 'color': color, 'width': width, 'fill': None}


def _dot(i, x, y, color):
    return {'id': i, 'kind': 'dot', 'x': x - 5, 'y': y - 5, 'w': 10, 'h': 10, 'color': color}


def flowchart(spec, x, y):
    """流程图：节点 + 有向边。支持纵向或横向。"""
    d = spec.get('data', {})
    nodes = d.get('nodes', [])
    edges = d.get('edges', [])
    if not nodes:
        raise ValueError('flowchart requires nodes')
    ids = {n['id'] for n in nodes}
    for e in edges:
        if e.get('from') not in ids or e.get('to') not in ids:
            raise ValueError('flowchart edge references unknown node')
    W, H = spec.get('size', [1000, 560])
    horiz = d.get('direction') == 'horizontal'
    ops = []
    pos = {}
    if horiz:
        slot = (W - 160) / len(nodes)
        for i, n in enumerate(nodes):
            pos[n['id']] = (x + 80 + slot * i, y + H / 2)
    else:
        slot = (H - 120) / len(nodes)
        for i, n in enumerate(nodes):
            pos[n['id']] = (x + W / 2, y + 60 + slot * i)
    nw, nh = (120, 54) if horiz else (200, 52)
    for i, n in enumerate(nodes):
        px, py = pos[n['id']]
        col = RED if n.get('emphasis') else DARK
        ops.append(_rect(f'node-{n["id"]}', px - nw / 2, py - nh / 2, nw, nh, col))
        ops.append(_text(f'node-label-{n["id"]}', n.get('label', n['id']), px - nw / 2, py - 11, nw, 22, 15, '#FFFFFF', True, 'center'))
    for j, e in enumerate(edges):
        ax, ay = pos[e['from']]
        bx, by = pos[e['to']]
        if horiz:
            ops.append(_line(f'edge-{j}', ax + nw / 2, ay, bx - nw / 2, by, RULE, 2))
        else:
            ops.append(_line(f'edge-{j}', ax, ay + nh / 2, bx, by - nh / 2, RULE, 2))
        if e.get('label'):
            mx, my = (ax + bx) / 2, (ay + by) / 2
            ops.append(_text(f'edge-label-{j}', e['label'], mx - 45, my - 20, 90, 18, 11, MUTED, False, 'center'))
    return ops


def swimlane(spec, x, y):
    """泳道图：角色泳道 × 步骤节点。"""
    d = spec.get('data', {})
    lanes = d.get('lanes', [])
    steps = d.get('steps', [])
    if not lanes or not steps:
        raise ValueError('swimlane requires lanes and steps')
    W, H = spec.get('size', [1100, 560])
    labw = 120
    lane_h = H / len(lanes)
    lane_idx = {l['id']: i for i, l in enumerate(lanes)}
    ops = []
    for i, l in enumerate(lanes):
        ly = y + lane_h * i
        ops.append(_rect(f'lane-{i}', x, ly, W, lane_h - 2, '#F7F2F3' if i % 2 == 0 else '#FBF7F0'))
        ops.append(_text(f'lane-label-{i}', l.get('name', l['id']), x + 6, ly + lane_h / 2 - 12, labw - 12, 24, 14, INK, True))
    slot = (W - labw - 40) / max(1, len(steps))
    nw, nh = min(140, slot - 20), 46
    pos = {}
    for k, s in enumerate(steps):
        li = lane_idx.get(s.get('lane'))
        if li is None:
            raise ValueError('swimlane step references unknown lane')
        cx = x + labw + 20 + slot * (k + 0.5)
        cy = y + lane_h * li + lane_h / 2
        pos[k] = (cx, cy)
        col = RED if s.get('emphasis') else DARK
        ops.append(_rect(f'step-{k}', cx - nw / 2, cy - nh / 2, nw, nh, col))
        ops.append(_text(f'step-label-{k}', s.get('label', f'步骤{k+1}'), cx - nw / 2, cy - 10, nw, 20, 13, '#FFFFFF', True, 'center'))
    for k in range(len(steps) - 1):
        ax, ay = pos[k]
        bx, by = pos[k + 1]
        ops.append(_line(f'arrow-{k}', ax + nw / 2, ay, bx - nw / 2, by, RULE, 2))
    return ops


def tree(spec, x, y):
    """树/层级图：根 → 子节点，纵向分层。"""
    d = spec.get('data', {})
    root = d.get('root')
    if not root:
        raise ValueError('tree requires root')
    W, H = spec.get('size', [1000, 560])
    levels = []

    def walk(node, depth):
        while len(levels) <= depth:
            levels.append([])
        levels[depth].append(node)
        for c in node.get('children', []):
            walk(c, depth + 1)

    walk(root, 0)
    ops = []
    nw, nh = 150, 44
    pos = {}
    for di, lv in enumerate(levels):
        yy = y + 40 + (H - 80) * di / max(1, len(levels) - 1) if len(levels) > 1 else y + H / 2
        for k, n in enumerate(lv):
            xx = x + W * (k + 0.5) / len(lv)
            pos[id(n)] = (xx, yy)
            col = RED if di == 0 else (DARK if di == 1 else GRAY)
            ops.append(_rect(f'node-{id(n)}', xx - nw / 2, yy - nh / 2, nw, nh, col))
            ops.append(_text(f'label-{id(n)}', n.get('label', ''), xx - nw / 2, yy - 10, nw, 20, 13, '#FFFFFF', True, 'center'))
    for di in range(1, len(levels)):
        for n in levels[di]:
            parent = None
            for p in levels[di - 1]:
                if n in p.get('children', []):
                    parent = p
                    break
            if parent:
                ax, ay = pos[id(parent)]
                bx, by = pos[id(n)]
                ops.append(_line(f'edge-{id(n)}', ax, ay + nh / 2, bx, by - nh / 2, RULE, 2))
    return ops


def mindmap(spec, x, y):
    """思维导图：中心 + 放射分支（左/右）。"""
    d = spec.get('data', {})
    center = d.get('center', {})
    branches = d.get('branches', [])
    if not branches:
        raise ValueError('mindmap requires branches')
    W, H = spec.get('size', [1000, 560])
    cx, cy = x + W / 2, y + H / 2
    ops = [_dot('center-dot', cx, cy, RED),
           _text('center-label', center.get('label', ''), cx - 90, cy + 16, 180, 24, 16, INK, True, 'center')]
    n = len(branches)
    for i, b in enumerate(branches):
        side = -1 if i % 2 == 0 else 1
        row = i // 2
        bx = cx + side * (W * 0.30)
        by = cy + (row - (n // 4)) * 90
        ops.append(_line(f'spoke-{i}', cx, cy, bx, by, RULE, 2))
        col = DARK if side < 0 else RED
        ops.append(_rect(f'branch-{i}', bx - 80, by - 20, 160, 40, col))
        ops.append(_text(f'branch-label-{i}', b.get('label', ''), bx - 80, by - 9, 160, 18, 13, '#FFFFFF', True, 'center'))
    return ops


def venn(spec, x, y):
    """韦恩图：2–3 个集合的重叠。"""
    d = spec.get('data', {})
    sets = d.get('sets', [])
    if len(sets) < 2 or len(sets) > 3:
        raise ValueError('venn supports two or three sets')
    W, H = spec.get('size', [900, 560])
    cx, cy = x + W / 2, y + H / 2
    r = min(W, H) / 3.4
    ops = []
    cols = [RED, DARK, '#4A7C6F']
    if len(sets) == 2:
        centers = [(cx - r * 0.55, cy), (cx + r * 0.55, cy)]
    else:
        centers = [(cx, cy - r * 0.5), (cx - r * 0.55, cy + r * 0.45), (cx + r * 0.55, cy + r * 0.45)]
    for i, s in enumerate(sets):
        ox, oy = centers[i]
        pts = []
        for k in range(49):
            a = 2 * 3.14159265 * k / 48
            pts.append([ox + r * __import__('math').cos(a), oy + r * __import__('math').sin(a)])
        ops.append({'id': f'set-{i}', 'kind': 'path', 'points': pts, 'color': cols[i], 'width': 2, 'fill': cols[i], 'opacity': 0.22})
        ops.append(_text(f'set-label-{i}', s.get('label', ''), ox - 70, oy - r - 24, 140, 20, 14, cols[i], True, 'center'))
    if d.get('intersection_label'):
        ops.append(_text('intersection', d['intersection_label'], cx - 80, cy - 10, 160, 20, 12, INK, True, 'center'))
    return ops


def pyramid(spec, x, y):
    """金字塔：层级由底到顶。"""
    d = spec.get('data', {})
    layers = d.get('layers', [])
    if len(layers) < 2:
        raise ValueError('pyramid requires at least two layers')
    W, H = spec.get('size', [800, 520])
    cx = x + W / 2
    lh = H / len(layers)
    ops = []
    for i, l in enumerate(layers):
        top_w = W * (i + 1) / len(layers)
        bot_w = W * (i + 2) / len(layers)
        ytop = y + lh * i
        ybot = ytop + lh - 4
        pts = [[cx - top_w / 2, ytop], [cx + top_w / 2, ytop], [cx + bot_w / 2, ybot], [cx - bot_w / 2, ybot], [cx - top_w / 2, ytop]]
        col = RED if i == len(layers) - 1 else DARK
        ops.append({'id': f'layer-{i}', 'kind': 'path', 'points': pts, 'color': col, 'width': 1, 'fill': col})
        ops.append(_text(f'layer-label-{i}', l.get('label', ''), cx - W / 4, ytop + lh / 2 - 12, W / 2, 24, 15, '#FFFFFF', True, 'center'))
    return ops


def timeline(spec, x, y):
    """时间轴：横向，事件点 + 说明。"""
    d = spec.get('data', {})
    events = d.get('events', [])
    if not events:
        raise ValueError('timeline requires events')
    W, H = spec.get('size', [1100, 320])
    axis_y = y + H / 2
    ops = [_line('axis', x + 60, axis_y, x + W - 60, axis_y, RULE, 3)]
    n = len(events)
    for i, e in enumerate(events):
        ex = x + 60 + (W - 120) * i / max(1, n - 1)
        above = i % 2 == 0
        ops.append(_dot(f'pt-{i}', ex, axis_y, RED if e.get('emphasis') else DARK))
        ty = axis_y - 84 if above else axis_y + 22
        ops.append(_text(f'time-{i}', e.get('time', ''), ex - 70, ty, 140, 20, 13, RED if e.get('emphasis') else DARK, True, 'center'))
        ops.append(_text(f'label-{i}', e.get('label', ''), ex - 80, ty + 22, 160, 40, 12, INK, False, 'center'))
        ops.append(_line(f'tick-{i}', ex, axis_y, ex, axis_y - 8 if above else axis_y + 8, RULE, 1))
    return ops


DISPATCH = {
    'flowchart': flowchart, 'swimlane': swimlane, 'tree': tree,
    'mindmap': mindmap, 'venn': venn, 'pyramid': pyramid, 'timeline': timeline,
}


def compile_diagram(spec, at=(0, 0)):
    kind = spec.get('kind')
    if kind not in DISPATCH:
        raise ValueError('unknown diagram kind: ' + str(kind))
    return DISPATCH[kind](spec, at[0], at[1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    ops = compile_diagram(spec, spec.get("at", [0, 0]))
    Path(args.out).write_text(json.dumps(ops, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"status": "pass", "kind": spec.get("kind"), "ops": len(ops)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
