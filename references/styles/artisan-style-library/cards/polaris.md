# Shopify Polaris

Slug：`polaris`｜分类：扁平与平台系统｜上游年代：2017–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/polaris.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Merchant-admin focused, calm and legible
- Card-based layouts, clear affordances
- Accessible, restrained color
- Content guidelines baked in

- 英文别名：Polaris
- 上游所列来源：Shopify.
- 上游参考例：Shopify admin.（识别线索，不表示已实看或获资产授权）
- 易混风格：[carbon-design](carbon-design.md)、[atlassian-design](atlassian-design.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f1f2f4",
    "surface": "#ffffff",
    "surface-strong": "#f6f6f7",
    "border": "#d2d5d9",
    "text": "#1a1c1d",
    "text-muted": "#5c5f62",
    "primary": "#008060",
    "accent": "#2c6ecb",
    "critical": "#d82c0d"
  },
  "radius": {
    "sm": "6px",
    "md": "8px",
    "lg": "12px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 0 rgba(26, 28, 29, 0.05)",
    "md": "0 1px 3px rgba(26, 28, 29, 0.1), 0 1px 2px rgba(26,28,29,0.06)",
    "lg": "0 4px 10px rgba(26, 28, 29, 0.12)"
  },
  "font": {
    "sans": "-apple-system, 'Segoe UI', 'Helvetica Neue', system-ui, sans-serif",
    "display": "-apple-system, 'Segoe UI', system-ui, sans-serif",
    "mono": "ui-monospace, 'SFMono-Regular', monospace"
  },
  "text": {
    "xs": "0.75rem",
    "sm": "0.8125rem",
    "base": "0.875rem",
    "lg": "1rem",
    "xl": "1.25rem",
    "2xl": "1.625rem",
    "3xl": "2rem",
    "4xl": "2.5rem",
    "5xl": "3.25rem"
  },
  "space": {
    "1": "4px",
    "2": "8px",
    "3": "12px",
    "4": "16px",
    "6": "20px",
    "8": "28px",
    "12": "40px",
    "16": "56px",
    "24": "80px"
  },
  "ease": {
    "standard": "cubic-bezier(0.4, 0, 0.2, 1)"
  },
  "extra": {
    "focus-ring": "0 0 0 4px rgba(0, 91, 211, 0.24)",
    "card-divider": "1px solid var(--color-border)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Merchant-first calm: content lives inside generously rounded (`--radius-lg`, 12px) white cards separated by hairline `--card-divider`s, floating just barely above a cool neutral `--color-bg` (#f1f2f4) with the lightest possible `--shadow-sm` (a 1px bottom line, not a blur). Every actionable element gets a wide, soft `--focus-ring` (4px, low-opacity blue) instead of a hard ring, so the whole admin feels quiet and legible even when a merchant is staring at it for hours.



### Defining traits

- Merchant-admin focused, calm and legible
- Card-based layouts, clear affordances
- Accessible, restrained color
- Content guidelines baked in

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Polaris deliberately keeps color restrained — don't let `--color-text-muted` (#5c5f62) drift lighter for "elegance"; verify it against both `--color-surface` and `--color-surface-strong` with 当前工程的对应校验.
- The signature wide `--focus-ring` is soft by design (24% opacity); confirm it's still visually distinct enough at 3:1 against adjacent card backgrounds, and never rely on it as the sole focus cue on custom controls.
- Because sections within a card are divided only by hairlines (`--card-divider`), don't let related-but-distinct actions (e.g., "Save" vs "Delete") sit close enough that a merchant could misclick — preserve Polaris's generous internal padding (`--space-4`+).



### Do

- ✅ Group related content into one `--radius-lg` card with internal `--card-divider` hairlines, not multiple stacked mini-cards.
- ✅ Keep the palette restrained — one green primary, one blue accent, one red critical; resist adding more brand colors.
- ✅ Use the soft 4px `--focus-ring` consistently on every focusable control.

### Don't

- ❌ Add heavy shadows or gradients to cards — Polaris cards are nearly flat, separated by a hairline, not elevation.
- ❌ Introduce a second accent color for "visual interest" — restraint is the point.
- ❌ Nest cards inside cards; use dividers within one card instead.

### Don't confuse this with…

*Commonly confused neighbors:* carbon-design, atlassian-design.

vs carbon-design: Carbon is zero-radius, cooler, and darker by default; Polaris rounds everything (12px cards) and stays light/neutral. vs atlassian-design: Atlassian leans bluer and more saturated with heavier layered shadows; Polaris is calmer, greener-primaried, and nearly shadow-free.
