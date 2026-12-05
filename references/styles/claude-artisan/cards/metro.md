# Metro / Microsoft Design Language

Slug：`metro`｜分类：扁平与平台系统｜上游年代：2010–2017

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/metro.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Live Tiles grid; content over chrome
- Bold Segoe typography, edge-to-edge
- Motion and typographic hierarchy
- Flat, colorful, no skeuomorphism

- 英文别名：Metro UI, Modern UI, Windows Phone design
- 上游所列来源：Microsoft, Windows Phone 7 (2010), Windows 8.
- 上游参考例：Windows Phone 7/8; Windows 8 Start screen.（识别线索，不表示已实看或获资产授权）
- 易混风格：[flat-design](flat-design.md)、[fluent-design-2](fluent-design-2.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#0d0d0d",
    "surface": "#1a1a1a",
    "surface-strong": "#262626",
    "border": "#3a3a3a",
    "text": "#ffffff",
    "text-muted": "#a6a6a6",
    "primary": "#2d89ef",
    "accent": "#e51400",
    "tile-purple": "#6a00ff",
    "tile-green": "#00a300",
    "tile-teal": "#00aba9"
  },
  "radius": {
    "sm": "0px",
    "md": "0px",
    "lg": "0px",
    "pill": "0px"
  },
  "shadow": {
    "sm": "none",
    "md": "none",
    "lg": "none"
  },
  "font": {
    "sans": "'Segoe UI', 'Segoe UI Light', system-ui, sans-serif",
    "display": "'Segoe UI Light', 'Segoe UI', system-ui, sans-serif",
    "mono": "'Consolas', ui-monospace, monospace"
  },
  "text": {
    "xs": "0.75rem",
    "sm": "0.875rem",
    "base": "1rem",
    "lg": "1.125rem",
    "xl": "1.5rem",
    "2xl": "2rem",
    "3xl": "2.75rem",
    "4xl": "3.5rem",
    "5xl": "5rem"
  },
  "space": {
    "1": "4px",
    "2": "8px",
    "3": "12px",
    "4": "16px",
    "6": "24px",
    "8": "32px",
    "12": "48px",
    "16": "64px",
    "24": "96px"
  },
  "ease": {
    "standard": "cubic-bezier(0.1, 0.9, 0.2, 1)"
  },
  "extra": {
    "tile-grid-gap": "2px"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A grid of flat, solid-color rectangular tiles with zero radius, zero shadow, and typography doing all the work — Segoe UI Light headlines set oversized and cropped tight against the edge of the viewport, as if the words themselves are the chrome. There is no bevel, no gradient, no drop shadow anywhere: color blocks and type scale are the *only* hierarchy tools, and the thin `--tile-grid-gap` between tiles is the only separator.



### Defining traits

- Live Tiles grid; content over chrome
- Bold Segoe typography, edge-to-edge
- Motion and typographic hierarchy
- Flat, colorful, no skeuomorphism

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Zero-radius, zero-shadow tiles rely entirely on color-block contrast for separation — verify every tile fill against `--color-text` (white) with 当前工程的对应校验, since tile accent colors (`--color-tile-purple`, `--color-tile-green`) vary widely in luminance.
- Because there is no border or shadow to signal focus, focus-visible states need an explicit high-contrast outline (not just a color shift) — a color-only cue fails for low-vision and colorblind users.
- Edge-to-edge, oversized Segoe Light type can crop or truncate at small viewports — set a minimum readable size and never rely on cropping alone to imply "more content."



### Do

- ✅ Let solid color blocks and typographic scale carry all hierarchy — no shadows, no gradients, no bevels.
- ✅ Keep tiles perfectly square-cornered and edge-aligned to a strict grid with a consistent `--tile-grid-gap`.
- ✅ Set headlines in `--font-display` oversized and cropped tight to the viewport edge.

### Don't

- ❌ Add any drop shadow, gradient, or rounded corner — it immediately reads as a different style.
- ❌ Use icons as the primary label — Metro leans on typographic labels over iconography.
- ❌ Let tile colors go below 4.5:1 contrast against white text just because they look "on-brand."

### Don't confuse this with…

*Commonly confused neighbors:* flat-design, fluent-design-2.

vs flat-design: flat-design is the general web aesthetic that followed Metro; Metro specifically means the Live Tile grid, edge-to-edge Segoe type, and zero-ornament color blocks of Windows Phone/8. vs fluent-design-2: Fluent is Metro's successor — it reintroduces depth (Mica/Acrylic, shadow, rounded corners) that Metro deliberately rejects.
