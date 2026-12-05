# Witchcore / Witchy

Slug：`witchcore`｜分类：亚文化与情绪｜上游年代：2019–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/witchcore.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Crystals, herbs, candles, tarot, moons
- Deep purples, black, forest green, gold
- Celestial and botanical symbols
- Mystical, earthy, cozy-dark

- 英文别名：witchy aesthetic, goth-witch
- 上游所列来源：Mystical/occult cottage aesthetic.
- 上游参考例：Witchcore Pinterest; tarot-brand identities.（识别线索，不表示已实看或获资产授权）
- 易混风格：[dark-academia](dark-academia.md)、[goblincore](goblincore.md)、[cottagecore](cottagecore.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#1a1523",
    "surface": "#241d31",
    "surface-strong": "#2e2540",
    "border": "#6b4f9e",
    "text": "#ece6f5",
    "text-muted": "#b6a8d1",
    "primary": "#7e57c2",
    "accent": "#c9a24b",
    "forest": "#2f5233"
  },
  "radius": {
    "sm": "6px",
    "md": "12px",
    "lg": "20px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 8px rgba(0,0,0,0.4)",
    "md": "0 8px 24px rgba(0,0,0,0.5)",
    "lg": "0 16px 40px rgba(0,0,0,0.55)",
    "glow": "0 0 18px rgba(201,162,75,0.25)"
  },
  "font": {
    "sans": "'Cormorant Garamond', 'Georgia', serif",
    "display": "'UnifrakturCook', 'Cinzel', serif",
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
    "standard": "cubic-bezier(0.3, 0, 0.2, 1)"
  },
  "extra": {
    "moon-phase": "radial-gradient(circle at 70% 30%, var(--color-accent) 0 10%, transparent 11%)",
    "celestial-border": "1px solid var(--color-border)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A recurring `--moon-phase` crescent glyph (a radial-gradient sliver) sits on hero surfaces alongside a thin gold `--celestial-border`, over a deep purple-black base. A faint `--starfield-tint` of scattered pinpoint dots gives the background depth without a real image. The combination reads as candlelit and mystical rather than aggressively dark, distinguishing it from straight goth.



### Defining traits

- Crystals, herbs, candles, tarot, moons
- Deep purples, black, forest green, gold
- Celestial and botanical symbols
- Mystical, earthy, cozy-dark

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- The dark purple-black base needs `--color-text` and `--color-text-muted` checked against both `--color-bg` and `--color-surface` with 当前工程的对应校验 — deep jewel tones can look rich while quietly failing WCAG AA for body text.
- Blackletter/UnifrakturCook `--font-display` is decorative and hard to read at small sizes or in long strings — restrict it to short headers/labels, never body copy or form fields.
- Keep `--starfield-tint` dot density low and never place it directly behind text; it should live on background layers only.



### Do

- ✅ Repeat the `--moon-phase` glyph and gold `--celestial-border` across hero surfaces for a cohesive "ritual" feel.
- ✅ Use `--color-forest` green sparingly as an earthy botanical counterpoint to the purple/gold.
- ✅ Reserve `--shadow-glow` for interactive/active states so it reads as "lit," not default.

### Don't

- ❌ Set body copy in the blackletter display font.
- ❌ Let the palette drift toward pure black-and-red — that tips into straight goth, not witchy.
- ❌ Overuse the starfield texture behind dense text content.

### Don't confuse this with…

*Commonly confused neighbors:* dark-academia, goblincore, cottagecore.
