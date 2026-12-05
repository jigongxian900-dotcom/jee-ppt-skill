# De Stijl / Neoplasticism

Slug：`de-stijl`｜分类：历史平面设计｜上游年代：1917–1931

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/de-stijl.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Only horizontals and verticals; thick black rules
- Primary colors + white/gray/black
- Asymmetric rectangular compositions
- Pure abstraction, universal harmony

- 英文别名：Neoplasticism, Mondrian style
- 上游所列来源：Netherlands (Theo van Doesburg, Piet Mondrian).
- 上游参考例：Mondrian 'Composition' paintings; Rietveld Schröder House.（识别线索，不表示已实看或获资产授权）
- 易混风格：[bauhaus](bauhaus.md)、[constructivism](constructivism.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f7f7f2",
    "surface": "#ffffff",
    "text": "#0d0d0d",
    "text-muted": "#333333",
    "primary": "#d40000",
    "accent": "#0000c8",
    "yellow": "#ffd500",
    "black": "#0d0d0d"
  },
  "radius": {
    "sm": "0px",
    "md": "0px",
    "lg": "0px",
    "pill": "0px"
  },
  "shadow": {
    "none": "none"
  },
  "blur": {},
  "font": {
    "sans": "'Futura', 'Century Gothic', 'Poppins', sans-serif",
    "display": "'Archivo Black', 'Futura', sans-serif",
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
    "standard": "linear"
  },
  "extra": {
    "rule": "6px solid #0d0d0d",
    "primaries": "#d40000 #ffd500 #0000c8"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Only horizontals and verticals with thick black rules, primary colors + white/gray/black, asymmetric rectangular compositions. Pure geometric abstraction.



### Defining traits

- Only horizontals and verticals; thick black rules
- Primary colors + white/gray/black
- Asymmetric rectangular compositions
- Pure abstraction, universal harmony

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Primary yellow/red blocks are fills — keep text black on white for contrast.
- Don't rely on color-block position alone for meaning.
- Keep the thick rules from crowding small text.



### Do

- ✅ Use only straight horizontal/vertical black rules.
- ✅ Compose asymmetrically with rectangles.
- ✅ Limit color to red/yellow/blue + neutrals.

### Don't

- ❌ Use any diagonal or curve.
- ❌ Add more than the primary triad.
- ❌ Round any corner.

### Don't confuse this with…

*Commonly confused neighbors:* bauhaus, constructivism.

vs Bauhaus: De Stijl forbids diagonals/circles; Bauhaus embraces them. vs Mondrian 'clones': keep asymmetry and unequal block sizes, not a uniform grid.
