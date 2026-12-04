# Marble / Stone

Slug：`marble`｜分类：纹理、材料与渲染｜上游年代：Timeless

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/marble.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Veined marble surfaces and swirls
- Cream, black, green, gold veining
- Premium, weighty, classical
- Fluid ink-marble variants

- 英文别名：marbled, stone texture
- 上游所列来源：Natural stone as luxury material reference.
- 上游参考例：Luxury/beauty branding; classical museum sites.（识别线索，不表示已实看或获资产授权）
- 易混风格：[engraving](engraving.md)、[art-deco](art-deco.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f7f4ee",
    "surface": "#fdfcf9",
    "surface-strong": "#efe9dd",
    "border": "#d8cfbd",
    "text": "#241f1a",
    "text-muted": "#5c5346",
    "primary": "#1f3d33",
    "accent": "#b08a3e",
    "vein": "#8a8272",
    "vein-dark": "#38332b"
  },
  "radius": {
    "sm": "2px",
    "md": "4px",
    "lg": "8px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 3px rgba(36,31,26,0.10)",
    "md": "0 6px 18px rgba(36,31,26,0.14)",
    "lg": "0 16px 40px rgba(36,31,26,0.18)"
  },
  "font": {
    "sans": "'Cormorant Garamond', 'Georgia', serif",
    "display": "'Didot', 'Playfair Display', 'Georgia', serif",
    "mono": "ui-monospace, 'Courier New', monospace"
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
    "gold-hairline": "1px solid rgba(176,138,62,0.55)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A restrained gold hairline (`--gold-hairline: 1px solid rgba(176,138,62,0.55)`) framing every card and section, laid over a cream stone ground with subtle vein-colored (`--color-vein`/`--color-vein-dark`) gradient texture. Corners stay nearly square, type is a classical serif, and weight comes from generous whitespace rather than saturation.



### Defining traits

- Veined marble surfaces and swirls
- Cream, black, green, gold veining
- Premium, weighty, classical
- Fluid ink-marble variants

### Accessibility corrections (required)

- `--gold-hairline` at 0.55 alpha is a decorative border, not a state indicator — give focus states a solid, opaque `--color-primary` outline at 2px minimum.
- Verify `--color-text-muted` (#5c5346) against `--color-surface` (#fdfcf9) with 当前工程的对应校验 — warm greys on cream can read softer than they measure.
- Keep vein texture (`--color-vein`) restricted to backgrounds/borders; never let veining cross behind body paragraphs at strengths that reduce text contrast.



### Do

- ✅ Use the gold hairline consistently as the one accent color across borders and small UI marks.
- ✅ Lean on generous whitespace and serif type to carry the "premium" feel instead of heavy color.
- ✅ Keep radii small and square — rounded corners undercut the classical stone reference.

### Don't

- ❌ Don't overuse `--color-accent` gold as a fill color — it should stay a line/text accent, not a background.
- ❌ Don't mix in bright saturated hues; the palette is deliberately restrained (cream, deep green, gold, ink).
- ❌ Don't let vein texture become busy enough to compete with typography.

### Don't confuse this with…

*Commonly confused neighbors:* engraving, art-deco.
