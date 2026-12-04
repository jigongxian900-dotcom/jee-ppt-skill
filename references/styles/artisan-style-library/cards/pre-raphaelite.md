# Pre-Raphaelite

Slug：`pre-raphaelite`｜分类：历史平面设计｜上游年代：1848–1880s

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/pre-raphaelite.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Deep saturated jewel-tone palette (emerald, crimson, gold), built up like glazed paint
- Dense, specific botanical motifs framing content, not repeating as flat pattern
- Flowing organic linework (hair, vines, drapery) softening hard edges; medieval-romantic, painterly mood

- 英文别名：Pre-Raphaelite Brotherhood style, PRB aesthetic
- 上游所列来源：England, the Pre-Raphaelite Brotherhood (Rossetti, Millais, Holman Hunt, Burne-Jones) — a rejection of academic painting in favor of jewel-toned color, medieval-romantic subjects, and minute botanical detail.
- 上游参考例：Rossetti's Proserpine and Beata Beatrix; Millais's Ophelia; Burne-Jones's The Golden Stairs.（识别线索，不表示已实看或获资产授权）
- 易混风格：[art-nouveau](art-nouveau.md)、[arts-and-crafts](arts-and-crafts.md)、[victorian](victorian.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#1a0f14",
    "surface": "#2a151c",
    "surface-2": "#3d1f28",
    "text": "#f3e6d8",
    "text-muted": "#cbb8a8",
    "primary": "#8c1f3f",
    "accent": "#1f6b4a",
    "gold": "#c9a227",
    "ivory": "#fff6e8"
  },
  "radius": {
    "sm": "2px",
    "md": "8px",
    "lg": "20px",
    "pill": "999px"
  },
  "shadow": {
    "glaze": "0 1px 0 rgba(255,246,232,0.08) inset, 0 14px 34px rgba(0,0,0,0.5)",
    "gilt": "0 0 0 1px #c9a227, 0 10px 26px rgba(140,31,63,0.3)"
  },
  "blur": {
    "soft": "4px"
  },
  "font": {
    "sans": "EB Garamond, Cormorant Garamond, serif",
    "display": "Cormorant Garamond, EB Garamond, serif",
    "mono": "ui-monospace, monospace"
  },
  "text": {
    "xs": ".75rem",
    "sm": ".875rem",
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
    "standard": "cubic-bezier(.3,.6,.3,1)"
  },
  "extra": {
    "gold-glaze": "radial-gradient(circle at 30% 0%, rgba(201,162,39,0.16), transparent 55%)",
    "vine-border": "linear-gradient(180deg, #1f6b4a 0 8%, transparent 8% 92%, #1f6b4a 92% 100%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Deep saturated jewel tones (emerald, crimson, gold) built up like glazed oil paint, with a dense tangle of botanical motifs (ivy, roses, lilies) painted along edges and framing figures rather than repeating as flat pattern — the flowers are *specific and observed*, not stylized ornament. Flowing, wavy hair-like linework connects and softens hard edges, and a warm gold glaze sits over everything like varnish, giving surfaces a lit-from-within richness.



### Defining traits

- Deep saturated jewel-tone palette: emerald, crimson, gold, painted rather than flat
- Dense, specific botanical motifs framing content, not repeating as flat pattern
- Flowing organic linework (hair, vines, drapery) softening hard edges
- Medieval-romantic, painterly and figurative mood — never geometric or graphic

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Body text `--color-text` (#f3e6d8) on `--color-bg` (#1a0f14): approximate contrast is roughly 13.5:1 — passes WCAG AA and AAA comfortably.
- Gold `--color-gold` (#c9a227) as small text on the dark background clears only ~6.3:1 against `--color-bg` but drops closer to AA-minimum on `--color-surface-2` (#3d1f28, ~4.9:1) — reserve gold text for headings/labels ≥18px or verify per surface with the contrast script.
- Botanical corner flourishes and vine borders are decorative illustration; never let them overlap body text — keep a clear text-safe zone.
- Keep focus rings a solid, saturated emerald or ivory at 2px+ with offset; the gold glaze wash is too soft/low-contrast to double as a focus indicator.



### Do

- ✅ Treat botanical motifs as specific illustrated elements (a particular ivy leaf, a particular rose), framing content at the edges — not a repeating wallpaper pattern.
- ✅ Build color up like glazed paint — layer a soft `--gold-glaze` over flat jewel tones rather than using flat fills alone.
- ✅ Let linework flow — curved, organic dividers and borders over straight geometric rules wherever the layout allows it.

### Don't

- ❌ Turn the botanical motifs into a repeating tiled pattern — that's arts-and-crafts's (Morris-pattern) territory, not this style's.
- ❌ Use art-nouveau's continuous whiplash structural curves as the organizing grid — Pre-Raphaelite is painterly/figurative, curves are incidental (hair, vines), not the layout's backbone.
- ❌ Flatten the palette into poster-flat color blocks — the jewel tones need to read as painted/glazed, with visible depth.

### Don't confuse this with…

*Commonly confused neighbors:* art-nouveau, arts-and-crafts, victorian.
