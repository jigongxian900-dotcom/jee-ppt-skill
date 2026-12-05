# Constructivism

Slug：`constructivism`｜分类：历史平面设计｜上游年代：1915–1930s

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/constructivism.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Bold diagonals and dynamic asymmetry
- Red, black, cream; heavy sans/slab type
- Photomontage, geometric shapes as propaganda
- Industrial, purposeful, revolutionary

- 英文别名：Russian Constructivism, Soviet design
- 上游所列来源：Russia/USSR (Alexander Rodchenko, El Lissitzky, Stenberg brothers).
- 上游参考例：Rodchenko posters; El Lissitzky 'Beat the Whites with the Red Wedge'.（识别线索，不表示已实看或获资产授权）
- 易混风格：[suprematism](suprematism.md)、[bauhaus](bauhaus.md)、[futurism-italian](futurism-italian.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f0ece1",
    "surface": "#ffffff",
    "text": "#141414",
    "text-muted": "#3a3a3a",
    "primary": "#d7261e",
    "accent": "#141414",
    "cream": "#f0ece1"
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
    "sans": "'Alternate Gothic', 'Oswald', 'Anton', sans-serif",
    "display": "'Anton', 'Oswald', sans-serif",
    "mono": "ui-monospace, monospace"
  },
  "text": {
    "xs": "0.75rem",
    "sm": "0.9rem",
    "base": "1rem",
    "lg": "1.3rem",
    "xl": "1.9rem",
    "2xl": "2.8rem",
    "3xl": "4rem",
    "4xl": "5.6rem",
    "5xl": "8rem"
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
    "diagonal": "-15deg",
    "red-black": "#d7261e #141414"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Bold diagonals and dynamic asymmetry, red/black/cream, heavy sans/slab type, photomontage and geometric shapes as propaganda. Industrial and purposeful.



### Defining traits

- Bold diagonals and dynamic asymmetry
- Red, black, cream; heavy sans/slab type
- Photomontage, geometric shapes as propaganda
- Industrial, purposeful, revolutionary

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Red-on-black is risky — put text on cream or use red as a shape, not small text.
- Diagonal type harms readability; keep body text horizontal.
- Maintain reading order despite dynamic layout.



### Do

- ✅ Use strong diagonals and asymmetric tension.
- ✅ Limit to red/black/cream with heavy type.
- ✅ Employ photomontage and geometric wedges.

### Don't

- ❌ Center or make it static/symmetric.
- ❌ Add soft/rounded/pastel elements.
- ❌ Set body copy on a diagonal.

### Don't confuse this with…

*Commonly confused neighbors:* suprematism, bauhaus, futurism-italian.

vs Suprematism: Suprematism floats pure abstract shapes for feeling; Constructivism is utilitarian/propagandistic with type + montage. vs Bauhaus: Bauhaus is calmer/primary-triad; Constructivism is red/black and diagonal.
