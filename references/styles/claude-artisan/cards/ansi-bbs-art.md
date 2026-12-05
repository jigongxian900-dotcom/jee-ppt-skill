# ANSI / BBS Art

Slug：`ansi-bbs-art`｜分类：亚文化与情绪｜上游年代：1980s–90s

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/ansi-bbs-art.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- 16-color ANSI/CP437 block-character art (half-blocks, shading glyphs)
- Saturated primary/neon palette on black, no gradients
- Blocky extended-ASCII border and shading characters (double-line boxes)
- Monospaced type only, never anti-aliased

- 英文别名：ANSI art, BBS splash art, TheDraw art, CP437 mosaic
- 上游所列来源：Dial-up bulletin board systems used ANSI escape codes and CP437 extended-ASCII to render splash screens and menus, drawn in TheDraw and traded by groups like ACiD and iCE through the 1980s-90s.
- 上游参考例：Classic BBS login/menu splash screens; ACiD/iCE Productions ANSI art packs; TheDraw-authored door-game menus.（识别线索，不表示已实看或获资产授权）
- 易混风格：[ascii-terminal](ascii-terminal.md)、[teletext](teletext.md)、[amiga-workbench](amiga-workbench.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#000000",
    "surface": "#0a0a0a",
    "surface-2": "#1c1c1c",
    "text": "#c0c0c0",
    "text-muted": "#808080",
    "primary": "#ff5555",
    "accent": "#55ffff",
    "yellow": "#ffff55",
    "green": "#55ff55",
    "magenta": "#ff55ff",
    "blue": "#5555ff",
    "white": "#ffffff",
    "red-dark": "#aa0000"
  },
  "radius": {
    "sm": "0px",
    "md": "0px",
    "lg": "0px",
    "pill": "0px"
  },
  "shadow": {
    "none": "none"
  },
  "blur": {},
  "font": {
    "sans": "'Perfect DOS VGA 437', 'Courier New', monospace",
    "display": "'Perfect DOS VGA 437', 'Courier New', monospace",
    "mono": "'Perfect DOS VGA 437', 'Courier New', monospace"
  },
  "text": {
    "xs": "0.75rem",
    "sm": "0.875rem",
    "base": "1rem",
    "lg": "1.125rem",
    "xl": "1.375rem",
    "2xl": "1.75rem",
    "3xl": "2.25rem",
    "4xl": "3rem",
    "5xl": "3.75rem"
  },
  "space": {
    "1": "1ch",
    "2": "2ch",
    "3": "3ch",
    "4": "4ch",
    "6": "6ch",
    "8": "8ch",
    "12": "12ch",
    "16": "16ch",
    "24": "24ch"
  },
  "ease": {
    "standard": "steps(1, end)"
  },
  "extra": {
    "box-double": "3px double #55ffff",
    "shade-block": "repeating-linear-gradient(45deg, currentColor 0 1px, transparent 1px 3px)",
    "bg-image": "none"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Every surface is built from the 16-color ANSI palette (8 base + 8 "bright" variants) rendered through CP437 block and line-drawing glyphs — half-blocks (░▒▓), double-line box borders (═║╔╗╚╝), and shading characters — all on a black ground, all monospaced, never anti-aliased. Compositions favor saturated primary/neon combinations (red, cyan, yellow, magenta, green, blue, white) packed densely into a fixed character grid, with a strong sense of "hand-drawn in a text editor."



### Defining traits

- 16-color ANSI/CP437 block-character art (half-blocks, shading glyphs)
- Saturated primary/neon palette on pure black, no gradients
- Blocky extended-ASCII border and shading characters (double-line boxes, ░▒▓)
- Monospaced type only, everywhere — no proportional fonts

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Body text `#c0c0c0` (ANSI "light grey") on black `#000000` measures 11.54:1, and the yellow accent `#ffff55` on black measures 19.69:1 — both verified AA/AAA with 当前工程的对应校验. Avoid the historically-common dark-blue-on-black combination (`#5555ff` on `#000000` is only ~3.1:1) for body text; reserve it for large banner fills only.
- With 16 saturated hues in play, never encode meaning by color alone (e.g., "red = locked door, green = open door") — pair every color-coded state with a bracketed text label or icon glyph, matching the style's own convention of labeling hotkeys in brackets.
- CP437 block/shading glyphs used as decorative texture (░▒▓) must never sit directly behind body text at full opacity — keep dense shading patterns to borders/backgrounds away from the reading column, or contrast drops unpredictably per-glyph.
- Because everything is monospaced, don't shrink text below `--text-sm` to fit more into the character grid — legibility, not density, should win when the two conflict.



### Do

- ✅ Use only the 16-color ANSI palette (8 standard + 8 bright) — no colors outside that set.
- ✅ Build borders and dividers from box-drawing/double-line characters, not CSS radius or shadow.
- ✅ Keep every hotkey/action labeled with a bracketed letter, matching authentic BBS menu conventions.

### Don't

- ❌ Anti-alias or blur any edge — CP437 glyphs are hard-pixel by definition.
- ❌ Use it as a synonym for monochrome green terminal text — that register belongs to ascii-terminal; this style is full 16-color mosaic art.
- ❌ Add rounded corners or soft shadows anywhere — box-drawing characters are the only "border" vocabulary this style has.

### Don't confuse this with…

*Commonly confused neighbors:* ascii-terminal, teletext, amiga-workbench.
