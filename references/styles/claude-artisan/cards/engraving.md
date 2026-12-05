# Engraving / Line Art

Slug：`engraving`｜分类：纹理、材料与渲染｜上游年代：Print heritage

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/engraving.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Fine hatching and cross-hatching for tone
- Monochrome, high detail line work
- Vintage currency/certificate feel
- Premium, heritage, editorial

- 英文别名：etching, woodcut, hatching
- 上游所列来源：Old-master engraving/etching revival.
- 上游参考例：Financial/whisky brand illustration; Ivan Ramen-style menus.（识别线索，不表示已实看或获资产授权）
- 易混风格：[blueprint](blueprint.md)、[victorian](victorian.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f2ead9",
    "surface": "#ece1cb",
    "surface-strong": "#e4d5b8",
    "border": "#2b2013",
    "text": "#1c140b",
    "text-muted": "#4a3a24",
    "primary": "#5a2e12",
    "accent": "#8a6d3b",
    "ink": "#241a0e"
  },
  "radius": {
    "sm": "2px",
    "md": "2px",
    "lg": "3px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 0 rgba(36,26,14,0.3)",
    "md": "0 2px 0 rgba(36,26,14,0.28), 0 4px 8px rgba(36,26,14,0.18)",
    "lg": "0 4px 0 rgba(36,26,14,0.26), 0 10px 20px rgba(36,26,14,0.22)"
  },
  "font": {
    "sans": "'Freight Text', 'Georgia', 'Iowan Old Style', serif",
    "display": "'Playfair Display', 'Didot', 'Georgia', serif",
    "mono": "'Courier Prime', ui-monospace, monospace"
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
    "border-certificate": "3px double var(--color-ink)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Tone is built from line density, never flat fill or gradient: repeating fine diagonal `linear-gradient` hairlines (simulated hatching/cross-hatching) stand in for shading on every raised surface, edged by a hairline `--color-ink` rule and a double-line "certificate" border (`--border-certificate`) on the most important panels, evoking a banknote or etched plate.



### Defining traits

- Fine hatching and cross-hatching for tone
- Monochrome, high detail line work
- Vintage currency/certificate feel
- Premium, heritage, editorial

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Cross-hatch fills must stay decorative, never sit directly under body text — the line texture reduces effective contrast even when the base tone passes.
- Serif display faces (Playfair/Didot) have thin strokes at small sizes; keep body copy on `--font-sans` and reserve display type for headings ≥ `--text-xl`.
- Verify `--color-text-muted` against `--color-bg` and `--color-surface` explicitly — the sepia palette is naturally low-contrast and needs checking, not assuming.



### Do

- ✅ Build all shading from line density (hatching), never flat gradients.
- ✅ Reserve the double-line `--border-certificate` treatment for the most premium/important surfaces.
- ✅ Keep the palette strictly monochrome sepia/ink — no saturated color.

### Don't

- ❌ Introduce soft drop-shadows or blur — everything is hard-edged line work.
- ❌ Use bright, saturated accent colors that break the antique-print illusion.
- ❌ Overuse hatching so densely it competes with text for attention.

### Don't confuse this with…

*Commonly confused neighbors:* blueprint, victorian.
