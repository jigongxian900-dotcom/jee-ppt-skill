# Neumorphism

Slug：`neumorphism`｜分类：拟物与触感｜上游年代：2019–2021

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/neumorphism.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Extruded shapes that look pressed from the background (same base color)
- Dual light+dark shadow pair creates soft embossing
- Very low contrast, monochromatic surfaces
- Inset shadow toggles for 'pressed' state

- 英文别名：soft UI, neo-skeuomorphism, new skeuomorphism
- 上游所列来源：Named after Alexander Plyuto's 2019 Dribbble concept; 'neumorphism' coined by Michał Malewicz.
- 上游参考例：Alexander Plyuto's Skeuomorph 2.0 Dribbble concept; many fintech dashboard concepts.（识别线索，不表示已实看或获资产授权）
- 易混风格：[skeuomorphism](skeuomorphism.md)、[claymorphism](claymorphism.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#e0e5ec",
    "surface": "#e0e5ec",
    "text": "#4b5563",
    "text-muted": "#8a94a6",
    "primary": "#6d5dfc",
    "accent": "#4d80e4",
    "light": "#ffffff",
    "dark": "#a3b1c6"
  },
  "radius": {
    "sm": "12px",
    "md": "20px",
    "lg": "32px",
    "pill": "999px"
  },
  "shadow": {
    "raised": "8px 8px 16px #a3b1c6, -8px -8px 16px #ffffff",
    "raised-sm": "4px 4px 8px #a3b1c6, -4px -4px 8px #ffffff",
    "pressed": "inset 6px 6px 12px #a3b1c6, inset -6px -6px 12px #ffffff",
    "pressed-sm": "inset 3px 3px 6px #a3b1c6, inset -3px -3px 6px #ffffff"
  },
  "blur": {},
  "font": {
    "sans": "'Poppins', system-ui, sans-serif",
    "display": "'Poppins', system-ui, sans-serif",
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
    "standard": "cubic-bezier(0.4, 0, 0.2, 1)"
  },
  "extra": {
    "bg-tint-light": "#ffffff",
    "bg-tint-dark": "#a3b1c6"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Same-color extrusion: shapes look pressed from the background using a paired light+dark shadow (light top-left, dark bottom-right). 'Pressed' state swaps the outer shadow for an inset. Every element shares the exact background color.



### Defining traits

- Extruded shapes that look pressed from the background (same base color)
- Dual light+dark shadow pair creates soft embossing
- Very low contrast, monochromatic surfaces
- Inset shadow toggles for 'pressed' state

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- This style fights contrast by design — the default muted text can pass (~5.5:1) but soft shadows carry ZERO contrast, so every state change must also change color or an icon, never emboss alone.
- Add a 1px inset border under `@media (prefers-contrast: more)` so controls have a visible edge.
- Focus must be a solid colored outline; never signal focus with a shadow tweak.



### Do

- ✅ Keep it monochromatic and low-contrast between surfaces.
- ✅ Reserve neumorphism for a few controls; pair with clear color accents.
- ✅ Use inset for inputs, raised for actions — consistently.

### Don't

- ❌ Use it for dense data or long forms — it becomes unreadable.
- ❌ Rely on the emboss alone to show state or focus.
- ❌ Put it on a pure white or pure black bg — the dual shadow needs a mid-tone.

### Don't confuse this with…

*Commonly confused neighbors:* skeuomorphism, claymorphism.

vs claymorphism: neumorphism is subtle, same-color, low-contrast emboss; claymorphism is puffy, colorful, high-radius with a strong outer drop shadow. vs skeuomorphism: skeuo mimics real materials/textures, neumorphism is abstract monochrome plastic.
