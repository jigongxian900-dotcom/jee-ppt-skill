# Formicapunk

Slug：`formicapunk`｜分类：复古未来主义｜上游年代：2010s (evokes 1980s)

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/formicapunk.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Formica, neon, geometric 80s corporate style
- Miami-Vice pastels + chrome
- Grid patterns, glass towers
- Optimistic 80s consumer future

- 英文别名：1980s corporate futurism
- 上游所列来源：Neon-lit 1980s corporate/consumer futurism.
- 上游参考例：Miami Vice; 80s corporate design.（识别线索，不表示已实看或获资产授权）
- 易混风格：[synthwave](synthwave.md)、[memphis-design](memphis-design.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#170f2e",
    "surface": "#241a44",
    "surface-strong": "#2e2158",
    "border": "#5b4b96",
    "text": "#f4eefe",
    "text-muted": "#b6a7dd",
    "primary": "#ff5fa2",
    "accent": "#2fe6d8",
    "chrome": "#c9c3e0"
  },
  "radius": {
    "sm": "2px",
    "md": "4px",
    "lg": "8px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 0 0 1px rgba(255,95,162,0.3), 0 2px 8px rgba(0,0,0,0.4)",
    "md": "0 0 18px rgba(255,95,162,0.35), 0 8px 24px rgba(0,0,0,0.5)",
    "lg": "0 0 32px rgba(47,230,216,0.3), 0 16px 40px rgba(0,0,0,0.55)"
  },
  "font": {
    "sans": "'Eurostile', 'Avenir Next', 'Century Gothic', sans-serif",
    "display": "'Eurostile Extended', 'Bank Gothic', 'Arial Narrow', sans-serif",
    "mono": "'Space Mono', ui-monospace, monospace"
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
    "standard": "cubic-bezier(0.2, 0, 0, 1)",
    "bg-image": "linear-gradient(180deg, #170f2e 0%, #291a4e 55%, #170f2e 100%)",
    "neon-edge": "linear-gradient(90deg, var(--color-primary), var(--color-accent))"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A hairline neon-gradient edge — `--ease-neon-edge`, a horizontal blend from `--color-primary` to `--color-accent` — laid across the top of every raised surface, paired with sharp near-square corners and a soft magenta/teal double-glow shadow. The effect reads like a lit Formica countertop or a chrome-and-glass tower catching sunset light: crisp geometry, glowing seams.



### Defining traits

- Formica, neon, geometric 80s corporate style
- Miami-Vice pastels + chrome
- Grid patterns, glass towers
- Optimistic 80s consumer future

### Accessibility corrections (required)

- The neon glow shadows are decorative, not focus indicators — pair every focusable element with a solid `--color-accent` outline at 2px minimum so keyboard users get a real target.
- `--color-text-muted` (#b6a7dd) on `--color-bg` (#170f2e) sits near the AA threshold for small text — verify with 当前工程的对应校验 and bump weight/size if it fails.
- Reserve pure neon saturation (`--color-primary`/`--color-accent` at full strength) for accents and edges, not body copy — full-saturation text on dark backgrounds vibrates and fatigues reading.



### Do

- ✅ Keep corners sharp (`--radius-sm`/`md`) — rounded corners undercut the chrome-tower geometry.
- ✅ Use the neon-edge gradient as a consistent 1-3px seam, never a full fill.
- ✅ Let the dark `--color-bg` gradient breathe behind panels so glows have room to read.

### Don't

- ❌ Don't round every element into pills — that reads as 2020s SaaS, not 80s corporate.
- ❌ Don't apply the neon glow to every border on a page; reserve it for hero/primary surfaces.
- ❌ Don't drop the chrome neutral entirely — pure magenta/teal without chrome loses the "corporate" half of the style.

### Don't confuse this with…

*Commonly confused neighbors:* synthwave, memphis-design.
