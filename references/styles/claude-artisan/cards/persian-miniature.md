# Persian Miniature

Slug：`persian-miniature`｜分类：历史平面设计｜上游年代：13th–17th century

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/persian-miniature.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Dense, intricate detail across flattened, multi-perspective compositions
- Jewel-toned mineral pigments: lapis blue, vermillion, gold leaf
- Ornamental floral (islimi) borders framing every panel
- Fine, precise linework and delicate figure rendering

- 英文别名：Persianate manuscript painting, Timurid/Safavid miniature, Islamic manuscript illustration
- 上游所列来源：Persianate manuscript painting tradition across Timurid, Safavid, and Mughal courts.
- 上游参考例：Shahnameh manuscript illustrations; Behzad's court scenes.（识别线索，不表示已实看或获资产授权）
- 易混风格：[byzantine-mosaic](byzantine-mosaic.md)、[art-nouveau](art-nouveau.md)、[maximalism](maximalism.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f6ecd2",
    "surface": "#fbf5e4",
    "surface-2": "#ecdcb0",
    "text": "#2a1a3d",
    "text-muted": "#5c4a70",
    "primary": "#1c398e",
    "accent": "#a61b29",
    "gold-leaf": "#c9972c",
    "turquoise": "#2f7d6b"
  },
  "radius": {
    "sm": "4px",
    "md": "10px",
    "lg": "20px",
    "pill": "999px"
  },
  "shadow": {
    "shadow-gilt-frame": "0 0 0 3px #c9972c, 0 4px 14px rgba(42,26,61,0.25)",
    "shadow-panel": "0 2px 10px rgba(42,26,61,0.18)"
  },
  "blur": {},
  "font": {
    "sans": "'Cormorant Garamond', 'Scheherazade New', serif",
    "display": "'Scheherazade New', 'Cormorant Garamond', serif",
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
    "standard": "cubic-bezier(0.4, 0.0, 0.2, 1)"
  },
  "extra": {
    "islimi-border": "repeating-linear-gradient(90deg, #c9972c 0 3px, transparent 3px 14px)",
    "lapis-vermillion-wash": "linear-gradient(135deg, rgba(28,57,142,0.08), rgba(166,27,41,0.08))"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Every panel of content sits inside an ornamental islimi floral border — a fine repeating vine-and-blossom rule in gold leaf — that frames a composition rendered with no single vanishing point: gardens, courtyards, and figures are stacked and tilted so everything stays legible at once. Fine linework carries the detail; color is applied as flat jewel-toned washes of lapis blue, vermillion, and turquoise, with gold leaf used sparingly as the connective, framing material rather than a fill.



### Defining traits

- Dense, intricate detail across flattened, multi-perspective compositions
- Jewel-toned mineral pigments: lapis blue, vermillion, gold leaf
- Ornamental floral (islimi) borders framing every panel
- Fine, precise linework and delicate figure rendering

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- `--color-text` (#2a1a3d, deep plum-black ink) on `--color-bg` (#f6ecd2, parchment) — verify with 当前工程的对应校验; comfortably clears AA (well above 8:1).
- Lapis-blue (#1c398e) button fills need cream/parchment label text, not the muted plum-purple `--color-text-muted`, to stay legible.
- The dense islimi border pattern must stay confined to margins/frames — never run it directly under body text at full opacity, or legibility drops.
- Keep focus rings a solid, high-contrast color (gold-leaf or lapis) distinct from the decorative gilt-frame shadow used on hover.



### Do

- ✅ Frame every panel with the islimi border or gilt-frame shadow — the ornamental border is structural, not optional trim.
- ✅ Keep color application flat and jewel-toned (lapis, vermillion, turquoise) rather than photographic or gradient-shaded.
- ✅ Use gold sparingly as connective tissue (borders, hairlines, rules), not as a large fill.

### Don't

- ❌ Use a single-point perspective grid — the whole point is flattened, simultaneous multi-perspective composition.
- ❌ Cover full backgrounds in shimmering gold — that reads as byzantine-mosaic, not persian miniature's parchment-and-border language.
- ❌ Simplify the border to a plain solid rule — the ornamental repeating floral motif is the signature, not a generic frame.

### Don't confuse this with…

*Commonly confused neighbors:* byzantine-mosaic, art-nouveau, maximalism.
