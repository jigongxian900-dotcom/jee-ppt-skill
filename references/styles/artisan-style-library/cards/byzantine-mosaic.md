# Byzantine Mosaic

Slug：`byzantine-mosaic`｜分类：历史平面设计｜上游年代：4th–15th century

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/byzantine-mosaic.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Gold-ground tesserae backgrounds with luminous, shimmering fields
- Jewel-toned glass tile colors: deep sapphire, emerald, ruby
- Rigid, frontal, hieratic figures with almond eyes
- Geometric tessellated borders framing every panel

- 英文别名：Byzantine art, gold-ground mosaic, tesserae mosaic
- 上游所列来源：Eastern Roman (Byzantine) Empire; sacred mosaic decoration of churches from Ravenna to Constantinople.
- 上游参考例：San Vitale mosaics, Ravenna; Hagia Sophia apse mosaics.（识别线索，不表示已实看或获资产授权）
- 易混风格：[persian-miniature](persian-miniature.md)、[art-nouveau](art-nouveau.md)、[maximalism](maximalism.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#0d1b3d",
    "surface": "#142a5c",
    "surface-2": "#1c3a7a",
    "text": "#f5e6b8",
    "text-muted": "#c9b57a",
    "primary": "#d4af37",
    "accent": "#7a1f3d",
    "emerald-tile": "#1f6b4a",
    "gold-ground": "#caa036"
  },
  "radius": {
    "sm": "2px",
    "md": "4px",
    "lg": "8px",
    "pill": "999px"
  },
  "shadow": {
    "shadow-gold-glow": "0 0 20px rgba(212,175,55,0.40), 0 8px 20px rgba(0,0,0,0.45)",
    "shadow-tile": "0 2px 0 rgba(0,0,0,0.35)"
  },
  "blur": {},
  "font": {
    "sans": "'Cormorant Garamond', 'EB Garamond', serif",
    "display": "'Cinzel', 'Cormorant Garamond', serif",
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
    "standard": "cubic-bezier(0.3, 0, 0.2, 1)"
  },
  "extra": {
    "tesserae-gradient": "linear-gradient(135deg, #caa036 0%, #d4af37 20%, #b8860b 40%, #d4af37 60%, #caa036 80%, #b8860b 100%)",
    "tile-grid": "repeating-linear-gradient(45deg, rgba(0,0,0,0.12) 0 2px, transparent 2px 8px)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Small glass tesserae, each catching light at a slightly different angle, build up jewel-toned fields of sapphire, emerald, and ruby that sit inside — or beside — a luminous gold ground rendered as a shimmering diagonal gradient sweep, never a flat fill. Figures and content blocks stay rigid and frontal, bounded by tight geometric tessellated borders (a repeating diagonal tile pattern), giving every surface the sacred, iconic weight of a wall meant to be seen from a distance in candlelight.



### Defining traits

- Gold-ground tesserae backgrounds with luminous, shimmering fields
- Jewel-toned glass tile colors: deep sapphire, emerald, ruby
- Rigid, frontal, hieratic figures with almond eyes
- Geometric tessellated borders framing every panel

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- `--color-text` (#f5e6b8, warm gold-white) on `--color-bg` (#0d1b3d, deep sapphire) — verify with 当前工程的对应校验; this pairing is comfortably above AA (well over 7:1).
- The gold-on-gold gradient button needs a deep navy or near-black label color, not the light `--color-text` value, or contrast collapses against the bright gold fill.
- `--color-text-muted` (#c9b57a) on `--color-surface-2` (#1c3a7a) should be checked directly — muted gold on mid-blue is the tightest pairing in this palette.
- Keep the tessellated tile-grid texture purely decorative behind text, never layered as a busy pattern directly under body copy at full opacity.



### Do

- ✅ Keep the ground luminous gold via a diagonal shimmer gradient, never a flat solid gold fill.
- ✅ Bound every panel in the tessellated tile-grid border — it's the connective tissue of the style.
- ✅ Reserve jewel tones (sapphire, emerald, ruby) for large fields; use gold as the connective frame and accent.

### Don't

- ❌ Round corners generously — mosaics are geometric and tessellated, not soft; keep radii small.
- ❌ Blur or feather edges — every tile edge is crisp, unlike lunarpunk's soft glow language.
- ❌ Overload the palette with pastels or neon — jewel tones and gold only, nothing candy-colored.

### Don't confuse this with…

*Commonly confused neighbors:* persian-miniature, art-nouveau, maximalism.
