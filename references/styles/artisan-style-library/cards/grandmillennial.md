# Grandmillennial

Slug：`grandmillennial`｜分类：亚文化与情绪｜上游年代：2019–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/grandmillennial.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Chintz florals, ruffles, needlepoint
- Scalloped edges, toile, warm traditional
- Ornate but cozy
- Nostalgic maximal comfort

- 英文别名：granny chic, grandmacore
- 上游所列来源：Millennial embrace of 'grandma' decor.
- 上游参考例：Grandmillennial interiors (House Beautiful).（识别线索，不表示已实看或获资产授权）
- 易混风格：[cottagecore](cottagecore.md)、[victorian](victorian.md)、[maximalism](maximalism.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#faf3e8",
    "surface": "#fffaf1",
    "surface-strong": "#f5e6d3",
    "border": "#d8b892",
    "text": "#3f2e22",
    "text-muted": "#6f5a45",
    "primary": "#b3435a",
    "accent": "#4f7a5c",
    "gold": "#c8933f"
  },
  "radius": {
    "sm": "8px",
    "md": "16px",
    "lg": "28px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 6px rgba(63,46,34,0.12)",
    "md": "0 8px 18px rgba(63,46,34,0.16)",
    "lg": "0 16px 34px rgba(63,46,34,0.2)"
  },
  "font": {
    "sans": "'Libre Franklin', 'Century Gothic', sans-serif",
    "display": "'Playfair Display', 'Cormorant Garamond', serif",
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
    "standard": "cubic-bezier(0.4, 0, 0.2, 1)",
    "scallop-edge": "radial-gradient(circle at 10px 0, transparent 9px, var(--color-surface) 9.5px) 0 0/20px 12px repeat-x"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A scalloped edge cut into every card, header, and section divider (built from a repeating radial-gradient mask) paired with chintz-warm cream surfaces, a needlepoint-red primary, and a serif display face standing in for embroidered lettering. The scallop is the tell — it turns a flat rectangle into a doily.



### Defining traits

- Chintz florals, ruffles, needlepoint
- Scalloped edges, toile, warm traditional
- Ornate but cozy
- Nostalgic maximal comfort

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- The cream-on-cream palette (`--color-bg` vs `--color-surface`) is low-contrast by design — verify body text always sits on `--color-text` over `--color-surface`, never over decorative florals or `--color-surface-strong` tints without a contrast check.
- Scallop pseudo-elements must be `aria-hidden` and non-interactive — they are decoration, not content boundaries.
- Keep the serif display font (`--font-display`) to headings only; long-form body copy in a decorative serif hurts readability at small sizes.



### Do

- ✅ Reserve the scallop edge for card/section boundaries — repeat it consistently, not just on the hero.
- ✅ Pair the red primary with the sage accent sparingly, like piping on a cushion.
- ✅ Keep body copy in `--font-sans` for legibility; save `--font-display` for headings and labels.

### Don't

- ❌ Scallop every single element (buttons, badges, inputs) — it turns cozy into cluttered.
- ❌ Use pure white or pure black — this palette is warm cream and ink-brown throughout.
- ❌ Mix in cold, saturated neons — the whole point is warm, faded-textile harmony.

### Don't confuse this with…

*Commonly confused neighbors:* cottagecore, victorian, maximalism.
