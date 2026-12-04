# Adobe Spectrum

Slug：`spectrum`｜分类：扁平与平台系统｜上游年代：2019–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/spectrum.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Creative-tool oriented, neutral canvas-friendly
- Adobe Clean typeface
- Careful density scales (medium/large)
- Strong theming + accessibility

- 英文别名：Spectrum
- 上游所列来源：Adobe.
- 上游参考例：Adobe Creative Cloud web apps.（识别线索，不表示已实看或获资产授权）
- 易混风格：[carbon-design](carbon-design.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#ffffff",
    "surface": "#f8f8f8",
    "surface-strong": "#eaeaea",
    "border": "#d5d5d5",
    "text": "#1f1f1f",
    "text-muted": "#5a5a5a",
    "primary": "#1473e6",
    "accent": "#9256d9",
    "negative": "#e34850"
  },
  "radius": {
    "sm": "4px",
    "md": "8px",
    "lg": "16px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 2px rgba(0,0,0,0.10)",
    "md": "0 2px 8px rgba(0,0,0,0.12)",
    "lg": "0 8px 24px rgba(0,0,0,0.16)",
    "focus-ring": "0 0 0 2px #ffffff, 0 0 0 4px var(--color-primary)"
  },
  "font": {
    "sans": "'Adobe Clean', 'Source Sans Pro', system-ui, sans-serif",
    "display": "'Adobe Clean', 'Source Sans Pro', system-ui, sans-serif",
    "mono": "'Source Code Pro', ui-monospace, monospace"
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
    "standard": "cubic-bezier(0.15, 0, 0.15, 1)"
  },
  "extra": {
    "focus-ring": "var(--shadow-focus-ring)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Neutral canvas-friendly chrome that stays out of the way of creative content: a soft `--color-primary` blue reserved for actions, generous `--radius-md`/`--radius-lg` on interactive surfaces, and a precise dual-ring `--shadow-focus-ring` (white inner ring + colored outer ring) so focus states read clearly even over busy creative canvases.



### Defining traits

- Creative-tool oriented, neutral canvas-friendly
- Adobe Clean typeface
- Careful density scales (medium/large)
- Strong theming + accessibility

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Because chrome is intentionally neutral/quiet, verify `--color-text-muted` on `--color-surface` still clears 4.5:1 — low-contrast secondary text is an easy regression in this style.
- The dual-ring `--shadow-focus-ring` needs the white inner ring to survive on dark themes too — swap it to match `--color-bg` per theme, not a hardcoded white.
- Icon-only toolbar buttons (common in this style) require `aria-label`s; tooltips alone are not sufficient for screen readers.



### Do

- ✅ Keep the UI chrome neutral so it doesn't compete with user-generated creative content.
- ✅ Use the dual-ring focus treatment consistently across every focusable element.
- ✅ Offer a compact/comfortable density toggle for data-heavy tables and lists.

### Don't

- ❌ Introduce saturated background colors outside of `--color-primary`/`--color-accent` accents.
- ❌ Skip the inner white ring in the focus style — a single colored ring is easy to miss on busy canvases.
- ❌ Overload toolbars with unlabeled icon buttons.

### Don't confuse this with…

*Commonly confused neighbors:* carbon-design.
