# Duotone

Slug：`duotone`｜分类：纹理、材料与渲染｜上游年代：Print heritage → 2015 web

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/duotone.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Two-color gradient mapped onto photos
- High-contrast bold pairings
- Unifies mixed imagery
- Punchy, modern, brand-forward

- 英文别名：two-tone, bitone
- 上游所列来源：Spotify's 2015 rebrand mainstreamed digital duotone.
- 上游参考例：Spotify 2015 identity; festival branding.（识别线索，不表示已实看或获资产授权）
- 易混风格：[halftone](halftone.md)、[risograph](risograph.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#0e1f17",
    "surface": "#133527",
    "surface-strong": "#1a4732",
    "border": "#2fae74",
    "text": "#eafff2",
    "text-muted": "#9fe3bd",
    "primary": "#34d980",
    "accent": "#ff3e6c",
    "tone-shadow": "#0e1f17",
    "tone-highlight": "#ff3e6c"
  },
  "radius": {
    "sm": "4px",
    "md": "8px",
    "lg": "12px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 8px rgba(0,0,0,0.3)",
    "md": "0 6px 20px rgba(0,0,0,0.4)",
    "lg": "0 16px 40px rgba(0,0,0,0.5)"
  },
  "font": {
    "sans": "'Circular', 'Helvetica Neue', system-ui, sans-serif",
    "display": "'Gotham', 'Circular', system-ui, sans-serif",
    "mono": "ui-monospace, monospace"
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
    "5xl": "4rem"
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
    "standard": "cubic-bezier(0.2, 0, 0, 1)"
  },
  "extra": {
    "duotone-ramp": "linear-gradient(135deg, var(--tone-shadow) 0%, var(--color-primary) 55%, var(--tone-highlight) 130%)",
    "duotone-wash": "linear-gradient(180deg, rgba(52,217,128,0.16), rgba(255,62,108,0.10))"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Every photographic or textured surface is mapped through exactly two brand colors — a dark `--tone-shadow` and a bright `--tone-highlight` — via a diagonal `--duotone-ramp` gradient (simulating a CSS `filter` duotone effect: darks go to shadow, lights go to highlight, no third color, no true grayscale). A thin `--duotone-wash` overlay ties flat UI chrome back to the same two-color story even where there's no photo to map.



### Defining traits

- Two-color gradient mapped onto photos
- High-contrast bold pairings
- Unifies mixed imagery
- Punchy, modern, brand-forward

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Photos run through a duotone filter can lose the luminance contrast that made them readable — always composite the ramp with `mix-blend-mode` over a desaturated base and check that key image content (faces, icons) survives at both gradient extremes.
- `--color-tone-highlight` (`#ff3e6c`) on `--color-tone-shadow` (`#0e1f17`) must be checked with 当前工程的对应校验 before using it for body text — reserve the highlight tone for large text/accents if it fails.
- Don't let the duotone wash reduce a focus ring's visibility — focus indicators need a solid, non-gradient outline on top of any wash.



### Do

- ✅ Run every photo/illustration through the same two-color ramp, no exceptions.
- ✅ Use the ramp's extremes as flat solids for small UI (badges, ticks) — never blend at tiny sizes.
- ✅ Keep the ramp direction and angle constant across the page.

### Don't

- ❌ Introduce a third arbitrary hue outside `--color-tone-shadow`/`--color-tone-highlight`.
- ❌ Apply the gradient to dense body text or small UI labels.
- ❌ Let photos stay full-color anywhere near duotone-treated ones — mixed treatment reads as a bug.

### Don't confuse this with…

*Commonly confused neighbors:* halftone, risograph.
