# Vectordelia

Slug：`vectordelia`｜分类：复古未来主义｜上游年代：2004–2010

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/vectordelia.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Swooping vector swirls and 'wirebirds'
- Glossy gradients, floral flourishes
- Bright saturated color
- Adobe Illustrator flourish era

- 英文别名：Web 2.0 vectors, swirl graphics
- 上游所列来源：Mid-2000s vector-art trend (part of Frutiger family).
- 上游参考例：Mid-2000s tech ads; Windows Vista promo art.（识别线索，不表示已实看或获资产授权）
- 易混风格：[frutiger-aero](frutiger-aero.md)、[y2k-futurism](y2k-futurism.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#eaf6ff",
    "surface": "#ffffff",
    "surface-strong": "#f2fbff",
    "text": "#0b2545",
    "text-muted": "#45607e",
    "primary": "#0ea5e9",
    "accent": "#ec4899",
    "lime": "#a3e635",
    "violet": "#8b5cf6"
  },
  "radius": {
    "sm": "8px",
    "md": "14px",
    "lg": "22px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 8px rgba(14, 165, 233, 0.18)",
    "md": "0 6px 20px rgba(14, 165, 233, 0.24)",
    "lg": "0 12px 36px rgba(14, 165, 233, 0.28)",
    "inset-hi": "inset 0 1px 0 rgba(255, 255, 255, 0.8)"
  },
  "font": {
    "sans": "'Myriad Pro', 'Segoe UI', -apple-system, sans-serif",
    "display": "'Trebuchet MS', 'Segoe UI', sans-serif",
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
    "standard": "cubic-bezier(0.34, 1.56, 0.64, 1)",
    "entrance": "cubic-bezier(0, 0, 0, 1)",
    "exit": "cubic-bezier(0.3, 0, 1, 1)",
    "swirl-gradient": "linear-gradient(120deg, #0369a1 0%, #0e7490 30%, #6d28d9 65%, #be185d 100%)",
    "gloss-sheen": "linear-gradient(180deg, rgba(255,255,255,0.75) 0%, rgba(255,255,255,0.12) 35%, rgba(255,255,255,0) 60%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A glossy swooping "wirebird" swirl: a saturated blue-to-violet-to-magenta ribbon rendered in flat vector shapes, capped with a bright glass highlight band raked across its top edge like it was drawn in Illustrator with a gradient mesh and a soft-light layer. Every raised surface gets its own miniature swirl-and-sheen treatment, never just a flat fill.



### Defining traits

- Swooping vector swirls and 'wirebirds'
- Glossy gradients, floral flourishes
- Bright saturated color
- Adobe Illustrator flourish era

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- The swirl gradient is saturated and shifts hue across its length — never place body text directly over it; keep body copy on flat `--color-surface` with `--color-text`.
- Gloss-sheen overlays reduce effective contrast at the top of a surface; verify text placed near the sheen band still clears contrast with 当前工程的对应校验.
- Keep `--color-lime` and `--color-accent` for small accents/badges only — both fail on light backgrounds at body-text size.



### Do

- ✅ Let the swirl gradient bleed off a card corner rather than boxing it in.
- ✅ Keep the base canvas light and airy (`--color-bg`) so the saturated swirls pop.
- ✅ Rake the gloss-sheen highlight consistently top-to-bottom on every glossy surface.

### Don't

- ❌ Put body copy directly on the swirl gradient.
- ❌ Use flat, hard-edged shapes with no gloss — that reads as flat design, not this era.
- ❌ Darken the base background — this style is bright, airy, and optimistic, not moody.

### Don't confuse this with…

*Commonly confused neighbors:* frutiger-aero, y2k-futurism.

vs frutiger-aero: frutiger-aero is glassy/wet/nature-lit surfaces; vectordelia is flat vector swirls with gloss, no realistic glass or water. vs y2k-futurism: y2k-futurism leans chrome/metallic and bubble-UI; vectordelia stays in flat saturated vector illustration.
