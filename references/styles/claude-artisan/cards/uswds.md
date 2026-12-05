# U.S. Web Design System

Slug：`uswds`｜分类：扁平与平台系统｜上游年代：2017–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/uswds.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Accessibility- and trust-first (Section 508)
- Government blue/red/neutral palette
- Public Sans typeface
- Plain-language, high-legibility

- 英文别名：USWDS
- 上游所列来源：U.S. General Services Administration (18F).
- 上游参考例：US federal government websites.（识别线索，不表示已实看或获资产授权）
- 易混风格：[govuk-design](govuk-design.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#ffffff",
    "surface": "#f0f0f0",
    "surface-strong": "#e6e6e6",
    "border": "#a9aeb1",
    "text": "#1b1b1b",
    "text-muted": "#565c65",
    "primary": "#005ea2",
    "accent": "#b50909",
    "primary-dark": "#1a4480",
    "focus": "#2491ff"
  },
  "radius": {
    "sm": "4px",
    "md": "6px",
    "lg": "8px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 2px rgba(0, 0, 0, 0.12)",
    "md": "0 2px 6px rgba(0, 0, 0, 0.14)",
    "lg": "0 4px 12px rgba(0, 0, 0, 0.16)",
    "none": "none"
  },
  "font": {
    "sans": "'Public Sans', system-ui, -apple-system, sans-serif",
    "display": "'Public Sans', system-ui, sans-serif",
    "mono": "'Roboto Mono', ui-monospace, monospace"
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
    "gov-band": "linear-gradient(180deg, var(--color-primary-dark) 0%, var(--color-primary-dark) 70%, var(--color-accent) 70%, var(--color-accent) 100%)",
    "trust-rule": "4px solid var(--color-primary)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Trust-first plain design: a thick 4px `--color-primary` top rule (the "banner rule") anchors every page header, a blue/red/neutral palette signals authority without decoration, and Public Sans keeps everything legible at any zoom level. Every interactive control gets an unmistakable 2px `--color-focus` outline — accessibility is not optional polish here, it's the point.



### Defining traits

- Accessibility- and trust-first (Section 508)
- Government blue/red/neutral palette
- Public Sans typeface
- Plain-language, high-legibility

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- This is a WCAG-mandated system — verify every text/background pair hits 4.5:1 (body) or 3:1 (large text) with no exceptions.
- Never rely on `--color-accent` red alone to mean "error" — always pair with icon + text.
- The `--color-focus` outline must be 2px minimum and never suppressed with `outline: none` even in custom components.
- Support 200% browser zoom without horizontal scroll or clipped content — this is a hard federal requirement, not a nicety.



### Do

- ✅ Use plain, short sentences and visible labels over icons-only.
- ✅ Keep the `--trust-rule` reserved for identity/official banners, not decoration.
- ✅ Test every flow at 200% zoom and with keyboard-only navigation.

### Don't

- ❌ Round corners past `--radius-lg` (8px) — this style stays boxy and official.
- ❌ Use color as the sole differentiator for state or status.
- ❌ Hide focus indicators for aesthetic reasons.

### Don't confuse this with…

*Commonly confused neighbors:* govuk-design.
