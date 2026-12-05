# Talavera

Slug：`talavera`｜分类：亚文化与情绪｜上游年代：16th century-present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/talavera.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Bold cobalt blue and white base with vivid multicolor floral/geometric motifs
- Glossy, glazed-tile surface sheen
- Thick, confident hand-painted outlines and cheerful maximalist ornament edge-to-edge

- 英文别名：Talavera poblana, Mexican majolica, tin-glazed ceramic
- 上游所列来源：Hand-painted, tin-glazed (majolica-style) ceramic tradition centered in Puebla, Mexico, blending Spanish-Moorish ceramic technique with Indigenous Mexican craft under a protected Denominación de Origen.
- 上游参考例：Puebla's Talavera-tiled church façades and courtyards; Uriarte Talavera workshop pieces; hand-painted Talavera tableware.（识别线索，不表示已实看或获资产授权）
- 易混风格：[terrazzo](terrazzo.md)、[maximalism](maximalism.md)、`folk-art`（上游别名，先在目录消歧）

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f5f2ea",
    "surface": "#ffffff",
    "surface-2": "#e7edf2",
    "text": "#0b2f52",
    "text-muted": "#3d5a75",
    "primary": "#0b2f52",
    "accent": "#d94f2b",
    "yellow": "#f2b705",
    "green": "#3f7d4c"
  },
  "radius": {
    "sm": "8px",
    "md": "16px",
    "lg": "28px",
    "pill": "999px"
  },
  "shadow": {
    "glaze": "0 12px 28px rgba(11,47,82,0.16), inset 0 1px 0 rgba(255,255,255,0.6)",
    "glaze-sm": "0 4px 12px rgba(11,47,82,0.14)"
  },
  "blur": {
    "none": "0px"
  },
  "font": {
    "sans": "'Fraunces', 'Playfair Display', system-ui, serif",
    "display": "'Playfair Display', 'Fraunces', serif",
    "mono": "ui-monospace, monospace"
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
    "standard": "cubic-bezier(0.34, 1.2, 0.4, 1)"
  },
  "extra": {
    "glaze-sheen": "linear-gradient(135deg, rgba(255,255,255,0.55) 0%, transparent 35%)",
    "tile-border": "repeating-linear-gradient(90deg, #0b2f52 0 4px, #f2b705 4px 8px, #d94f2b 8px 12px, #3f7d4c 12px 16px)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A bold cobalt-blue-and-white base carries vivid multicolor floral and geometric motifs painted with thick, confident outlines, then sealed under a glossy tin glaze that catches the light. Ornament is cheerful and maximalist, repeated edge-to-edge across the whole surface — there is no bare, undecorated field.



### Defining traits

- Bold cobalt blue and white base with vivid multicolor floral/geometric motifs
- Glossy, glazed-tile surface sheen
- Thick, confident hand-painted outlines around every motif
- Cheerful maximalist ornament repeated edge-to-edge, no empty fields

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Deep cobalt text (`--color-text: #0b2f52`) on the warm off-white ground (`--color-bg: #f5f2ea`) measures roughly 12.2:1 — verify every pairing with 当前工程的对应校验, and re-check `--color-text-muted` on `--color-surface-2` (~6.4:1) if either value shifts.
- White text on the marigold `--color-yellow` fails AA — never set body or label text in yellow-on-white or white-on-yellow; reserve yellow for small badge/accent fills paired with a dark border and dark text.
- Keep the glossy `--glaze-sheen` overlay subtle and decorative only; never let it wash out text sitting on the same surface.
- Maintain a visible, high-contrast focus ring (accent orange or cobalt) — the busy maximalist ornament can otherwise camouflage a default browser outline.



### Do

- ✅ Treat Talavera with genuine craft respect: reference real Puebla motifs (florals, pomegranates, sunbursts), not generic "Mexican pattern" clichés.
- ✅ Keep the cobalt-and-white base dominant, with the other colors (marigold, terracotta, green) as accents on top of it.
- ✅ Fill the surface — Talavera ornament is maximalist and edge-to-edge, not sparse.

### Don't

- ❌ Thin out the outlines into delicate line art — Talavera outlines are thick and confident.
- ❌ Use a matte or flat finish — the glossy glaze sheen is part of the material identity.
- ❌ Treat the palette as generic "fiesta colors" — stay rooted in the cobalt/white/marigold/terracotta/green majolica register.

### Don't confuse this with…

*Commonly confused neighbors:* terrazzo, maximalism, folk-art.
