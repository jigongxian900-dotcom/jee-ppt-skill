# Stipple / Pointillism

Slug：`stipple`｜分类：纹理、材料与渲染｜上游年代：Print/art heritage

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/stipple.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Tone built from dots of varying density
- Fine detailed dotwork portraits
- WSJ 'hedcut' style
- Refined, editorial, tactile

- 英文别名：dotwork, pointillist
- 上游所列来源：Engraving stipple and Seurat's pointillism.
- 上游参考例：Wall Street Journal hedcuts; Seurat.（识别线索，不表示已实看或获资产授权）
- 易混风格：[halftone](halftone.md)、[engraving](engraving.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f7f5ef",
    "surface": "#ffffff",
    "surface-strong": "#ece8dc",
    "border": "#cfc9b8",
    "text": "#1e1c17",
    "text-muted": "#5e594c",
    "primary": "#2b2620",
    "accent": "#a1361c",
    "dot": "#1e1c17"
  },
  "radius": {
    "sm": "2px",
    "md": "4px",
    "lg": "8px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 2px rgba(30,28,23,0.10)",
    "md": "0 3px 10px rgba(30,28,23,0.12)",
    "lg": "0 10px 24px rgba(30,28,23,0.16)"
  },
  "font": {
    "sans": "'Georgia', 'Source Serif Pro', serif",
    "display": "'Playfair Display', 'Georgia', serif",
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
    "standard": "cubic-bezier(0.4, 0, 0.2, 1)"
  },
  "extra": {
    "stipple-fine": "radial-gradient(circle, var(--color-dot) 0.6px, transparent 0.6px)",
    "stipple-coarse": "radial-gradient(circle, var(--color-dot) 1px, transparent 1px)",
    "stipple-size-fine": "4px 4px",
    "stipple-size-coarse": "7px 7px"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Tone is built entirely from dot density rather than flat fill: a radial-gradient dot pattern (`--stipple-fine` at 4px tiles for shading, `--stipple-coarse` at 7px tiles for shadow/emphasis) is layered over surfaces instead of solid color washes. Backgrounds stay cream/paper-toned so the dotwork reads like ink on stock, and the palette leans near-monochrome with one editorial accent (`--color-accent`).



### Defining traits

- Tone built from dots of varying density
- Fine detailed dotwork portraits
- WSJ 'hedcut' style
- Refined, editorial, tactile

### Accessibility corrections (required)

- Never overlay stipple texture behind body text or table data — it must stay confined to decorative zones, portraits, and edges, or reading speed and contrast both suffer.
- Verify `--color-text-muted` (#5e594c) against `--color-bg` (#f7f5ef) with 当前工程的对应校验; muted ink tones on cream paper can dip below AA at small sizes.
- The near-monochrome ink palette means `--color-accent` (#a1361c) is the only non-text hue — don't rely on it alone to convey state; pair with icon/label changes.



### Do

- ✅ Vary dot size/density (`--stipple-fine` vs `--stipple-coarse`) to imply light and shadow, the way engraving does.
- ✅ Keep grounds paper-toned (`--color-bg`) so the dotwork reads as printed ink.
- ✅ Reserve `--color-accent` for a single editorial highlight — a byline, a call-out, a link.

### Don't

- ❌ Don't apply stipple texture across large text blocks or tables.
- ❌ Don't introduce a second saturated hue — the style lives on near-monochrome plus one accent.
- ❌ Don't use hard flat fills where a dot gradient would read more authentically hand-engraved.

### Don't confuse this with…

*Commonly confused neighbors:* halftone, engraving.
