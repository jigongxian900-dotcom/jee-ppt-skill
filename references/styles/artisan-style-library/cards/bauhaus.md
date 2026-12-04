# Bauhaus

Slug：`bauhaus`｜分类：历史平面设计｜上游年代：1919–1933

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/bauhaus.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Form follows function; geometric primitives (circle, square, triangle)
- Primary red/yellow/blue plus black & white
- Sans-serif geometric type (Futura lineage)
- Asymmetric balance, no ornament

- 英文别名：Bauhaus style
- 上游所列来源：German Bauhaus school (Walter Gropius, Weimar/Dessau).
- 上游参考例：Herbert Bayer's Universal typeface; Bauhaus exhibition posters.（识别线索，不表示已实看或获资产授权）
- 易混风格：[de-stijl](de-stijl.md)、[constructivism](constructivism.md)、[swiss-design](swiss-design.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f4f1ea",
    "surface": "#ffffff",
    "text": "#1a1a1a",
    "text-muted": "#4d4d4d",
    "primary": "#e63946",
    "accent": "#f4a300",
    "blue": "#1d4ed8",
    "black": "#1a1a1a"
  },
  "radius": {
    "sm": "0px",
    "md": "0px",
    "lg": "0px",
    "circle": "999px"
  },
  "shadow": {
    "none": "none"
  },
  "blur": {},
  "font": {
    "sans": "'Futura', 'Century Gothic', 'Poppins', sans-serif",
    "display": "'Futura', 'Josefin Sans', sans-serif",
    "mono": "ui-monospace, monospace"
  },
  "text": {
    "xs": "0.75rem",
    "sm": "0.9rem",
    "base": "1rem",
    "lg": "1.25rem",
    "xl": "1.75rem",
    "2xl": "2.5rem",
    "3xl": "3.5rem",
    "4xl": "5rem",
    "5xl": "7rem"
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
    "primary-triad": "#e63946 #f4a300 #1d4ed8"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Form follows function via geometric primitives (circle, square, triangle) in the primary triad (red/yellow/blue) + black/white, geometric sans type, asymmetric balance, zero ornament.



### Defining traits

- Form follows function; geometric primitives (circle, square, triangle)
- Primary red/yellow/blue plus black & white
- Sans-serif geometric type (Futura lineage)
- Asymmetric balance, no ornament

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- 本地适配纠偏：按实际前景、背景、透明度和文字角色计算对比度；原色体系不代表任意组合均可作正文。当前红色 #e63946 对白底约 4.17:1、黄色 #f4a300 约 2.08:1，不能直接作为普通正文的通过依据。黄色优先作填充，必要时用深色正文承载信息。
- Don't rely on shape-as-meaning alone; label things.
- Keep the geometric type legible at body sizes.



### Do

- ✅ Use the primary triad + black/white, nothing muddy.
- ✅ Compose asymmetrically but in balance.
- ✅ Let circle/square/triangle be structural, not stickers.

### Don't

- ❌ Add gradients, textures, or extra colors.
- ❌ Center everything symmetrically.
- ❌ Use geometric shapes as random decoration without function.

### Don't confuse this with…

*Commonly confused neighbors:* de-stijl, constructivism, swiss-design.

vs De Stijl: De Stijl uses ONLY horizontals/verticals with thick black rules; Bauhaus allows diagonals, circles, triangles. vs Swiss: Bauhaus is more colorful/geometric-shape-driven; Swiss is grid+type.
