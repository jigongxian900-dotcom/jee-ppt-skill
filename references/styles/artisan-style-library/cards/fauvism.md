# Fauvism

Slug：`fauvism`｜分类：历史平面设计｜上游年代：1904–1908

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/fauvism.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Wild, non-naturalistic, highly saturated clashing color
- Bold flat unmixed color fields applied straight from the tube
- Expressive, loose, brush-like edges and borders
- High-energy arbitrary palette: hot orange, cobalt, viridian, magenta

- 英文别名：Les Fauves, wild beasts style
- 上游所列来源：Paris (Henri Matisse, Andre Derain, Maurice de Vlaminck); named after a critic called the painters 'les fauves' (wild beasts).
- 上游参考例：Matisse 'Woman with a Hat' (1905); Derain's Collioure harbor paintings.（识别线索，不表示已实看或获资产授权）
- 易混风格：[pop-art](pop-art.md)、[psychedelic](psychedelic.md)、[memphis-design](memphis-design.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#fff8ee",
    "surface": "#ffffff",
    "surface-2": "#ffe9d1",
    "text": "#1a1a1a",
    "text-muted": "#5c4a3a",
    "primary": "#ff5e1a",
    "accent": "#1c3fab",
    "viridian": "#00a878",
    "magenta": "#d6146b"
  },
  "radius": {
    "sm": "4px",
    "md": "12px",
    "lg": "24px",
    "pill": "999px"
  },
  "shadow": {
    "bold": "6px 6px 0 #1c3fab",
    "bold-sm": "3px 3px 0 #d6146b"
  },
  "blur": {},
  "font": {
    "sans": "'Fraunces', 'Georgia', serif",
    "display": "'Fraunces', 'Playfair Display', serif",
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
    "standard": "cubic-bezier(0.34, 1.56, 0.64, 1)"
  },
  "extra": {
    "brushstroke-border": "3px solid #1a1a1a",
    "clash-gradient": "linear-gradient(105deg, #ff5e1a 0%, #d6146b 45%, #1c3fab 100%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Color used arbitrarily, not descriptively: a face can be green, a sky can be orange, a shadow can be magenta — whatever makes the composition vibrate. Paint sits flat and unmixed straight from the tube, bounded by loose, visibly hand-drawn (not ruled) edges. Nothing is toned down to feel "correct"; the palette clashes on purpose and stays high-energy throughout.



### Defining traits

- Wild, non-naturalistic, highly saturated clashing color
- Bold flat unmixed color fields applied straight from the tube
- Expressive, loose, brush-like edges and borders
- High-energy arbitrary palette: hot orange, cobalt, viridian, magenta

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Saturated color-on-color routinely fails AA — `--color-primary` (#ff5e1a) only reaches AA text contrast with **dark** text (#1a1a1a), not white; verify every fill/text pairing with 当前工程的对应校验 before shipping.
- Never rely on hue alone to convey state (e.g. "green means success") — Fauvism's arbitrary color use means hue carries no semantic meaning by default; pair with icons/text.
- Keep the thick black border on interactive elements — it doubles as a strong, visible boundary for low-vision users, not just a stylistic flourish.
- Keep focus rings a distinct, high-contrast color (e.g. viridian) that doesn't blend into the surrounding clash palette.



### Do

- ✅ Let color be arbitrary and expressive — a card doesn't need a "correct" color to justify its hue.
- ✅ Keep every fill flat and unmixed; no gradients on primary shapes (gradients are reserved for the rare `--clash-gradient` accent).
- ✅ Use the thick black border/brushstroke edge to unify otherwise-clashing colors.

### Don't

- ❌ Soften the palette toward pastels "for taste" — that defeats the wild, saturated point of the style.
- ❌ Add halftone dots or comic outlines — that's pop-art's vocabulary, not Fauvism's loose brush edge.
- ❌ Use smooth gradients or soft shadows throughout — Fauvism is flat color and hard offset shadows, not blended tones.

### Don't confuse this with…

*Commonly confused neighbors:* pop-art, psychedelic, memphis-design.
