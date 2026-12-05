# Fairycore

Slug：`fairycore`｜分类：亚文化与情绪｜上游年代：2020–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/fairycore.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Ethereal pastels, wings, flowers, glow
- Enchanted-forest whimsy
- Sparkle and soft light
- Dreamy, magical, delicate

- 英文别名：faeriecore
- 上游所列来源：Whimsical fairy-tale nature aesthetic.
- 上游参考例：Fairycore Pinterest/TikTok.（识别线索，不表示已实看或获资产授权）
- 易混风格：[cottagecore](cottagecore.md)、[angelcore](angelcore.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#fdf3f8",
    "bg-gradient-a": "#f6e3f5",
    "bg-gradient-b": "#e3f0e6",
    "surface": "#fffdfb",
    "surface-strong": "#fbeaf3",
    "border": "#e7bfd9",
    "text": "#4a2b45",
    "text-muted": "#7a5573",
    "primary": "#c9679a",
    "accent": "#8fb98a",
    "glow": "#fff3c4"
  },
  "radius": {
    "sm": "10px",
    "md": "18px",
    "lg": "28px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 8px rgba(201,103,154,0.16)",
    "md": "0 8px 24px rgba(201,103,154,0.20)",
    "lg": "0 16px 40px rgba(201,103,154,0.24)",
    "glow": "0 0 24px rgba(255,243,196,0.55)"
  },
  "font": {
    "sans": "'Quicksand', 'Nunito', system-ui, sans-serif",
    "display": "'Cormorant Garamond', 'Parisienne', 'Georgia', serif",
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
    "entrance": "cubic-bezier(0, 0, 0, 1)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A dual-tone pink-to-mint gradient backdrop (`--bg-gradient-a` to `--bg-gradient-b`) with a warm gold glow (`--color-glow: #fff3c4`) pooling at the edges of key surfaces like captured sunlight, paired with an elegant serif/script display font for headlines against a soft rounded sans body. Every elevated surface gets both a rose-tinted shadow and, on hero moments, a `--shadow-glow` halo.



### Defining traits

- Ethereal pastels, wings, flowers, glow
- Enchanted-forest whimsy
- Sparkle and soft light
- Dreamy, magical, delicate

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Script/serif `--font-display` (Parisienne/Cormorant) is decorative and low-legibility at small sizes — restrict it to display headings ≥ `--text-2xl`, never body copy or form labels.
- The pastel gradient background can reduce contrast for `--color-text-muted` — verify it against both `--color-bg-gradient-a` and `--color-bg-gradient-b` endpoints with 当前工程的对应校验, not just the flat `--color-bg`.
- Glow effects must not be the sole focus indicator — pair `--shadow-glow` with a solid, high-contrast outline for keyboard focus.



### Do

- ✅ Use the pink-to-mint gradient as an ambient backdrop, not on top of readable content.
- ✅ Let the gold glow feel like a single light source, not evenly distributed everywhere.
- ✅ Reserve `--font-display` script styling for hero headlines and short labels only.

### Don't

- ❌ Put dense text directly on the gradient without a solid card surface underneath.
- ❌ Use hard, neutral gray shadows — every shadow here should carry a warm rose tint.
- ❌ Overuse the glow on more than one or two elements per screen; it should feel rare and magical.

### Don't confuse this with…

*Commonly confused neighbors:* cottagecore, angelcore.
