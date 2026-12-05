# Tiki / Tropical

Slug：`tiki-tropical`｜分类：亚文化与情绪｜上游年代：1930s–1960s revival

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/tiki-tropical.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Bamboo, palms, hibiscus, tiki masks
- Sunset oranges, teal, wood tones
- Exotica lounge vibe
- Escapist, kitschy, warm

- 英文别名：tropical, exotica, tiki bar
- 上游所列来源：Mid-century Polynesian pop fantasy.
- 上游参考例：Tiki bars; Trader Vic's; exotica album covers.（识别线索，不表示已实看或获资产授权）
- 易混风格：[mid-century-modern](mid-century-modern.md)、[googie](googie.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f2d9a8",
    "surface": "#f8e6c4",
    "surface-strong": "#eccb92",
    "border": "#a9631f",
    "text": "#2e1a0f",
    "text-muted": "#6b4526",
    "primary": "#e0631f",
    "accent": "#1f7a6c",
    "hibiscus": "#d92b52"
  },
  "radius": {
    "sm": "6px",
    "md": "12px",
    "lg": "20px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 6px rgba(46,26,15,0.18)",
    "md": "0 6px 18px rgba(46,26,15,0.24)",
    "lg": "0 14px 36px rgba(46,26,15,0.30)"
  },
  "font": {
    "sans": "'Poppins', 'Futura', system-ui, sans-serif",
    "display": "'Bungee', 'Baloo 2', cursive",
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
    "bamboo-stripe": "repeating-linear-gradient(90deg, #a9631f 0 6px, #7a4515 6px 8px, #c17a30 8px 14px)",
    "sunset-fade": "linear-gradient(180deg, #e0631f 0%, #d92b52 60%, #7a1f4a 100%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A bamboo-stripe border (`--bamboo-stripe`, a repeating linear-gradient of wood tones) framing every card, plus a sunset gradient (`--sunset-fade`, orange → hibiscus pink → deep plum) as the hero background. Every raised surface reads as "carved from bamboo, lit by sunset," never flat.



### Defining traits

- Bamboo, palms, hibiscus, tiki masks
- Sunset oranges, teal, wood tones
- Exotica lounge vibe
- Escapist, kitschy, warm

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- The warm tan-on-tan palette (`--color-bg` vs `--color-surface-strong`) needs contrast verification for body text — default to `--color-text` (near-black brown) on `--color-surface`.
- `--sunset-fade` gradients behind text must be checked at their darkest stop (deep plum) as well as their lightest (orange) — pick a single text color that passes both.
- Keep `--font-display` (Bungee/Baloo) to short headings and buttons only; it becomes illegible at body-copy sizes.



### Do

- ✅ Use the bamboo-stripe border consistently as the "frame" motif across cards, inputs, and nav.
- ✅ Let the sunset gradient do the heavy lifting on hero/header surfaces only — not every panel.
- ✅ Keep body text on solid `--color-surface`, reserving gradients for decorative bands.

### Don't

- ❌ Overuse the display cursive font for paragraphs — it's a headline/button typeface only.
- ❌ Clash teal accent and hibiscus pink in the same small component — pick one per surface.
- ❌ Flatten the bamboo border into a plain solid line — the repeating stripe is the signature.

### Don't confuse this with…

*Commonly confused neighbors:* mid-century-modern, googie.
