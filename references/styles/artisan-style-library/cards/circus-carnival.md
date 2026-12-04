# Circus / Carnival Poster

Slug：`circus-carnival`｜分类：亚文化与情绪｜上游年代：1870s–1950s (revival ongoing)

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/circus-carnival.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Bold red/gold/cream striped and starburst backgrounds
- Tall theatrical condensed display lettering (bill/showman type)
- Ornate double-line scrolled borders
- High-energy showman excitement — 'step right up' urgency

- 英文别名：circus poster, carnival midway, big top lettering, showman advertising
- 上游所列来源：Vintage traveling-circus and carnival midway advertising posters and handbills, especially American circus lithography of the Strobridge / Barnum & Bailey era.
- 上游参考例：Barnum & Bailey circus posters; Strobridge Lithographing Co. bills; state-fair midway signage.（识别线索，不表示已实看或获资产授权）
- 易混风格：[wpa-poster](wpa-poster.md)、[americana-diner](americana-diner.md)、[victorian](victorian.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f2e6c9",
    "surface": "#fdf8ec",
    "surface-2": "#e8d6a8",
    "text": "#241812",
    "text-muted": "#5c4429",
    "primary": "#c81d25",
    "accent": "#d4a017",
    "navy": "#1c2a52",
    "cream": "#f2e6c9"
  },
  "radius": {
    "sm": "2px",
    "md": "6px",
    "lg": "14px",
    "pill": "999px"
  },
  "shadow": {
    "poster": "0 6px 0 #1c2a52, 0 10px 18px rgba(28,19,10,0.35)",
    "poster-sm": "0 3px 0 #1c2a52, 0 4px 10px rgba(28,19,10,0.3)"
  },
  "blur": {},
  "font": {
    "sans": "'Josefin Sans', 'Oswald', system-ui, sans-serif",
    "display": "'Bebas Neue', 'Oswald', 'Arial Narrow', sans-serif",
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
    "standard": "cubic-bezier(0.34, 1.56, 0.64, 1)"
  },
  "extra": {
    "stripe-pattern": "repeating-linear-gradient(135deg, #c81d25 0 22px, #f2e6c9 22px 44px)",
    "starburst-gradient": "radial-gradient(circle at 50% 0%, rgba(212,160,23,0.35), transparent 55%)",
    "scroll-border": "3px double #1c2a52"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A hard barber-pole stripe of poster red and cream, wrapped or framed around a gold starburst wash, sitting behind tall theatrical condensed display lettering ("STEP RIGHT UP" bill type) — the whole thing boxed by a heavy double-line scrolled border, like a hand-set letterpress bill.



### Defining traits

- Bold red/gold/cream striped and starburst backgrounds
- Tall theatrical condensed display lettering (bill/showman type)
- Ornate double-line scrolled borders
- High-energy showman excitement — "step right up" urgency

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- `--color-text` (#241812) on `--color-bg` (#f2e6c9) is near-black on cream — comfortably exceeds AA (~14:1); verify with 当前工程的对应校验.
- `--color-text-muted` (#5c4429) on `--color-bg` measures ≈7.3:1 — passes AA for body text; re-check if you darken the cream background.
- Cream text on the primary red button (`--color-primary` #c81d25) measures close to the AA floor (~4.8:1) — keep that pairing for bold, large button labels only, and never drop to a lighter red.
- The barber-stripe pattern and starburst wash are decorative; never place body text directly over the raw stripe — keep text on a flat cream card/surface layer.
- Bounce/overshoot easing on hover and modal entrance must respect `prefers-reduced-motion` — fall back to a simple fade.
- Keep focus rings a solid navy outline with real offset; ornate borders are not a substitute for a visible focus indicator.



### Do

- ✅ Keep the ground cream/gold and reserve red for stripes, borders, and primary actions.
- ✅ Set headlines in the tall condensed display face with generous letter-spacing — that's the showman voice.
- ✅ Frame key surfaces (cards, nav, modals) with the double-line scroll border to keep the "printed bill" feel consistent.

### Don't

- ❌ Use thin, quiet sans-serif type for headlines — circus lettering is loud, condensed, and tall.
- ❌ Let the stripe or starburst pattern sit directly under body text — legibility collapses.
- ❌ Reach for airbrushed gradients or soft glass blur — this is flat letterpress/lithograph color, not a modern soft-UI texture.

### Don't confuse this with…

*Commonly confused neighbors:* wpa-poster, americana-diner, victorian.
