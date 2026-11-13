#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""slide-master 可复现的色彩示例与历史快速起点；不限制自定义设计。

借鉴 lieflat-charts 的「Mono 保底 + 预设按数据形状自动选 + 单一色系锁定」机制。
每套预设提供完整语义角色，图表代码从角色取色，不散落 hex。

用法：
  python palette.py --shape ordinal        # 有序/单序列
  python palette.py --shape categorical:3  # 无序类目 3 个
  python palette.py --auto --categories 8  # 自动判断（>6 退回 Mono）
"""
from __future__ import annotations

import argparse
import json
import copy
import colorsys

# ── 语义角色：BG 背景 / TXT 主文字 / MUT 次要文字 / GRID 网格 / DATA 数据主色 / HERO 强调 / RAMP 明度梯 / CAT 分类色
PRESETS = {
    'porcelain': {
        'name': 'porcelain', 'cn': '青瓷蓝', 'logic': 'ordinal',
        'BG': '#F7F2EB', 'TXT': '#081F5C', 'MUT': 'rgba(8,31,92,.60)', 'GRID': 'rgba(8,31,92,.12)',
        'DATA': '#1E4C9A', 'HERO': '#0A2C6E',
        'RAMP': ['#DCE6F7', '#B3C9EC', '#7FA3DC', '#4A7AC4', '#1E4C9A'],
        'CAT': ['#1E4C9A', '#4A7AC4', '#7FA3DC', '#B3C9EC', '#DCE6F7', '#0A2C6E'],
    },
    'palm': {
        'name': 'palm', 'cn': '棕榈绿', 'logic': 'categorical',
        'BG': '#F6F4EC', 'TXT': '#2A3320', 'MUT': 'rgba(42,51,32,.62)', 'GRID': 'rgba(42,51,32,.12)',
        'DATA': '#5C6B3F', 'HERO': '#C08A2E',
        'RAMP': ['#E4E7D6', '#C7CFAE', '#A3B07C', '#7E8E57', '#5C6B3F'],
        'CAT': ['#5C6B3F', '#8B9A5B', '#C08A2E', '#A3B07C', '#7E8E57', '#6B5A3C'],
    },
    'wire': {
        'name': 'wire', 'cn': '线框灰', 'logic': 'neutral+accent',
        'BG': '#F5F5F3', 'TXT': '#1A1A1A', 'MUT': 'rgba(26,26,26,.58)', 'GRID': 'rgba(26,26,26,.10)',
        'DATA': '#4A4A4A', 'HERO': '#FF5A1F',
        'RAMP': ['#E0E0DE', '#C0C0BD', '#9A9A97', '#6E6E6B', '#4A4A4A'],
        'CAT': ['#4A4A4A', '#6E6E6B', '#9A9A97', '#C0C0BD', '#FF5A1F', '#2A2A2A'],
    },
    'mono': {
        'name': 'mono', 'cn': '灰阶', 'logic': 'ordinal-neutral',
        'BG': '#FFFFFF', 'TXT': '#1F2D38', 'MUT': '#6E6A64', 'GRID': '#E2E6EB',
        'DATA': '#3A3A3A', 'HERO': '#1F2D38',
        'RAMP': ['#E8E8E8', '#C6C6C6', '#9C9C9C', '#6E6E6E', '#3A3A3A'],
        'CAT': ['#3A3A3A', '#6E6E6E', '#9C9C9C', '#C6C6C6', '#8A8A8A', '#1F2D38'],
    },
}

SHAPE_TO_PRESET = {
    'ordinal': 'porcelain',        # 有序/单序列
    'categorical': 'palm',          # 无序类目
    'neutral': 'wire',              # 需克制+一个落点
    'default': 'mono',              # 保底
}


def _tone(hex_color, lightness):
    """Keep hue/saturation in HSL, change lightness; not a perceptual-uniform ramp."""
    rgb=tuple(int(hex_color.lstrip('#')[i:i+2],16)/255 for i in (0,2,4))
    h,_,s=colorsys.rgb_to_hls(*rgb)
    return '#'+''.join(f'{round(v*255):02X}' for v in colorsys.hls_to_rgb(h,lightness,s))


def _red_profile(name, cn, primary, bg, contexts):
    tones=[_tone(primary,l) for l in (.18,.30,.43,.69)]
    return {'name':name,'cn':cn,'kind':'red_gold','BG':bg,'TXT':'#1A1A1A',
            'MUT':'#595959','TITLE':tones[0],'DATA':primary,'HERO':primary,
            'ACCENT':'#A58755','RAMP':tones,'DARK_BG':tones[0],
            'ON_DARK':'#FFF8F4','contexts':contexts,
            'guidance':{'background_hsv_s_max':.15,'background_hsv_v_min':.92,
              'background_area':[.60,.70],'theme_area':[.20,.30],
              'accent_area':[0,.10],'accent_max_regions':3,
              'dark_page_fraction_max':1/3,
              'dark_page_roles':['cover','section','conclusion'],
              'body_contrast_min':4.5,'high_saturation_families_max':1,
              'area_policy':'scoped design guidance; rendered estimate and human review',
              'accent_optional':True}}


COLOR_PROFILES={
 'crimson':_red_profile('crimson','正红浅粉','#C1122F','#FDF2F4',['formal_report','product_launch']),
 'wine':_red_profile('wine','酒红粉白','#6E1C2E','#F5EDEF',['formal_business','editorial_report']),
 'brick':_red_profile('brick','砖红米粉','#A63A2E','#FCF2ED',['culture','lifestyle','editorial_report']),
 'red_blue_editorial':{
    'name':'red_blue_editorial','cn':'红蓝编辑对比','kind':'dual_hue_editorial',
    'BG':'#F5F0E8','TXT':'#1A1A1A','MUT':'#595959','TITLE':'#202020',
    'DATA':'#C9141E','HERO':'#C9141E','SECONDARY':'#0D47A1',
    'ACCENT':'#B89E68','RAMP':['#6D1017','#A51620','#C9141E','#E3AEB2'],
    'DARK_BG':'#10223E','ON_DARK':'#FFF9EF',
    'contexts':['art','editorial_contrast','two_category_comparison'],
    'guidance':{'body_contrast_min':4.5,'high_saturation_families_max':2,
      'accent_optional':True,'area_policy':'choose one dominant hue for the actual composition',
      'exception':'Red/blue is allowed when it communicates contrast or artistic intent; not a universal business default'}},
}


def color_profile(name: str) -> dict:
    """Return a scoped, independent palette. It never recolors a deck."""
    if name not in COLOR_PROFILES:
        raise ValueError('Unknown color profile: '+str(name))
    return copy.deepcopy(COLOR_PROFILES[name])


def choose(shape: str = None, categories: int = None) -> dict:
    """按数据形状选预设。类目 >6 退回 Mono。"""
    if categories is not None and categories > 6:
        return PRESETS['mono']
    if shape == 'categorical' and categories is not None and categories > 6:
        return PRESETS['mono']
    key = SHAPE_TO_PRESET.get(shape, 'mono')
    return PRESETS[key]


def ramp(preset: dict, n: int) -> list:
    """从明度梯取 n 档（用于有序数据）。"""
    r = preset['RAMP']
    if n <= len(r):
        return r[:n] if n <= len(r) else r
    # 需要更多档时循环扩展（避免，提示退回 mono）
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shape", help="ordinal|categorical|neutral")
    ap.add_argument("--categories", type=int)
    ap.add_argument("--auto", action="store_true")
    ap.add_argument("--profile",choices=sorted(COLOR_PROFILES),help="Optional context-specific presentation palette")
    args = ap.parse_args()
    p = color_profile(args.profile) if args.profile else choose(args.shape, args.categories)
    print(json.dumps(p, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
