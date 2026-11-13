#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""viz_lint —— SVG 静态启发式检查（兼容 100 分字段）。

默认 chart scope 要求非背景图元；slide scope 允许纯文字页面。
两种 scope 都不代表实际渲染、数据语义或审美验收。

只检查**可自动判定**的项；主观项（结论标题是否到位）留给人工。
来源：部分启发来自第三方 MIT 项目 vizwright 的 VOTD-derived design-standards；非 Tableau 官方规范。此脚本只提供静态启发式，不代表审美或阅读验收。

检查项：
  视觉层级 20 / 颜色纪律 20 / 布局间距 20 / 图表卫生 20 / 洞察传达 20
用法：
  python viz_lint.py --svg chart.svg
  python viz_lint.py --svg chart.svg --json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

SVG_NS = 'http://www.w3.org/2000/svg'


def structural_checks(root, canvas):
    """Catch provable empty/off-canvas cases; this is not a rendering engine.

    Paths, transforms and external CSS need a rendered review. A primitive's
    presence never proves that it encodes valid data or communicates insight.
    """
    x0, y0, cw, ch = canvas
    right, bottom = x0 + cw, y0 + ch
    marks, outside = 0, 0
    unsupported = set()

    def walk(el, inherited=None, transformed=False):
        nonlocal marks, outside
        tag = _tag(el)
        if tag in ('defs', 'clipPath', 'mask', 'symbol', 'metadata', 'title', 'desc'):
            return
        style = dict(inherited or {})
        for key in ('display', 'visibility', 'fill', 'stroke', 'fill-opacity', 'stroke-opacity', 'text-anchor'):
            if el.get(key) is not None:
                style[key] = el.get(key)
        inline = dict(re.findall(r'([\w-]+)\s*:\s*([^;]+)', el.get('style', '')))
        style.update({k: v.strip() for k, v in inline.items()})
        if style.get('display') == 'none' or _f(inline.get('opacity', el.get('opacity')), 1) <= 0:
            return
        if tag == 'style':
            unsupported.add('stylesheet_requires_render')
        transformed = transformed or bool(el.get('transform'))
        if transformed:
            unsupported.add('transformed_bounds_require_render')
        hidden = style.get('visibility') in ('hidden', 'collapse')
        fill = style.get('fill', 'black') not in ('none', 'transparent') and _f(style.get('fill-opacity'), 1) > 0
        stroke = style.get('stroke', 'none') not in ('none', 'transparent') and _f(style.get('stroke-opacity'), 1) > 0
        box = None
        if not hidden and (fill or stroke):
            if tag == 'rect':
                box = (_f(el.get('x')), _f(el.get('y')), _f(el.get('width')), _f(el.get('height')))
            elif tag in ('circle', 'ellipse'):
                rx = _f(el.get('r') if tag == 'circle' else el.get('rx'))
                ry = _f(el.get('r') if tag == 'circle' else el.get('ry'))
                box = (_f(el.get('cx'))-rx, _f(el.get('cy'))-ry, 2*rx, 2*ry)
            elif tag == 'text' and not transformed and ''.join(el.itertext()).strip():
                x, y = _f(el.get('x')), _f(el.get('y'))
                # Only certain cases: do not guess text widths or font metrics.
                if (x > right and style.get('text-anchor', 'start') == 'start') or y < y0:
                    outside += 1
            elif tag in ('path', 'polygon', 'polyline', 'line', 'image', 'use'):
                content = el.get('d') or el.get('points') or el.get('href') or el.get('{http://www.w3.org/1999/xlink}href')
                if content or (tag == 'line' and stroke and (el.get('x1'), el.get('y1')) != (el.get('x2'), el.get('y2'))):
                    marks += 1
                    unsupported.add('complex_geometry_requires_render')
        if box and box[2] > 0 and box[3] > 0:
            x, y, w, h = box
            off = not transformed and (x >= right or y >= bottom or x+w <= x0 or y+h <= y0)
            background = not transformed and x <= x0 and y <= y0 and x+w >= right and y+h >= bottom
            if off:
                outside += 1
            elif not background:
                marks += 1
        for child in el:
            walk(child, style, transformed)

    walk(root)
    blockers = []
    if marks == 0:
        blockers.append('no_nonbackground_graphics')
    if outside:
        blockers.append('wholly_off_canvas_content')
    return {'graphic_candidates': marks, 'off_canvas_count': outside,
            'blockers': blockers, 'limitations': sorted(unsupported)}


