# Salesforce Lightning

Slug：`lightning-design`｜分类：扁平与平台系统｜上游年代：2015–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/lightning-design.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Enterprise CRM density and consistency
- Token-driven theming (SLDS)
- Data tables, utility icons
- Neutral, professional palette

- 英文别名：SLDS, Lightning Design System
- 上游所列来源：Salesforce.
- 上游参考例：Salesforce Lightning Experience.（识别线索，不表示已实看或获资产授权）
- 易混风格：[carbon-design](carbon-design.md)、[ant-design](ant-design.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f3f3f3",
    "surface": "#ffffff",
    "surface-strong": "#f4f6f9",
    "border": "#dddbda",
    "text": "#181818",
    "text-muted": "#706e6b",
    "primary": "#0176d3",
    "accent": "#04844b",
    "danger": "#ba0517"
  },
  "radius": {
    "sm": "4px",
    "md": "4px",
    "lg": "8px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 2px rgba(0,0,0,0.10)",
    "md": "0 2px 6px rgba(0,0,0,0.12)",
    "lg": "0 4px 14px rgba(0,0,0,0.14)"
  },
  "font": {
    "sans": "'Salesforce Sans', 'Inter', system-ui, sans-serif",
    "display": "'Salesforce Sans', 'Inter', system-ui, sans-serif",
    "mono": "ui-monospace, 'SFMono-Regular', monospace"
  },
  "text": {
    "xs": "0.75rem",
    "sm": "0.8125rem",
    "base": "0.875rem",
    "lg": "1rem",
    "xl": "1.25rem",
    "2xl": "1.5rem",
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
    "24": "88px"
  },
  "ease": {
    "standard": "cubic-bezier(0.4, 0, 0.2, 1)"
  },
  "extra": {
    "brand-rule": "var(--color-primary)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A token-driven CRM density system: every record, list, and panel is a compact `--color-surface` rectangle with a `--radius-sm/md` corner, separated on a neutral `--color-bg` grey canvas, with the Salesforce blue (`--color-primary` #0176d3) reserved almost exclusively for the single `--brand-rule` accent — a link color, an active-tab underline, an icon tint — never a full-bleed fill. The system is built to let hundreds of dense record fields sit on screen at once without visual noise, so color is rationed and utility icons carry most of the meaning.



### Defining traits

- Enterprise CRM density and consistency
- Token-driven theming (SLDS)
- Data tables, utility icons
- Neutral, professional palette

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Because color is rationed (only the `--brand-rule` blue and semantic `--color-accent`/`--color-danger` carry meaning), never use color alone to distinguish record status — pair every status color with a text label or icon, verified with 当前工程的对应校验.
- Dense data tables with 1px dividers and small `--text-sm`/`--text-xs` type need enough row height and padding (`--space-2`+) to stay scannable — don't compress further for "more rows visible."
- Utility icons that stand in for labels (a common SLDS pattern) must carry an accessible name/tooltip — an icon-only affordance with a color-only hover state is not sufficient.



### Do

- ✅ Reserve `--color-primary` for exactly one brand action per view plus the `--brand-rule` accent line — don't fill multiple elements with it.
- ✅ Keep buttons mostly neutral (outline) with a single brand button per section.
- ✅ Lean on utility icons + `--font-mono`/tabular figures for dense record data.

### Don't

- ❌ Fill every button and card header with `--color-primary` — it collapses the neutral/brand hierarchy SLDS depends on.
- ❌ Use rounded pill shapes outside of toggles and status badges — most Lightning surfaces are `--radius-sm`/`--radius-md` rectangles.
- ❌ Let record-dense tables get so tight that row hover/selection states become the only way to track position.

### Don't confuse this with…

*Commonly confused neighbors:* carbon-design, ant-design.

vs carbon-design: Carbon is zero-radius everywhere and IBM Plex-typeset; Lightning keeps a small 4px radius and Salesforce Sans, with color rationed to a single brand accent rather than Carbon's underline-driven active state. vs ant-design: antd fills primary buttons and focus rings liberally with saturated blue across the whole UI; Lightning treats blue as a scarce brand resource against a mostly neutral, icon-driven surface.
