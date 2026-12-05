# Claymorphism

Slug：`claymorphism`｜分类：拟物与触感｜上游年代：2021–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/claymorphism.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Puffy, inflated 3D shapes like modeling clay
- Large border-radius on everything
- Double inner shadow (light top-left, colored bottom-right) plus soft outer drop shadow
- Pastel, candy-like palettes

- 英文别名：clay UI, 3D clay, puffy UI
- 上游所列来源：Coined by Michał Malewicz (Hype4) in 2021.
- 上游参考例：Hype4 claymorphism generator; many 2022 illustration-heavy landing pages.（识别线索，不表示已实看或获资产授权）
- 易混风格：[neumorphism](neumorphism.md)、[corporate-memphis](corporate-memphis.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#eef1ff",
    "surface": "#ffffff",
    "surface-2": "#f2eaff",
    "text": "#3a2e5c",
    "text-muted": "#7c6f9e",
    "primary": "#7c5cff",
    "accent": "#ff8fab",
    "secondary": "#5ce1e6"
  },
  "radius": {
    "sm": "18px",
    "md": "28px",
    "lg": "40px",
    "pill": "999px"
  },
  "shadow": {
    "clay": "35px 35px 68px rgba(124,92,255,0.20), inset -8px -8px 16px rgba(124,92,255,0.16), inset 8px 8px 20px rgba(255,255,255,0.90)",
    "clay-sm": "16px 16px 30px rgba(124,92,255,0.18), inset -4px -4px 10px rgba(124,92,255,0.14), inset 6px 6px 14px rgba(255,255,255,0.90)"
  },
  "blur": {},
  "font": {
    "sans": "'Nunito', 'Baloo 2', system-ui, sans-serif",
    "display": "'Baloo 2', 'Nunito', system-ui, sans-serif",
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
    "clay-inner-light": "inset 8px 8px 20px rgba(255,255,255,0.9)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Puffy, inflated shapes like modeling clay: big border-radius + a double INNER shadow (light top-left, colored bottom-right) + a soft outer drop shadow. Candy pastel palette. One recipe, everywhere.



### Defining traits

- Puffy, inflated 3D shapes like modeling clay
- Large border-radius on everything
- Double inner shadow (light top-left, colored bottom-right) plus soft outer drop shadow
- Pastel, candy-like palettes

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Pastel-on-pastel and white-on-bright-pastel routinely fail AA — darken text or fills and verify with 当前工程的对应校验.
- The overshoot/bounce motion should be reduced under `prefers-reduced-motion`.
- Keep focus rings solid and offset — the soft shadows don't indicate focus.



### Do

- ✅ Commit to big radius and pastels wholeheartedly.
- ✅ Use bouncy (overshoot) easing for the playful feel.
- ✅ Keep the light source consistent (top-left) across all clay.

### Don't

- ❌ Mix tiny radii with clay — it breaks the 'inflated' illusion.
- ❌ Use for serious/enterprise/data-dense UI.
- ❌ Let white text sit on a light pastel fill.

### Don't confuse this with…

*Commonly confused neighbors:* neumorphism, corporate-memphis.
