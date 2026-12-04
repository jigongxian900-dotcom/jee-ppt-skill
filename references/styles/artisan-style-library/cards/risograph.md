# Risograph

Slug：`risograph`｜分类：纹理、材料与渲染｜上游年代：1980s stencil printing → 2010s revival

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/risograph.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Limited bright spot-ink palette (fluoro pink, blue)
- Visible misregistration and grain
- Overprint multiply blends
- Handmade, imperfect, zine-like

- 英文别名：riso, riso print
- 上游所列来源：Riso Kagaku duplicator; indie print revival.
- 上游参考例：Indie zines; risograph art prints; event posters.（识别线索，不表示已实看或获资产授权）
- 易混风格：[halftone](halftone.md)、[duotone](duotone.md)、[wpa-poster](wpa-poster.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f3ecde",
    "surface": "#f3ecde",
    "text": "#1a1a1a",
    "text-muted": "#444444",
    "primary": "#ff5b45",
    "accent": "#0078bf",
    "yellow": "#ffd200",
    "green": "#00a95c",
    "pink": "#ff48b0"
  },
  "radius": {
    "sm": "0px",
    "md": "2px",
    "lg": "4px",
    "pill": "999px"
  },
  "shadow": {
    "none": "none"
  },
  "blur": {},
  "font": {
    "sans": "'Space Grotesk', 'Archivo', system-ui, sans-serif",
    "display": "'Archivo Black', sans-serif",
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
    "standard": "linear"
  },
  "extra": {
    "grain": "url('data:image/svg+xml;...noise')",
    "halftone": "radial-gradient(#ff5b45 30%, transparent 31%) 0 0 / 6px 6px",
    "multiply": "multiply"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Limited bright spot-ink palette (fluoro pink, blue) with visible misregistration, grain, and overprint multiply blends. Handmade, imperfect, zine-like.



### Defining traits

- Limited bright spot-ink palette (fluoro pink, blue)
- Visible misregistration and grain
- Overprint multiply blends
- Handmade, imperfect, zine-like

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Fluoro inks on light stock can be low-contrast — darken or overprint for text and verify.
- Grain/noise must not reduce text legibility; keep type on cleaner areas.
- Multiply overprints change effective color — check the resulting contrast.



### Do

- ✅ Limit to 2–3 spot inks; embrace overprint multiply.
- ✅ Add deliberate misregistration and grain.
- ✅ Use the paper-stock color as a real background.

### Don't

- ❌ Use smooth full-color gradients.
- ❌ Make it pixel-perfect (defeats the charm).
- ❌ Set small text in fluoro ink on white.

### Don't confuse this with…

*Commonly confused neighbors:* halftone, duotone, wpa-poster.

vs halftone: halftone is the dot technique; riso is the whole spot-ink print process (grain + misregistration + overprint). vs duotone: duotone maps a photo to two colors smoothly; riso is textured/imperfect print.
