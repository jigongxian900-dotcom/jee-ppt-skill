# Light Academia

Slug：`light-academia`｜分类：亚文化与情绪｜上游年代：2020–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/light-academia.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Warm creams, beige, soft gold, sage
- Sunlit libraries, linen, pastoral scholarship
- Serif type, gentle and airy
- Hopeful, romantic learning

- 英文别名：light academic
- 上游所列来源：Optimistic counterpart to dark academia.
- 上游参考例：Light academia moodboards; cottage-scholar aesthetics.（识别线索，不表示已实看或获资产授权）
- 易混风格：[dark-academia](dark-academia.md)、[cottagecore](cottagecore.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f7f0e3",
    "surface": "#fffdf7",
    "surface-strong": "#efe4c9",
    "border": "#d8c9a3",
    "text": "#3b3226",
    "text-muted": "#7a6d55",
    "primary": "#a97142",
    "accent": "#7c8b5f",
    "gold": "#c9a24a"
  },
  "radius": {
    "sm": "2px",
    "md": "4px",
    "lg": "8px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 3px rgba(59,50,38,0.10)",
    "md": "0 6px 16px rgba(59,50,38,0.12)",
    "lg": "0 14px 32px rgba(59,50,38,0.14)"
  },
  "font": {
    "sans": "'Lora', 'Cormorant Garamond', Georgia, serif",
    "display": "'Playfair Display', 'Cormorant Garamond', serif",
    "mono": "'Courier Prime', ui-monospace, monospace"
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
    "standard": "cubic-bezier(0.4, 0, 0.2, 1)"
  },
  "extra": {
    "bg-image": "radial-gradient(70% 50% at 50% 0%, rgba(201,162,74,0.16) 0%, transparent 65%), var(--color-bg)",
    "gold-rule": "linear-gradient(90deg, transparent, var(--color-gold), transparent)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Sunlit scholarship: a warm cream/beige field lit by a soft radial gold glow at the top of the page (`--bg-image`), serif display type for headings, and a thin `--gold-rule` gradient used as a section divider instead of a hard line. Everything reads like a page in a well-loved book left open in a window seat.



### Defining traits

- Warm creams, beige, soft gold, sage
- Sunlit libraries, linen, pastoral scholarship
- Serif type, gentle and airy
- Hopeful, romantic learning

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Cream-on-cream layering (`--color-bg` vs `--color-surface-strong`) is subtle by design — verify every text/surface pairing still clears 4.5:1, especially `--color-text-muted` on `--color-surface-strong`.
- Serif body copy needs generous line-height (≥1.6) and ≥16px size or it reads as decorative rather than readable.
- The gold radial glow (`--bg-image`) must stay decorative — never let it sit directly behind body text without a solid surface underneath.



### Do

- ✅ Let the warm gold glow live only in the page background, not inside content cards.
- ✅ Pair serif display headings with a slightly calmer serif or humanist body for readability.
- ✅ Use the gold-rule gradient as a recurring divider motif (nav, section breaks, card footers).

### Don't

- ❌ Push saturation up — light academia stays desaturated and sun-bleached, not candy-bright.
- ❌ Default to hard black rules; everything should feel hand-drawn-soft.
- ❌ Mix in cold grays or blues — every neutral should carry warmth.

### Don't confuse this with…

*Commonly confused neighbors:* dark-academia, cottagecore.

vs dark academia: same scholarly world, opposite value key (creams/sunlight vs browns/candlelight) — see `dark-academia.md`. vs cottagecore: cottagecore is rustic/floral/domestic (gingham, mushrooms, baking); light academia is specifically about study, libraries, and the printed page.
