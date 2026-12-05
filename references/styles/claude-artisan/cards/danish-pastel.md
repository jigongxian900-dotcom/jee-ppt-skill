# Danish Pastel

Slug：`danish-pastel`｜分类：亚文化与情绪｜上游年代：2021–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/danish-pastel.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Soft multicolor pastels mixed freely
- Checkerboard, wavy mirrors, smiley motifs
- Cheerful cluttered coziness
- Retro-playful decor

- 英文别名：pastel maximal
- 上游所列来源：Playful pastel maximalist decor aesthetic.
- 上游参考例：Danish Pastel TikTok interiors.（识别线索，不表示已实看或获资产授权）
- 易混风格：[cluttercore](cluttercore.md)、[kidcore](kidcore.md)、[memphis-design](memphis-design.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#fdeef2",
    "surface": "#ffffff",
    "surface-strong": "#fff1c6",
    "border": "#2b2b2b",
    "text": "#2b2b2b",
    "text-muted": "#5b5450",
    "primary": "#ff8fb1",
    "accent": "#8fd3f4",
    "lilac": "#cdb7f6",
    "mint": "#a8e6c1",
    "yellow": "#ffe27a"
  },
  "radius": {
    "sm": "10px",
    "md": "18px",
    "lg": "28px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "3px 3px 0 var(--color-border)",
    "md": "5px 5px 0 var(--color-border)",
    "lg": "8px 8px 0 var(--color-border)"
  },
  "font": {
    "sans": "'Quicksand', 'Nunito', system-ui, sans-serif",
    "display": "'Fredoka', 'Baloo 2', 'Quicksand', sans-serif",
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
    "standard": "cubic-bezier(0.34, 1.56, 0.64, 1)"
  },
  "extra": {
    "checker": "conic-gradient(var(--color-lilac) 90deg, transparent 90deg 180deg, var(--color-lilac) 180deg 270deg, transparent 270deg)",
    "checker-size": "24px 24px"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

The checkerboard wink: a soft conic-gradient checker pattern (`--checker`, in lilac) appears as a texture strip or corner accent on cards and headers — echoing the checkerboard rugs and wavy mirrors of the trend — paired with a flat, hard-edged offset shadow in ink (`--shadow-sm/md/lg` are literal `Npx Npx 0` offsets, no blur) so every shape looks like a cheerful die-cut sticker. Colors mix freely and loudly: pink primary, sky accent, lilac, mint, and yellow all appear across different components in the same view, the way a pastel room mixes furniture colors without hesitation.



### Defining traits

- Soft multicolor pastels mixed freely
- Checkerboard, wavy mirrors, smiley motifs
- Cheerful cluttered coziness
- Retro-playful decor

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Pastel fills (`--color-mint`, `--color-yellow`, `--color-lilac`) are light by nature — never place `--color-text` directly on them without checking 当前工程的对应校验; use them as backgrounds behind the darker `--color-border`-outlined text container instead.
- The bounce/overshoot `--ease-standard` easing must be gated behind `prefers-reduced-motion` — snappy spring motion across many simultaneous elements can be uncomfortable.
- Keep the checker motif decorative and low-opacity behind text zones; never run `var(--checker)` directly under body copy — it's a corner/strip accent, not a text background.



### Do

- ✅ Mix at least three of the five accent colors across a single view for the "playroom" effect.
- ✅ Keep every shape outlined in `--color-border` with the flat offset shadow — that ink outline is what makes pastel read as intentional instead of washed-out.
- ✅ Use the checker motif sparingly as an accent strip, not a full background.

### Don't

- ❌ Drop the ink outline in favor of soft blurred shadows — that turns this into a generic pastel-minimal style and loses the retro-sticker read.
- ❌ Use only one pastel color throughout — the "mixed freely" trait requires variety.
- ❌ Let the checker pattern run under body text — it's decoration, not a text surface.

### Don't confuse this with…

*Commonly confused neighbors:* cluttercore, kidcore, memphis-design.
