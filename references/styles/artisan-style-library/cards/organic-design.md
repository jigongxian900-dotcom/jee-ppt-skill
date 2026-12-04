# Organic / Biomorphic

Slug：`organic-design`｜分类：极简、编辑与有机｜上游年代：2018–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/organic-design.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Flowing curves and asymmetric blobs
- Soft natural palettes
- Fluid, hand-tuned layouts
- Wave dividers, rounded everything

- 英文别名：biomorphic, nature-inspired
- 上游所列来源：Reaction to rigid grids; nature-derived forms.
- 上游参考例：Wellness/beauty brand sites; many 2020s landing pages.（识别线索，不表示已实看或获资产授权）
- 易混风格：[blobmorphism](blobmorphism.md)、[solarpunk](solarpunk.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f6f1e7",
    "surface": "#ffffff",
    "surface-strong": "#eee6d6",
    "border": "#dccdb0",
    "text": "#2f3b2a",
    "text-muted": "#5c6b53",
    "primary": "#6f8f4e",
    "accent": "#d98b5f",
    "clay": "#e7c9a9"
  },
  "radius": {
    "sm": "16px",
    "md": "28px",
    "lg": "44px",
    "pill": "999px",
    "blob": "60% 40% 55% 45% / 45% 55% 40% 60%"
  },
  "shadow": {
    "sm": "0 2px 8px rgba(47, 59, 42, 0.08)",
    "md": "0 8px 24px rgba(47, 59, 42, 0.12)",
    "lg": "0 20px 48px rgba(47, 59, 42, 0.16)"
  },
  "font": {
    "sans": "'Quicksand', 'Nunito', system-ui, sans-serif",
    "display": "'Fraunces', Georgia, serif",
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
    "standard": "cubic-bezier(0.34, 1.2, 0.4, 1)"
  },
  "extra": {
    "wave-divider": "url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 200 20' preserveAspectRatio='none'%3E%3Cpath d='M0 10 Q 25 0 50 10 T 100 10 T 150 10 T 200 10 V20 H0 Z' fill='%23f6f1e7'/%3E%3C/svg%3E\")"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Every rectangle gets softened into an asymmetric blob: `border-radius: var(--radius-blob)` (four unequal corner pairs, not a uniform round) on hero art and feature cards, paired with a wave-shaped SVG divider between sections instead of a hard horizontal line. Section transitions curve instead of cut, and clay/terracotta accents sit against warm off-white paper — nothing in the layout should read as a straight-edged box.



### Defining traits

- Flowing curves and asymmetric blobs
- Soft natural palettes
- Fluid, hand-tuned layouts
- Wave dividers, rounded everything

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Asymmetric blob radii on cards can clip corner content (icons, close buttons) — keep interactive targets in the card's rectangular safe zone, not near the extreme curve points.
- The bouncy overshoot easing (`cubic-bezier(0.34, 1.2, 0.4, 1)`) reads as playful but must respect `prefers-reduced-motion` — swap to a linear fade for users who opt out.
- `--color-text-muted` (#5c6b53) on `--color-bg` (#f6f1e7) is a low-contrast pairing at small sizes — reserve it for captions ≥14px and verify with the contrast tool.



### Do

- ✅ Vary the blob radius formula slightly between cards so nothing looks stamped from one template.
- ✅ Use the wave divider (or a blob mask) at every hard section boundary, not just the hero.
- ✅ Keep body copy on flat `--color-surface`, saving the curved edges for containers, not text blocks.

### Don't

- ❌ Apply `--radius-blob` uniformly to every element — a fully rounded UI reads as generic "rounded," not organic.
- ❌ Mix in hard 90° corners on primary containers; it breaks the natural-forms illusion instantly.
- ❌ Overload the palette with saturated color — the style depends on soft, desaturated naturals plus one clay accent.

### Don't confuse this with…

*Commonly confused neighbors:* blobmorphism, solarpunk.
