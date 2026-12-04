#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""slide-master 质感路线：页面合成引擎（底图 + 精确文字层）。

把「生图底图」与「精确文字层」合成为 HTML / PPTX，并在合成前做硬校验。
机制来源：SlideMuse overlay_text.py 的三重拦截（MIT，已实读）。

硬校验（宁可失败也不静默缩字）：
  1. 坐标越界：文字块 x/y/w/h 必须落在画布内。
  2. 逐行宽度：按字符宽度估算，每行不得超框宽。
  3. 可见高度：总行高不得超框高。
  4. 重叠：文字块之间不得互相重叠（MORI deck 的实际痛点）。

用法：
  python compose_page.py --spec page_spec.json --format html --out out.html
  python compose_page.py --spec page_spec.json --format pptx --out out.pptx
"""
from __future__ import annotations

import argparse
import base64
import json
import re
import mimetypes
import sys
from pathlib import Path

# 字符宽度估算：CJK 全角按 1.0，ASCII 按 0.55（近似，PowerPoint 字体度量另计）
def _char_w(ch: str) -> float:
    return 1.0 if ord(ch) > 0x2E80 else 0.55


def text_width(text: str, size: float) -> float:
    return sum(_char_w(c) for c in text) * size


def wrap_lines(text: str, size: float, box_w: float) -> list[str]:
    """按框宽紧密折行（不做静默缩字）。"""
    lines, cur, cur_w = [], "", 0.0
    for ch in text:
        if ch == "\n":
            lines.append(cur); cur, cur_w = "", 0.0
            continue
        w = _char_w(ch) * size
        if cur_w + w > box_w and cur:
            lines.append(cur); cur, cur_w = ch, w
        else:
            cur += ch; cur_w += w
    if cur:
        lines.append(cur)
    return lines


def validate(page: dict) -> list[str]:
    """三重拦截 + 重叠检查。返回错误列表（空 = 通过）。"""
    errs = []
    W, H = page["canvas"]["width"], page["canvas"]["height"]
    boxes = []
    for t in page.get("texts", []):
        tid, x, y, w, h = t["id"], t["x"], t["y"], t["w"], t["h"]
        size, line_h = t.get("size", 16), t.get("line_height", 1.35)
        # 1. 坐标越界
        if x < 0 or y < 0 or x + w > W or y + h > H:
            errs.append(f"[{tid}] 越界: box=({x},{y},{w},{h}) canvas=({W},{H})")
        # 2/3. 逐行宽度 + 可见高度
        lines = wrap_lines(t["text"], size, w)
        for ln in lines:
            lw = text_width(ln, size)
            if lw > w + 1:
                errs.append(f"[{tid}] 行超宽: '{ln[:16]}...' {lw:.0f}>{w}")
        total_h = len(lines) * size * line_h
        if total_h > h + 1:
            errs.append(f"[{tid}] 高度溢出: {total_h:.0f}>{h} ({len(lines)} 行)")
        boxes.append((tid, x, y, w, h))
    # 4. 重叠
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i], boxes[j]
            ox = max(0, min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1]))
            oy = max(0, min(a[2] + a[4], b[2] + b[4]) - max(a[2], b[2]))
            if ox > 2 and oy > 2:
                errs.append(f"[{a[0]}×{b[0]}] 重叠: {ox}×{oy}px")
    return errs


def render_html(page: dict, bg_b64: str, out: Path):
    W, H = page["canvas"]["width"], page["canvas"]["height"]
    mime = mimetypes.guess_type(page.get('background',''))[0] or 'image/png'
    parts = []
    for t in page.get("texts", []):
        ls = t.get("line_height", 1.35)
        align = t.get("align", "left")
        weight = "700" if t.get("bold") else "400"
        fam = t.get("font", "Microsoft YaHei, sans-serif")
        parts.append(
            f'<div style="position:absolute;left:{t["x"]}px;top:{t["y"]}px;width:{t["w"]}px;'
            f'height:{t["h"]}px;font-size:{t["size"]}px;line-height:{ls};color:{t["color"]};'
            f'font-weight:{weight};text-align:{align};font-family:{fam};white-space:pre-wrap">{t["text"]}</div>')
    for b in page.get("bars", []):
        parts.append(
            f'<div style="position:absolute;left:{b["x"]}px;top:{b["y"]}px;width:{b["w"]}px;'
            f'height:{b["h"]}px;background:{b.get("track","rgba(255,255,255,.14)")}">'
            f'<div style="width:{b["pct"]}%;height:100%;background:{b.get("color","#C9A961")}"></div></div>')
    html = (
        f'<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8">'
        f'<style>*{{margin:0;padding:0;box-sizing:border-box}}'
        f'body{{background:#ccc;display:flex;justify-content:center;align-items:center;min-height:100vh;padding:16px}}'
        f'.slide{{width:{W}px;height:{H}px;position:relative;overflow:hidden;'
        f'background-image:url(data:{mime};base64,{bg_b64});background-size:cover;background-position:center}}'
        f'</style></head><body><div class="slide">{"".join(parts)}</div></body></html>')
    out.write_text(html, encoding="utf-8")


def render_pptx(page: dict, bg_path: Path, out: Path):
    from pptx import Presentation
    from pptx.util import Emu, Pt
    from pptx.dml.color import RGBColor
    from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
    from pptx.oxml.xmlchemy import OxmlElement
    from PIL import Image
    EMU = 9525
    W, H = page["canvas"]["width"], page["canvas"]["height"]

    def C(h):
        h = h.lstrip("#")
        return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))

    def fill_css(shape, value):
        # Supported contract: #RGB/#RRGGBB and numeric rgb()/rgba().
        value = value.strip()
        alpha = 1.0
        if value.startswith("#"):
            h = value[1:]
            if len(h) == 3: h = "".join(c * 2 for c in h)
            if not re.fullmatch(r"[0-9a-fA-F]{6}", h): raise ValueError("Invalid hex color")
        else:
            m = re.fullmatch(r"rgba?\(([^)]+)\)", value)
            if not m: raise ValueError("Unsupported track color: " + value)
            parts = [float(x.strip()) for x in m.group(1).split(",")]
            if len(parts) not in (3, 4) or any(x < 0 or x > 255 for x in parts[:3]):
                raise ValueError("Invalid RGB color")
            if len(parts) == 4: alpha = parts[3]
            if not 0 <= alpha <= 1: raise ValueError("Invalid alpha")
            h = "".join(f"{round(x):02X}" for x in parts[:3])
        shape.fill.solid(); shape.fill.fore_color.rgb = C(h)
        color = shape.fill._xPr.solidFill.srgbClr
        a = OxmlElement("a:alpha"); a.set("val", str(round(alpha * 100000))); color.append(a)

    prs = Presentation()
    prs.slide_width, prs.slide_height = Emu(W * EMU), Emu(H * EMU)
    s = prs.slides.add_slide(prs.slide_layouts[6])
    picture = s.shapes.add_picture(str(bg_path), 0, 0, Emu(W * EMU), Emu(H * EMU))
    with Image.open(bg_path) as im: iw, ih = im.size
    if iw / ih > W / H:
        crop = (1 - (W / H) / (iw / ih)) / 2
        picture.crop_left = picture.crop_right = crop
    else:
        crop = (1 - (iw / ih) / (W / H)) / 2
        picture.crop_top = picture.crop_bottom = crop
    for t in page.get("texts", []):
        tb = s.shapes.add_textbox(Emu(t["x"] * EMU), Emu(t["y"] * EMU), Emu(t["w"] * EMU), Emu(t["h"] * EMU))
        tf = tb.text_frame; tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.TOP
        for i, ln in enumerate(t["text"].split("\n")):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text = ln
            p.alignment = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}[t.get("align", "left")]
            p.line_spacing = Pt(t["size"] * t.get("line_height", 1.35) * 72 / 96)
            p.space_before = p.space_after = Pt(0)
            for r in p.runs:
                r.font.name = t.get("font", "Microsoft YaHei").split(",")[0].strip().strip("'\"")
                ea = OxmlElement("a:ea"); ea.set("typeface", r.font.name); r._r.get_or_add_rPr().append(ea)
                r.font.size = Pt(t["size"] * 72 / 96); r.font.bold = bool(t.get("bold"))
                r.font.color.rgb = C(t["color"])
    for b in page.get("bars", []):
        tr = s.shapes.add_shape(1, Emu(b["x"] * EMU), Emu(b["y"] * EMU), Emu(b["w"] * EMU), Emu(b["h"] * EMU))
        fill_css(tr, b.get("track", "rgba(255,255,255,.14)")); tr.line.fill.background(); tr._element.spPr.append(OxmlElement("a:effectLst"))
        fl = s.shapes.add_shape(1, Emu(b["x"] * EMU), Emu(b["y"] * EMU), Emu(round(b["w"] * b["pct"] / 100 * EMU)), Emu(b["h"] * EMU))
        fl.fill.solid(); fl.fill.fore_color.rgb = C(b.get("color", "#C9A961")); fl.line.fill.background(); fl._element.spPr.append(OxmlElement("a:effectLst"))
    prs.save(str(out))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--format", choices=["html", "pptx"], default="html")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    page = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    errs = validate(page)
    if errs:
        print(json.dumps({"status": "fail", "errors": errs}, ensure_ascii=False, indent=2))
        sys.exit(1)

    out = Path(args.out)
    bg = Path(page["background"])
    if args.format == "html":
        render_html(page, base64.b64encode(bg.read_bytes()).decode(), out)
    else:
        render_pptx(page, bg, out)
    print(json.dumps({"status": "pass", "format": args.format, "out": str(out)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
