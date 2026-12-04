# That Girl / Clean Girl

Slug：`that-girl`｜分类：亚文化与情绪｜上游年代：2021–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/that-girl.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Airy neutrals: beige, white, sage
- Minimal, clean, aspirational-wellness
- Soft serif + clean sans
- Matcha, journaling, gym, 'wellness'

- 英文别名：clean girl, cleanfluencer
- 上游所列来源：Wellness/productivity lifestyle aesthetic.
- 上游参考例：'That Girl' TikTok routines.（识别线索，不表示已实看或获资产授权）
- 易混风格：[minimalism](minimalism.md)、[light-academia](light-academia.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f7f3ec",
    "surface": "#ffffff",
    "surface-strong": "#f0ebe1",
    "border": "#e4dcc9",
    "text": "#4a4238",
    "text-muted": "#8a7f6d",
    "primary": "#9caf88",
    "accent": "#c99f7a"
  },
  "radius": {
    "sm": "10px",
    "md": "16px",
    "lg": "24px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 2px rgba(74,66,56,0.05)",
    "md": "0 8px 24px rgba(74,66,56,0.08)",
    "lg": "0 16px 40px rgba(74,66,56,0.10)"
  },
  "font": {
    "sans": "'Inter', 'Helvetica Neue', system-ui, sans-serif",
    "display": "'Fraunces', 'Georgia', serif",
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
    "standard": "cubic-bezier(0.2, 0, 0, 1)",
    "air-wash": "linear-gradient(180deg, #fbf9f4 0%, #f7f3ec 100%)",
    "sage-ring": "0 0 0 3px rgba(156,175,136,0.18)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

The air wash: every large surface sits on a barely-there vertical gradient (`--air-wash`, cream fading to beige) instead of a flat fill, like morning light in a clean apartment, and focus states glow with a soft sage halo (`--sage-ring`) instead of a hard outline. Radii run generous (`--radius-lg: 24px`) so every shape feels soft and unhurried; a warm serif (Fraunces) headline sits over clean sans body copy the way a handwritten journal entry sits over a printed planner page.



### Defining traits

- Airy neutrals: beige, white, sage
- Minimal, clean, aspirational-wellness
- Soft serif + clean sans
- Matcha, journaling, gym, 'wellness'

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- `--color-primary` (#9caf88, sage) on `--color-surface`/`--color-bg` often fails AA for text — use it for fills with dark text or as an accent/ring only, and verify any sage-on-cream text pairing with 当前工程的对应校验.
- `--sage-ring` alone (18% opacity) may not meet the 3:1 non-text contrast requirement for focus indicators — pair it with a solid border color shift, not glow alone.
- Keep the air-wash gradient subtle enough that body text placed directly on it (not on a card) still passes contrast at both ends of the gradient.



### Do

- ✅ Use the air-wash gradient on large background surfaces, not on small text-bearing chips.
- ✅ Keep the sage-ring focus treatment consistent across every focusable element.
- ✅ Reserve the serif display font for headlines; body copy stays in the clean sans for that "productive" clarity.

### Don't

- ❌ Add saturated brand colors — anything beyond sage/terracotta/cream breaks the wellness-neutral read.
- ❌ Use sharp corners or hard shadows — this style has no brutalist or techwear edges.
- ❌ Clutter the layout — "clean girl" fails if the composition looks busy.

### Don't confuse this with…

*Commonly confused neighbors:* minimalism, light-academia.
