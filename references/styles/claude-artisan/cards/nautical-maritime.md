# Nautical / Maritime

Slug：`nautical-maritime`｜分类：亚文化与情绪｜上游年代：1850s-present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/nautical-maritime.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Navy and white stripe fields as the primary pattern language
- Rope-texture borders and brass/rope-tan accent color
- Anchor and signal-flag iconography with crisp deck-of-a-ship precision

- 英文别名：yacht club style, sailing aesthetic, naval design
- 上游所列来源：Visual language of sailing and coastal life: naval uniform stripes, signal-flag systems, rope craft, and brass ship fittings, later adopted by New England yacht clubs and coastal resort branding.
- 上游参考例：International maritime signal flags; brass ship instruments and portholes; New England yacht club burgees and uniforms.（识别线索，不表示已实看或获资产授权）
- 易混风格：[tiki-tropical](tiki-tropical.md)、[americana-diner](americana-diner.md)、[old-west-saloon](old-west-saloon.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f4f6f8",
    "surface": "#ffffff",
    "surface-2": "#e4e9ee",
    "text": "#0b1f38",
    "text-muted": "#51667e",
    "primary": "#0b1f38",
    "accent": "#b3391f",
    "brass": "#b8873a",
    "rope-tan": "#d9c49a"
  },
  "radius": {
    "sm": "2px",
    "md": "6px",
    "lg": "12px",
    "pill": "999px"
  },
  "shadow": {
    "deck": "0 8px 20px rgba(11,31,56,0.14)",
    "deck-sm": "0 3px 10px rgba(11,31,56,0.12)"
  },
  "blur": {
    "none": "0px"
  },
  "font": {
    "sans": "'Inter', 'Helvetica Neue', system-ui, sans-serif",
    "display": "'Oswald', 'Helvetica Neue', sans-serif",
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
    "standard": "cubic-bezier(0.2, 0, 0.1, 1)"
  },
  "extra": {
    "stripe-field": "repeating-linear-gradient(90deg, #0b1f38 0 14px, #ffffff 14px 28px)",
    "rope-border": "repeating-linear-gradient(135deg, #b8873a 0 3px, #d9c49a 3px 6px)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Crisp navy-and-white stripe fields anchor every composition, bordered by a rope-texture edge treatment (a twisted or whipped-rope pattern, never a plain line), with brass and rope-tan as the only warm accents. Anchor and signal-flag iconography appears as considered detail, not clutter — the overall feeling is deck-of-a-ship confidence: clean, ordered, disciplined.



### Defining traits

- Navy and white stripe fields as the primary pattern language
- Rope-texture borders (twisted/whipped rope, not a plain rule)
- Brass and rope-tan as the sole warm accent colors
- Anchor and signal-flag iconography, crisp deck-of-a-ship precision

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Deep navy text (`--color-text: #0b1f38`) on the crisp off-white ground (`--color-bg: #f4f6f8`) measures roughly 15.3:1 — verify every pairing with 当前工程的对应校验, and re-check `--color-text-muted` on `--color-surface-2` (~5.5:1) if either value shifts.
- Brass (`--color-brass`) is a mid-value gold and fails AA for body text on white; use it only for borders, badges (with a navy border and navy text, not brass text), or thick decorative rules.
- Never render text directly on the raw `--stripe-field` pattern — restrict it to thin decorative bars, never a text-bearing surface.
- Keep focus rings a solid, high-contrast accent (the burnt-red `--color-accent`) so they read distinctly against both navy and white stripe fields.



### Do

- ✅ Keep stripes crisp and evenly spaced — no soft, blurred, or hand-wavy edges.
- ✅ Reserve brass for accents and small hardware-like details, not large fills.
- ✅ Keep the overall feel disciplined and clean — this is a "polished deck," not a cluttered curio shelf.

### Don't

- ❌ Warm up the palette into orange/turquoise island tones — that drifts into tiki-tropical territory.
- ❌ Soften the rope border into a generic dashed line — it should read as an actual twisted-rope texture.
- ❌ Overload the surface with anchors, wheels, and starfish — one or two considered maritime icons beat a curio-shop pile.

### Don't confuse this with…

*Commonly confused neighbors:* tiki-tropical, americana-diner, old-west-saloon.
