# Analytics Dashboard

Slug：`dashboard-analytics`｜分类：扁平与平台系统｜上游年代：Ongoing

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/dashboard-analytics.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Card grids, KPI tiles, charts, tables
- Neutral surfaces, one or two accent colors
- Dense but scannable, clear hierarchy
- Function-first legibility

- 英文别名：admin dashboard, data dashboard
- 上游所列来源：Conventional data-product UI patterns.
- 上游参考例：Stripe Dashboard; Vercel Analytics; admin panels.（识别线索，不表示已实看或获资产授权）
- 易混风格：[bento-grid](bento-grid.md)、[material-design-3](material-design-3.md)、[carbon-design](carbon-design.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f5f6f8",
    "surface": "#ffffff",
    "surface-strong": "#eef0f4",
    "border": "#e2e5eb",
    "text": "#1b2130",
    "text-muted": "#5b6274",
    "primary": "#4f46e5",
    "accent": "#16a34a",
    "negative": "#dc2626"
  },
  "radius": {
    "sm": "6px",
    "md": "10px",
    "lg": "14px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 2px rgba(16,24,40,0.06)",
    "md": "0 2px 8px rgba(16,24,40,0.08)",
    "lg": "0 8px 24px rgba(16,24,40,0.10)"
  },
  "font": {
    "sans": "'Inter', 'Helvetica Neue', system-ui, -apple-system, sans-serif",
    "display": "'Inter', system-ui, sans-serif",
    "mono": "'IBM Plex Mono', ui-monospace, monospace"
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
    "kpi-label-color": "var(--color-text-muted)",
    "hairline": "1px solid var(--color-border)",
    "tabular": "'tnum' 1, 'lnum' 1"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A neutral light-gray canvas (`--color-bg`) holding tight white KPI/card tiles with a single indigo `--color-primary` for the one primary action per view, a green/red pair (`--color-accent` / `--color-negative`) reserved strictly for up/down data deltas, and tabular numerals (`--tabular`) on every metric so columns of numbers align. The signature move isn't decorative — it's disciplined restraint so the data, not the chrome, carries visual weight.



### Defining traits

- Card grids, KPI tiles, charts, tables
- Neutral surfaces, one or two accent colors
- Dense but scannable, clear hierarchy
- Function-first legibility

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Never encode up/down or good/bad purely by `--color-accent` (green) vs `--color-negative` (red) — always pair with an icon (arrow) or explicit sign (+/−) for colorblind users.
- Dense tables need enough row height and `--hairline` contrast to scan without a cursor — verify `--color-border` against `--color-surface` clears at least a 3:1 non-text contrast ratio.
- Chart colors (beyond `--color-primary`/`--color-accent`/`--color-negative`) must be chosen from a colorblind-safe categorical palette — don't default to arbitrary hues per series.



### Do

- ✅ Reserve saturated color for exactly one primary action and data deltas — everything else stays neutral gray.
- ✅ Use tabular numerals on every metric so multi-row numbers align vertically.
- ✅ Keep KPI tiles and charts on `--color-surface` white against the `--color-bg` gray canvas for clear figure/ground separation.

### Don't

- ❌ Color-code every card differently "for visual interest" — it destroys the data hierarchy.
- ❌ Use proportional (non-tabular) numerals in tables or KPI tiles.
- ❌ Add decorative shadows/gradients to charts — keep the data ink-to-chrome ratio high.

### Don't confuse this with…

*Commonly confused neighbors:* bento-grid, material-design-3, carbon-design.