def _tag(el):
    return el.tag.split('}')[-1]


def _f(v, default=0.0):
    """安全转 float：'100%' / None / '' 都回落到 default。"""
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


def parse_svg(path):
    txt = Path(path).read_text(encoding='utf-8')
    root = ET.fromstring(txt)
    return txt, root


def collect(root):
    """收集图元。"""
    texts, rects, ellipses, lines, polys = [], [], [], [], []
    for el in root.iter():
        t = _tag(el)
        if t == 'text':
            texts.append({
                'x': _f(el.get('x')), 'y': _f(el.get('y')),
                'size': _f(el.get('font-size'), 12),
                'fill': (el.get('fill') or '').lower(),
                'weight': el.get('font-weight', '400'),
                'text': (el.text or ''),
            })
        elif t == 'rect':
            rects.append({'x': _f(el.get('x')), 'y': _f(el.get('y')),
                          'w': _f(el.get('width')), 'h': _f(el.get('height')),
                          'fill': (el.get('fill') or '').lower()})
        elif t == 'ellipse':
            ellipses.append({'cx': _f(el.get('cx')), 'cy': _f(el.get('cy')),
                             'rx': _f(el.get('rx')), 'ry': _f(el.get('ry')),
                             'fill': (el.get('fill') or '').lower()})
        elif t == 'line':
            lines.append({'stroke': (el.get('stroke') or '').lower(),
                          'w': _f(el.get('stroke-width'), 1)})
        elif t in ('polyline', 'polygon'):
            polys.append({'fill': (el.get('fill') or 'none').lower(),
                          'stroke': (el.get('stroke') or '').lower()})
    return texts, rects, ellipses, lines, polys


def hexof(c):
    """提取 #rrggbb。"""
    m = re.match(r'#([0-9a-f]{6})', c or '')
    return m.group(1) if m else None


def hue_family(hexv):
    """把颜色归到一个粗略色相家族。"""
    if not hexv:
        return None
    r, g, b = int(hexv[0:2], 16), int(hexv[2:4], 16), int(hexv[4:6], 16)
    mx, mn = max(r, g, b), min(r, g, b)
    if mx - mn < 26:  # 近灰
        return 'grey'
    if r >= g and r >= b:
        return 'red' if g > b else 'orange'
    if g >= r and g >= b:
        return 'green'
    return 'blue'


