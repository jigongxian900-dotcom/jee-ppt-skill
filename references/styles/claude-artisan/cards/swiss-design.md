# Swiss / International Typographic Style

Slug：`swiss-design`｜分类：历史平面设计｜上游年代：1950s–1960s

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/swiss-design.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Mathematical grid systems and rigorous alignment
- Helvetica/Akzidenz-Grotesk, flush-left ragged-right
- Objective, neutral, hierarchy via size/weight
- Generous whitespace, photography over illustration

- 英文别名：International Style, Swiss Style, grid design
- 上游所列来源：Switzerland (Josef Müller-Brockmann, Armin Hofmann); Basel & Zurich schools.
- 上游参考例：Müller-Brockmann concert posters; Helvetica.（识别线索，不表示已实看或获资产授权）
- 易混风格：[bauhaus](bauhaus.md)、[minimalism](minimalism.md)、[flat-design](flat-design.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#ffffff",
    "surface": "#ffffff",
    "surface-2": "#f2f2f2",
    "text": "#111111",
    "text-muted": "#555555",
    "primary": "#e2001a",
    "accent": "#000000",
    "grid": "#d9d9d9"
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
    "sans": "'Helvetica Neue', 'Akzidenz-Grotesk', Arial, sans-serif",
    "display": "'Helvetica Neue', Arial, sans-serif",
    "mono": "ui-monospace, monospace"
  },
  "text": {
    "xs": "0.75rem",
    "sm": "0.875rem",
    "base": "1rem",
    "lg": "1.333rem",
    "xl": "1.777rem",
    "2xl": "2.369rem",
    "3xl": "3.157rem",
    "4xl": "4.209rem",
    "5xl": "5.61rem"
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
    "baseline": "8px",
    "columns": "12"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A mathematical grid with rigorous alignment, Helvetica/Akzidenz-Grotesk set flush-left ragged-right, objective hierarchy through size/weight, and generous whitespace. Photography over illustration.



### Defining traits

- Mathematical grid systems and rigorous alignment
- Helvetica/Akzidenz-Grotesk, flush-left ragged-right
- Objective, neutral, hierarchy via size/weight
- Generous whitespace, photography over illustration

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- High contrast is inherent (black on white) — keep it; avoid trendy gray-on-gray.
- Strong hierarchy aids screen readers if it maps to real heading levels.
- Don't sacrifice min font sizes for 'purity' — keep body ≥16px.



### Do

- ✅ Design the grid first; align everything to it.
- ✅ Use one grotesque typeface in a few weights.
- ✅ Let whitespace and scale create hierarchy.

### Don't

- ❌ Center everything — Swiss is flush-left and asymmetric.
- ❌ Add decorative flourishes or shadows.
- ❌ Break the grid without intent.

### Don't confuse this with…

*Commonly confused neighbors:* bauhaus, minimalism, flat-design.

vs minimalism: Swiss is a *grid/typographic system* (can be dense and colorful within the grid); minimalism is about *how few* elements. vs Bauhaus: Bauhaus adds primary-color geometric shapes; Swiss is more purely typographic.
