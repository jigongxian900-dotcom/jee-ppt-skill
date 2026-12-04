# Teletext

Slug：`teletext`｜分类：亚文化与情绪｜上游年代：1970s–90s

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/teletext.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Extremely low-res blocky mosaic character graphics
- Strict 7-color palette (black + red/green/yellow/blue/magenta/cyan/white), no gradients
- Monospaced blocky type only, no anti-aliasing
- Page-number navigation motif

- 英文别名：Ceefax UI, videotex, viewdata graphics
- 上游所列来源：Broadcast teletext services - BBC Ceefax and ITV Oracle in the UK (1974 onward), French videotex - decoded by dedicated receiver chips through the 1990s.
- 上游参考例：BBC Ceefax; ITV Oracle; French Minitel terminal screens; teletext subtitle overlays.（识别线索，不表示已实看或获资产授权）
- 易混风格：[ascii-terminal](ascii-terminal.md)、[ansi-bbs-art](ansi-bbs-art.md)、[amiga-workbench](amiga-workbench.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#000000",
    "surface": "#000000",
    "surface-2": "#1a1a1a",
    "text": "#ffffff",
    "text-muted": "#00ff00",
    "primary": "#00ff00",
    "red": "#ff0000",
    "yellow": "#ffff00",
    "blue": "#0000ff",
    "magenta": "#ff00ff",
    "cyan": "#00ffff",
    "white": "#ffffff"
  },
  "radius": {
    "sm": "0px",
    "md": "0px",
    "lg": "0px",
    "pill": "0px"
  },
  "shadow": {
    "block": "none"
  },
  "blur": {},
  "font": {
    "sans": "'Bedstead', 'Courier New', monospace",
    "display": "'Bedstead', 'Courier New', monospace",
    "mono": "'Bedstead', 'Courier New', monospace"
  },
  "text": {
    "xs": "0.875rem",
    "sm": "1rem",
    "base": "1.125rem",
    "lg": "1.25rem",
    "xl": "1.5rem",
    "2xl": "1.875rem",
    "3xl": "2.25rem",
    "4xl": "3rem",
    "5xl": "3.75rem"
  },
  "space": {
    "1": "8px",
    "2": "16px",
    "3": "20px",
    "4": "24px",
    "6": "32px",
    "8": "40px",
    "12": "56px",
    "16": "72px",
    "24": "96px"
  },
  "ease": {
    "standard": "steps(1, end)"
  },
  "extra": {
    "mosaic-block": "repeating-linear-gradient(0deg, currentColor 0 2px, transparent 2px 4px)",
    "bg-image": "none"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

The screen is a fixed 40×24 grid of character cells; every "graphic" is built from a strict set of mosaic block characters filling those cells, rendered in one of exactly seven saturated colors (red, green, yellow, blue, magenta, cyan, white) on a pure black ground — no gradients, no anti-aliasing, no intermediate shades. Navigation happens by typing a three-digit page number, and that page-number motif (a red or yellow numeral badge) should appear anywhere the UI implies "go to a specific screen."



### Defining traits

- Extremely low-res blocky mosaic character graphics (fixed grid cells)
- Strict 7-color palette (black bg + red/green/yellow/blue/magenta/cyan/white), zero gradients
- Monospaced blocky type only, no anti-aliasing
- Page-number navigation motif (P.1xx style badges/labels)

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- White text `#ffffff` on black `#000000` measures 21:1; yellow `#ffff00` on black measures 19.56:1; green `#00ff00` on black measures 15.3:1 — all verified AAA with 当前工程的对应校验. Avoid the historically-accurate-but-risky combination of cyan-on-white or blue-on-black for body copy without rechecking (blue `#0000ff` on black is only ~2.4:1 and fails AA — reserve pure blue for large headers/bars, never body text).
- Because the palette is fixed to seven saturated hues, never rely on hue alone to distinguish state (e.g., "red = error, green = success") without also changing the label text — colorblind users may not distinguish red/green/magenta reliably at this saturation.
- Blocky mosaic graphics can visually vibrate at small sizes; keep block-pattern decoration large and low-frequency, and never place body text directly over an active mosaic pattern.
- Bold/uppercase monospace at teletext's native low resolution is legible; when adapting to real screens, don't shrink below the `--text-sm` token or the "chunky" character shapes stop reading as intentional and just look broken.



### Do

- ✅ Keep every fill a flat, saturated block from the seven-color set — no tints, no gradients.
- ✅ Use the page-number motif (P.1xx style badges) for any navigation or "jump to" affordance.
- ✅ Keep type monospaced, blocky, and mostly uppercase for headers/labels.

### Don't

- ❌ Add gradients, blur, or anti-aliasing anywhere — teletext graphics are hard-edged by transmission constraint, not choice, and that constraint is the whole aesthetic.
- ❌ Introduce colors outside the seven-hue set — no pastels, no off-black, no tinted greys.
- ❌ Animate with eased transitions — teletext pages cut/flip instantly, they never tween.

### Don't confuse this with…

*Commonly confused neighbors:* ascii-terminal, ansi-bbs-art, amiga-workbench.