def lint(svg_path, scope='chart'):
    if scope not in ('chart', 'slide'):
        raise ValueError("scope must be 'chart' or 'slide'")
    raw = Path(svg_path).read_text(encoding='utf-8')
    # 若传入 HTML，先抽出其中的 SVG 再解析；同时收集 HTML 层标题文字（kicker/h1/h2）
    html_titles = []
    if '<svg' in raw and not raw.lstrip().startswith('<svg'):
        import re as _re
        for m in _re.finditer(r'<(h1|h2)[^>]*>(.*?)</\1>', raw, _re.S | _re.I):
            t = _re.sub(r'<[^>]+>', '', m.group(2)).strip()
            if t:
                html_titles.append(t)
        m = _re.search(r'(<svg[\s\S]*?</svg>)', raw)
        if m:
            txt = m.group(1)
            root = ET.fromstring(txt)
        else:
            txt, root = parse_svg(svg_path)
    else:
        txt, root = parse_svg(svg_path)
    texts, rects, ellipses, lines, polys = collect(root)
    # HTML 层标题注入为"大字号文本"，让结论标题检测生效
    for ht in html_titles:
        texts.append({'x': 0, 'y': 0, 'size': 26, 'fill': '#1f2d38', 'weight': '800', 'text': ht})
    canvas = root.get('viewBox', '').split()
    cw = float(canvas[2]) if len(canvas) == 4 else _f(root.get('width'), 1200.0)
    ch = float(canvas[3]) if len(canvas) == 4 else _f(root.get('height'), 800.0)
    geometry = structural_checks(root, (float(canvas[0]), float(canvas[1]), cw, ch) if len(canvas) == 4 else (0, 0, cw, ch))
    if scope == 'slide':
        geometry['blockers'] = [b for b in geometry['blockers'] if b != 'no_nonbackground_graphics']

    issues = []
    cat = {'hierarchy': 20, 'color': 20, 'layout': 20, 'hygiene': 20, 'insight': 20}

    # ── 视觉层级 ──
    sizes = sorted({t['size'] for t in texts}, reverse=True)
    if not texts:
        cat['hierarchy'] -= 8
        issues.append(['hierarchy', -8, '无文本', '至少要有标题与标签'])
    else:
        biggest = max(t['size'] for t in texts)
        # 主标题应显著大于正文（≥18px 且比次大高 ≥4px）
        if biggest < 18:
            cat['hierarchy'] -= 8
            issues.append(['hierarchy', -8, f'最大字仅 {biggest}px', '按画布比例、阅读距离和实际输出尺寸核验，不设统一字号阈值'])
        elif len(sizes) > 1 and biggest - sizes[1] < 4:
            cat['hierarchy'] -= 4
            issues.append(['hierarchy', -4, f'最大 {biggest} 与次大 {sizes[1]} 差距过小', '主标题要明显更大'])
        # 层级跳跃：正文比章节标题大
        body = [t['size'] for t in texts if len(t['text']) > 24]
        if body and sizes and max(body) > sizes[0] * 0.95:
            cat['hierarchy'] -= 4
            issues.append(['hierarchy', -4, '正文与标题同大', '按实际展示尺寸建立文字层级，先保证正文可读，不机械缩小字号'])

    # ── 颜色纪律 ──
    fills = [hexof(r['fill']) for r in rects if hexof(r['fill'])]
    fills += [hexof(e['fill']) for e in ellipses if hexof(e['fill'])]
    # 统计饱和色（非灰）的色相家族
    fams = {}
    for f in fills:
        hf = hue_family(f)
        if hf and hf != 'grey':
            fams[hf] = fams.get(hf, 0) + 1
    # 彩虹条检测：同一图形类别里出现 ≥5 种不同饱和色
    distinct_sat = {f for f in fills if hue_family(f) not in (None, 'grey')}
    if len(distinct_sat) >= 5 and len(fams) >= 3:
        cat['color'] -= 10
        issues.append(['color', -10, f'疑似彩虹条（{len(distinct_sat)} 种饱和色 / {len(fams)} 色相）', '灰阶为主 + 一个强调色'])
    if len(fams) > 2:
        cat['color'] -= 5
        issues.append(['color', -5, f'色相家族 {len(fams)} 个（{list(fams)}）', '至多一个色相家族 + 一个强调'])
    # 孤儿色：某饱和色只出现一次
    from collections import Counter
    satc = Counter(f for f in fills if hue_family(f) not in (None, 'grey'))
    orphans = [c for c, n in satc.items() if n == 1]
    if orphans and len(satc) > 2:
        cat['color'] -= 3
        issues.append(['color', -3, f'孤儿色 {len(orphans)} 个', '删掉或让它编码真实维度'])

    # ── 布局间距 ──
    # 元素贴边检测
    touching = 0
    for r in rects:
        if r['w'] > 5 and r['h'] > 5 and r['x'] <= 1 and r['y'] <= 1 and r['w'] >= cw * 0.98:
            continue  # 背景
        if r['x'] <= 1 or r['y'] <= 1 or r['x'] + r['w'] >= cw - 1 or r['y'] + r['h'] >= ch - 1:
            touching += 1
    if touching >= 3:
        cat['layout'] -= 6
        issues.append(['layout', -6, f'{touching} 个元素贴画布边', '四周留 ≥8px，不贴边'])
    # 死白洞：数据图元占比过低
    data_rects = [r for r in rects if 3 < r['w'] < cw * 0.9 and 3 < r['h'] < ch * 0.9]
    if len(rects) > 4 and len(data_rects) / max(1, len(rects)) < 0.3:
        cat['layout'] -= 4
        issues.append(['layout', -4, '数据图元占比低', '可能有死白洞或装饰过多'])

    # ── 图表卫生 ──
    # 网格线噪音：大量 1px 灰线
    grey_lines = [l for l in lines if hue_family(hexof(l['stroke'])) == 'grey' and l['w'] <= 1.2]
    if len(grey_lines) > 12:
        cat['hygiene'] -= 4
        issues.append(['hygiene', -4, f'{len(grey_lines)} 条细灰线', '网格线淡到几乎看不见，或删掉'])
    # 数字未缩写：出现 6 位以上整数
    big_nums = [t['text'] for t in texts if re.search(r'\d{6,}', t['text'])]
    if big_nums:
        cat['hygiene'] -= 3
        issues.append(['hygiene', -3, f'{len(big_nums)} 处未缩写数字', '用 $470.5K / 2.1M'])
    # 只能提醒人工核对，轴标签可能承载不可删除的单位和口径。
    ax_titles = [t['text'] for t in texts if re.search(r'(轴|axis)', t['text'], re.I)]
    if ax_titles:
        issues.append(['hygiene', 0, '轴说明需人工核对', '保留必要单位和口径；仅在与其他标注重复时考虑精简'])

    # ── 洞察传达 ──
    # 数字和涨跌词不能证明结论成立；不以关键词判语义或扣分。
    title_texts = [t for t in texts if t['size'] >= 18]
    if title_texts:
        issues.append(['insight', 0, '标题语义需人工核对', '确认标题表达本页任务且有证据支持；含数字或涨跌词不等于有洞察'])
    if not title_texts:
        cat['insight'] -= 8
        issues.append(['insight', -8, '无标题', '必须有结论标题'])

    total = sum(cat.values())
    verdict = 'PASS' if total >= 85 and all(v > 0 for v in cat.values()) and not geometry['blockers'] else 'ITERATE'
    return {'score': total, 'categories': cat, 'verdict': verdict,
            'score_kind': 'static_heuristic_not_visual_quality',
            'verdict_scope': scope + '_static_checks_only',
            'human_review': {'insight': 'not_run', 'aesthetics': 'not_run', 'data_semantics': 'not_run'},
            'structure': geometry,
            'issues': [{'category': c, 'delta': d, 'what': w, 'fix': f} for c, d, w, f in issues]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--svg', required=True)
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--scope', choices=('chart', 'slide'), default='chart')
    args = ap.parse_args()
    r = lint(args.svg, scope=args.scope)
    if args.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        print('静态启发式 %d/100 · %s（非审美/洞察验收）' % (r['score'], r['verdict']))
        for blocker in r['structure']['blockers']:
            print('  BLOCK: ' + blocker)
        print('  人工洞察/审美/数据语义评审: not_run')
        for k, v in r['categories'].items():
            print('  %s: %d/20' % (k, v))
        for it in r['issues']:
            print('  [%s] %d分: %s -> %s' % (it['category'], it['delta'], it['what'], it['fix']))
    sys.exit(0 if r['verdict'] == 'PASS' else 1)


if __name__ == '__main__':
    main()
