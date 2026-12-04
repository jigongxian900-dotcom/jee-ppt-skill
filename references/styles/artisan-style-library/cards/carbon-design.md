# Carbon Design System

Slug：`carbon-design`｜分类：扁平与平台系统｜上游年代：2017–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/carbon-design.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- 2x grid, IBM Plex typeface
- Restrained, enterprise, data-dense
- Productive vs expressive themes
- Strong accessibility standards

- 英文别名：Carbon, IBM Carbon
- 上游所列来源：IBM.
- 上游参考例：IBM Cloud; enterprise dashboards.（识别线索，不表示已实看或获资产授权）
- 易混风格：[ant-design](ant-design.md)、[polaris](polaris.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#161616",
    "surface": "#262626",
    "surface-strong": "#393939",
    "border": "#525252",
    "text": "#f4f4f4",
    "text-muted": "#c6c6c6",
    "primary": "#4589ff",
    "accent": "#08bdba"
  },
  "radius": {
    "sm": "0px",
    "md": "0px",
    "lg": "0px",
    "pill": "2px"
  },
  "shadow": {
    "sm": "0 1px 2px rgba(0,0,0,0.3)",
    "md": "0 2px 6px rgba(0,0,0,0.35)",
    "lg": "0 4px 12px rgba(0,0,0,0.4)"
  },
  "font": {
    "sans": "'IBM Plex Sans', 'Helvetica Neue', system-ui, sans-serif",
    "display": "'IBM Plex Sans', system-ui, sans-serif",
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
    "4xl": "2.875rem",
    "5xl": "3.75rem"
  },
  "space": {
    "1": "4px",
    "2": "8px",
    "3": "16px",
    "4": "16px",
    "6": "24px",
    "8": "32px",
    "12": "48px",
    "16": "64px",
    "24": "96px"
  },
  "ease": {
    "standard": "cubic-bezier(0.2, 0, 0.38, 0.9)"
  },
  "extra": {
    "underline-active": "2px solid var(--color-primary)",
    "grid-tint": "rgba(255,255,255,0.02)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Everything is a rectangle: `--radius-sm/md/lg` are all `0px`, so no card, button, or field ever curves — the only "soft" token in the whole system is the 2px `--radius-pill` used sparingly for tags. Interactive state is communicated by a 2px `--underline-active` bottom rule and by IBM Plex Sans/Mono's distinctive geometric letterforms, laid out on the strict 2x grid, rather than by shape or shadow.



### Defining traits

- 2x grid, IBM Plex typeface
- Restrained, enterprise, data-dense
- Productive vs expressive themes
- Strong accessibility standards

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Carbon's dark theme (`--color-bg` #161616) is tuned for high contrast by design — preserve that intent and re-verify `--color-text-muted` against every surface variant with 当前工程的对应校验 rather than lightening it for "softness."
- Because there is no radius or shadow signaling interactivity, focus and hover states rely entirely on the `--underline-active` rule and fill changes — make sure focus-visible always shows a 2px outline independent of hover-only cues.
- Dense 2x-grid tables need generous row height and clear zebra striping (`--grid-tint`) so scanning rows doesn't require color perception alone.



### Do

- ✅ Keep every corner sharp — `--radius-sm/md/lg` are all 0px; treat any curve as a bug.
- ✅ Signal active/selected state with the 2px `--underline-active` rule, not with fills or radius.
- ✅ Lay content out on the strict 2x spacing grid (`--space-*` values are all multiples of 4/8).

### Don't

- ❌ Round any corner "for friendliness" — it breaks the entire visual language instantly.
- ❌ Add soft ambient shadows beyond the flat `--shadow-sm/md/lg` triplet.
- ❌ Rely on IBM Plex Sans alone for numeric/tabular data — use `--font-mono` (IBM Plex Mono) for figures and code.

### Don't confuse this with…

*Commonly confused neighbors:* ant-design, polaris.

vs ant-design: Ant Design keeps small 4–8px radii and soft shadows for a friendlier enterprise feel; Carbon is uncompromisingly square with zero radius. vs polaris: Polaris uses generous rounding (`--radius-lg` 12px) and warm neutral surfaces; Carbon is sharp-cornered and cooler/darker by default.
