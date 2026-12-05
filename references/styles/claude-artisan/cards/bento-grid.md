# Bento Grid

Slug：`bento-grid`｜分类：极简、编辑与有机｜上游年代：2022–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/bento-grid.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Modular rounded-rectangle cells of varied sizes
- Each cell one idea/feature; dense but tidy
- Consistent gaps, mixed media per cell
- Scannable dashboard-like composition

- 英文别名：bento box layout, bento UI
- 上游所列来源：Named after Japanese bento boxes; popularized by Apple keynote slides & MagicUI.
- 上游参考例：Apple keynote feature slides; Vercel/Linear marketing; MagicUI.（识别线索，不表示已实看或获资产授权）
- 易混风格：[minimalism](minimalism.md)、[dashboard-analytics](dashboard-analytics.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#0b0b0f",
    "surface": "#16161d",
    "surface-2": "#1f1f28",
    "text": "#f5f5f7",
    "text-muted": "#a1a1aa",
    "primary": "#0a84ff",
    "accent": "#30d158",
    "border": "rgba(255,255,255,0.08)"
  },
  "radius": {
    "sm": "14px",
    "md": "20px",
    "lg": "28px",
    "cell": "24px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 2px rgba(0,0,0,0.4)",
    "cell": "0 8px 30px rgba(0,0,0,0.35)"
  },
  "blur": {},
  "font": {
    "sans": "'Inter', 'SF Pro Text', system-ui, sans-serif",
    "display": "'Inter Display', 'SF Pro Display', system-ui, sans-serif",
    "mono": "'JetBrains Mono', monospace"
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
    "grid-gap": "16px",
    "cell-padding": "24px"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A modular grid of rounded-rectangle cells of varying sizes, each holding exactly one idea/feature, with consistent gaps. Scannable, dashboard-like composition (named after Japanese bento boxes).



### Defining traits

- Modular rounded-rectangle cells of varied sizes
- Each cell one idea/feature; dense but tidy
- Consistent gaps, mixed media per cell
- Scannable dashboard-like composition

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Ensure a logical DOM/reading order independent of the visual grid placement.
- Each cell should be a real landmark/section with a heading, not just a div.
- Maintain contrast per cell — cells may have different backgrounds.



### Do

- ✅ Vary cell sizes to create rhythm; one hero cell.
- ✅ Keep gaps and corner radius uniform across all cells.
- ✅ One idea per cell — resist cramming.

### Don't

- ❌ Make every cell the same size (loses the bento charm).
- ❌ Overflow cells with multiple competing ideas.
- ❌ Let the grid collapse to chaos on mobile — define a clear stack order.

### Don't confuse this with…

*Commonly confused neighbors:* minimalism, dashboard-analytics.
