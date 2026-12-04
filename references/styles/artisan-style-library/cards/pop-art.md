# Pop Art

Slug：`pop-art`｜分类：历史平面设计｜上游年代：1950s–1960s

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/pop-art.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Bright saturated primary colors, bold outlines
- Ben-Day dots / halftone comic texture
- Repetition and mass-media imagery
- Speech bubbles, exclamatory type

- 英文别名：comic style, Warhol style
- 上游所列来源：UK/US (Andy Warhol, Roy Lichtenstein, Eduardo Paolozzi).
- 上游参考例：Lichtenstein 'Whaam!'; Warhol Campbell's Soup.（识别线索，不表示已实看或获资产授权）
- 易混风格：[op-art](op-art.md)、[memphis-design](memphis-design.md)、[comic](comic.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#fff8e7",
    "surface": "#ffffff",
    "text": "#111111",
    "text-muted": "#333333",
    "primary": "#ff2d95",
    "accent": "#00b3ff",
    "yellow": "#ffe000",
    "red": "#ff1e1e",
    "black": "#111111"
  },
  "radius": {
    "sm": "0px",
    "md": "8px",
    "lg": "16px",
    "pill": "999px"
  },
  "shadow": {
    "hard": "5px 5px 0 #111111"
  },
  "blur": {},
  "font": {
    "sans": "'Bangers', 'Archivo Black', sans-serif",
    "display": "'Bangers', 'Anton', sans-serif",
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
    "standard": "steps(2, end)"
  },
  "extra": {
    "benday": "radial-gradient(#ff2d95 30%, transparent 31%) 0 0 / 12px 12px",
    "outline": "3px solid #111111"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Bright saturated primaries with bold black outlines, Ben-Day/halftone dot texture, repetition, and comic devices (speech bubbles, 'WHAM!' lettering). Mass-media energy.



### Defining traits

- Bright saturated primary colors, bold outlines
- Ben-Day dots / halftone comic texture
- Repetition and mass-media imagery
- Speech bubbles, exclamatory type

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Halftone patterns behind text kill contrast — keep text on flat fills.
- Bright complementaries can vibrate; separate with black outlines.
- Don't put meaning only in comic decoration.



### Do

- ✅ Use bold black outlines everywhere.
- ✅ Apply Ben-Day dots as texture patches.
- ✅ Lean into repetition and bright primaries.

### Don't

- ❌ Set body text over dot patterns.
- ❌ Use muted/pastel colors.
- ❌ Drop the black outlines.

### Don't confuse this with…

*Commonly confused neighbors:* op-art, memphis-design, comic.

vs Memphis: Pop Art quotes mass media (comics/dots); Memphis is abstract 80s pattern. vs halftone (texture): halftone is the dot technique alone; Pop Art is the whole comic language.
