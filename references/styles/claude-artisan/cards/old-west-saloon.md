# Old West / Saloon

Slug：`old-west-saloon`｜分类：亚文化与情绪｜上游年代：1860s-1900s

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/old-west-saloon.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Distressed wood-grain and aged-paper textures on every surface
- Deep burnt-sienna and dusty-gold palette
- Tall condensed wood-type display lettering, star-badge and rope-border motifs

- 英文别名：wanted poster style, wild west, frontier design
- 上游所列来源：The American frontier's own visual output — wanted posters, saloon signage, trading-post notices — produced with wood type and weathered by sun and handling.
- 上游参考例：19th-century wanted posters; hand-lettered saloon signage; frontier trading-post notices printed with wood type.（识别线索，不表示已实看或获资产授权）
- 易混风格：[americana-diner](americana-diner.md)、[woodcut-linocut](woodcut-linocut.md)、[nautical-maritime](nautical-maritime.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#e8d9b8",
    "surface": "#f0e4c8",
    "surface-2": "#d8c397",
    "text": "#2c1608",
    "text-muted": "#6b4a28",
    "primary": "#7a2e17",
    "accent": "#c99a3b",
    "sienna": "#8a3d1f",
    "star": "#3a3226"
  },
  "radius": {
    "sm": "2px",
    "md": "4px",
    "lg": "8px",
    "pill": "999px"
  },
  "shadow": {
    "weathered": "0 8px 20px rgba(44,22,8,0.28)",
    "weathered-sm": "0 3px 10px rgba(44,22,8,0.24)"
  },
  "blur": {
    "none": "0px"
  },
  "font": {
    "sans": "'Roboto Slab', 'Georgia', serif",
    "display": "'Rye', 'Ultra', 'Impact', 'Arial Black', serif",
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
    "paper-grain": "repeating-radial-gradient(circle at 25% 30%, rgba(44,22,8,0.06) 0px, transparent 3px, transparent 9px), repeating-linear-gradient(4deg, rgba(44,22,8,0.04) 0 1px, transparent 1px 6px)",
    "rope-frame": "repeating-linear-gradient(135deg, #7a2e17 0 3px, #c99a3b 3px 6px)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Every surface carries a distressed wood-grain or aged-paper texture — nothing here is pristine or new. Headlines are set in tall, condensed wood-type display lettering, the way a WANTED poster shouts a name, over a deep burnt-sienna and dusty-gold palette. Star badges and rope-border framing appear as recurring frontier hardware, tying the whole system back to sheriff's-office and trading-post materials.



### Defining traits

- Distressed wood-grain and aged-paper textures on every surface
- Deep burnt-sienna and dusty-gold palette
- Tall, condensed wood-type display lettering (WANTED-poster register)
- Star-badge and rope-border motifs as recurring frontier hardware

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Deep brown-black text (`--color-text: #2c1608`) on the dusty-gold ground (`--color-bg: #e8d9b8`) measures roughly 12.3:1 — verify every pairing with 当前工程的对应校验, and re-check `--color-text-muted` on `--color-surface-2` (~5.7:1) if either value shifts.
- Keep `--paper-grain` restricted to backgrounds/cards, never layered directly under small body text at low opacity — it can blur letterforms at small sizes.
- Condensed wood-type display faces can crush legibility at body-text sizes — reserve the display font for headlines/badges and keep paragraph copy in the slab-serif sans.
- Keep focus rings a solid, high-contrast dashed outline (star-dark) since the weathered texture can visually compete with a default browser ring.



### Do

- ✅ Keep every surface visibly weathered — grain, mild distress, uneven ink.
- ✅ Reserve the tall condensed display face for headlines and badges, not body copy.
- ✅ Let star-badge and rope-border motifs recur as a system, not a one-off illustration.

### Don't

- ❌ Reach for chrome, neon, or mid-century diner colors — that's americana-diner's 1950s register, not 1880s frontier.
- ❌ Clean up the texture into a flat, pristine surface — the aging is structural to the style.
- ❌ Overuse red/blue Americana bunting — this palette stays earthy (sienna/gold), not patriotic red-white-blue.

### Don't confuse this with…

*Commonly confused neighbors:* americana-diner, woodcut-linocut, nautical-maritime.
