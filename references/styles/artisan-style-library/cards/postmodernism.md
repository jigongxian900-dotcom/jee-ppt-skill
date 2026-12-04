# Postmodern Graphic Design

Slug：`postmodernism`｜分类：历史平面设计｜上游年代：1970s–1990s

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/postmodernism.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Rejects rigid grid and objectivity
- Layering, collage, historical pastiche, irony
- Mixed type, texture, decoration
- Expressive and subjective

- 英文别名：postmodern design
- 上游所列来源：Reaction to Modernism (Wolfgang Weingart, April Greiman, David Carson).
- 上游参考例：Emigre magazine; MTV identity; Cranbrook work.（识别线索，不表示已实看或获资产授权）
- 易混风格：[memphis-design](memphis-design.md)、[swiss-punk](swiss-punk.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#efe9df",
    "surface": "#ffffff",
    "surface-strong": "#fff2b8",
    "border": "#17171a",
    "text": "#17171a",
    "text-muted": "#514f52",
    "primary": "#e0247a",
    "accent": "#2b6df0",
    "clash": "#ffce00"
  },
  "radius": {
    "sm": "0px",
    "md": "2px",
    "lg": "999px 4px 999px 4px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "3px 3px 0 var(--color-primary)",
    "md": "6px 6px 0 var(--color-accent)",
    "lg": "9px 9px 0 var(--color-clash)"
  },
  "font": {
    "sans": "'Helvetica Neue', Arial, sans-serif",
    "display": "Georgia, 'Times New Roman', serif",
    "mono": "'Courier New', ui-monospace, monospace"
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
    "standard": "cubic-bezier(0.68, -0.55, 0.27, 1.55)"
  },
  "extra": {
    "collage-tilt": "-1.2deg",
    "overprint-texture": "repeating-linear-gradient(45deg, rgba(23,23,26,0.04) 0 2px, transparent 2px 6px)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A layered "collage" offset shadow — a flat solid-color block sitting behind the surface, not a soft blur — combined with a slight rotation, so every element looks physically stacked and slightly askew, like paste-up boards from a Weingart or Carson layout. The shadow color deliberately clashes with the surface (pink under white, blue under pink) rather than matching a neutral gray, and the rotation direction alternates so nothing lines up on a tidy grid.



### Defining traits

- Rejects rigid grid and objectivity
- Layering, collage, historical pastiche, irony
- Mixed type, texture, decoration
- Expressive and subjective

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Mixed type families and rotation must never touch running body copy — keep paragraphs in `--font-sans` at 0deg rotation; reserve `--collage-tilt` and font-mixing for headlines, cards, and badges only.
- The bouncy overshoot easing (`--ease-standard`) should be disabled entirely under `prefers-reduced-motion: reduce` — replace with an instant or linear transition, since overshoot motion is one of the more nausea-inducing patterns for vestibular-sensitive users.
- Solid-color offset shadows (`--shadow-sm/md/lg`) don't dim contrast the way blurred shadows do, but verify the shadow color itself never touches text directly — it's a background decoration, not a text-contrast surface.



### Do

- ✅ Mix at least two clashing type families (serif headline, mono body/label) deliberately, not accidentally.
- ✅ Use flat solid-color offset shadows everywhere instead of blurred neutral shadows.
- ✅ Rotate decorative surfaces (cards, badges) by small, varied amounts so nothing aligns too neatly.

### Don't

- ❌ Rotate or mix fonts inside body paragraphs — irony belongs in headlines and chrome, not reading text.
- ❌ Let the bouncy easing run under reduced-motion preference.
- ❌ Use a single "safe" neutral gray shadow — the clashing color is the whole point.

### Don't confuse this with…

*Commonly confused neighbors:* memphis-design, swiss-punk. vs Memphis: Memphis is a product/pattern language (squiggles, confetti, laminate) from Milan in the 1980s; postmodern graphic design is specifically print/typography-driven (Weingart, Carson) and layers real content rather than applying decorative pattern. vs swiss-punk: swiss-punk deliberately vandalizes the International Typographic Style's grid from within; postmodernism here is broader — it also embraces historical pastiche and irony, not just grid-breaking.
