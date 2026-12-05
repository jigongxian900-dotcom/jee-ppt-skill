# Art Deco

Slug：`art-deco`｜分类：历史平面设计｜上游年代：1920s–1930s

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/art-deco.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Symmetry, geometric and stepped (ziggurat) forms
- Luxurious gold/black/jewel tones
- Sunburst, chevron, zigzag motifs
- Elegant high-contrast display type

- 英文别名：Deco, Style Moderne
- 上游所列来源：Paris 1925 Exposition Internationale des Arts Décoratifs.
- 上游参考例：Chrysler Building; The Great Gatsby posters; Cassandre travel posters.（识别线索，不表示已实看或获资产授权）
- 易混风格：[art-nouveau](art-nouveau.md)、[streamline-moderne](streamline-moderne.md)、[bauhaus](bauhaus.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#0e0e12",
    "surface": "#16161d",
    "text": "#f5e9c8",
    "text-muted": "#b8a878",
    "primary": "#c8a253",
    "accent": "#1f7a6d",
    "gold": "#c8a253",
    "black": "#0e0e12",
    "cream": "#f5e9c8"
  },
  "radius": {
    "sm": "0px",
    "md": "2px",
    "lg": "4px",
    "pill": "0px"
  },
  "shadow": {
    "gold": "0 0 0 1px #c8a253, 0 8px 24px rgba(0,0,0,0.5)"
  },
  "blur": {},
  "font": {
    "sans": "'Poiret One', 'Century Gothic', sans-serif",
    "display": "'Cinzel', 'Poiret One', serif",
    "mono": "ui-monospace, monospace"
  },
  "text": {
    "xs": "0.75rem",
    "sm": "0.9rem",
    "base": "1rem",
    "lg": "1.3rem",
    "xl": "1.8rem",
    "2xl": "2.6rem",
    "3xl": "3.8rem",
    "4xl": "5.4rem",
    "5xl": "7.6rem"
  },
  "space": {
    "1": "8px",
    "2": "16px",
    "3": "24px",
    "4": "32px",
    "6": "48px",
    "8": "64px",
    "12": "96px",
    "16": "128px"
  },
  "ease": {
    "standard": "cubic-bezier(0.4, 0, 0.2, 1)"
  },
  "extra": {
    "chevron": "#c8a253",
    "sunburst": "repeating-conic-gradient(#c8a253 0deg 4deg, transparent 4deg 8deg)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Symmetry + geometric stepped (ziggurat) forms, luxurious gold-on-black/jewel tones, sunburst/chevron/zigzag motifs, and elegant high-contrast display type. Opulent and architectural.



### Defining traits

- Symmetry, geometric and stepped (ziggurat) forms
- Luxurious gold/black/jewel tones
- Sunburst, chevron, zigzag motifs
- Elegant high-contrast display type

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Gold-on-black can be low-contrast — use cream/`--color-cream` for body text, gold for accents.
- Elegant thin type must still meet minimum sizes; don't go too light/small.
- Keep decorative sunbursts from sitting behind text.



### Do

- ✅ Use symmetry and vertical emphasis.
- ✅ Reserve gold for accents/frames, cream for reading text.
- ✅ Employ chevron/sunburst/stepped motifs structurally.

### Don't

- ❌ Use organic curves (that's Art Nouveau).
- ❌ Overuse gold until text drowns.
- ❌ Mix in casual/rounded modern components.

### Don't confuse this with…

*Commonly confused neighbors:* art-nouveau, streamline-moderne, bauhaus.

vs Art Nouveau: Deco is geometric/symmetric/machine-age; Nouveau is organic/curvy/botanical. vs Streamline Moderne: Streamline is the curvier, aerodynamic late-Deco offshoot.
