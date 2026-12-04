# Holographic / Iridescent

Slug：`holographic`｜分类：纹理、材料与渲染｜上游年代：2017–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/holographic.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Rainbow gradient that shifts by angle
- Oil-slick / soap-bubble iridescence
- Metallic foil sheen on dark or white
- Futuristic, dreamy, premium

- 英文别名：iridescent, foil, holo
- 上游所列来源：Holographic foil / oil-slick trend.
- 上游参考例：Holographic packaging; iridescent brand identities.（识别线索，不表示已实看或获资产授权）
- 易混风格：[chrome-metal](chrome-metal.md)、[mesh-gradient](mesh-gradient.md)、[vaporwave](vaporwave.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#0b0b12",
    "surface": "rgba(255,255,255,0.08)",
    "text": "#ffffff",
    "text-muted": "#c7c7d9",
    "primary": "#a0f0ff",
    "accent": "#ff9ff3",
    "cyan": "#7cf9ff",
    "pink": "#ff9ff3",
    "lime": "#c8ff8f"
  },
  "radius": {
    "sm": "10px",
    "md": "18px",
    "lg": "28px",
    "pill": "999px"
  },
  "shadow": {
    "iri": "0 8px 30px rgba(160,240,255,0.35)"
  },
  "blur": {
    "backdrop": "8px"
  },
  "font": {
    "sans": "'Space Grotesk', system-ui, sans-serif",
    "display": "'Space Grotesk', sans-serif",
    "mono": "'Space Mono', monospace"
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
    "standard": "cubic-bezier(0.4, 0, 0.2, 1)"
  },
  "extra": {
    "holo": "linear-gradient(115deg, #ff9ff3, #a0f0ff, #c8ff8f, #ff9ff3)",
    "foil": "conic-gradient(from 0deg, #ff9ff3, #a0f0ff, #c8ff8f, #ffd28f, #ff9ff3)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A rainbow gradient that shifts by angle — oil-slick/soap-bubble iridescence or metallic foil sheen — on dark or white. Futuristic, dreamy, premium.



### Defining traits

- Rainbow gradient that shifts by angle
- Oil-slick / soap-bubble iridescence
- Metallic foil sheen on dark or white
- Futuristic, dreamy, premium

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Never put body text in a holo gradient — contrast is unpredictable; use it for accents/edges and keep text solid.
- Provide a static fallback if you animate the shimmer (reduced-motion).
- Verify text over any iridescent patch.



### Do

- ✅ Use holo for edges, accents, and hero moments.
- ✅ Pair with a dark or clean neutral base.
- ✅ Keep functional text on solid color.

### Don't

- ❌ Fill large text areas with the gradient.
- ❌ Animate constantly without reduced-motion.
- ❌ Overuse until it looks like a car wrap.

### Don't confuse this with…

*Commonly confused neighbors:* chrome-metal, mesh-gradient, vaporwave.

vs chrome/liquid-metal: chrome is reflective metal (silver, environment reflections); holographic is rainbow iridescence. vs mesh gradient: mesh is smooth multi-hue blend without the angle-shift foil quality.
