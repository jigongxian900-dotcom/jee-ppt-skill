# Kidcore

Slug：`kidcore`｜分类：亚文化与情绪｜上游年代：2018–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/kidcore.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Primary-color rainbows, stars, smileys
- Toy/cartoon motifs, stickers
- Chunky bubbly type
- Playful, nostalgic, hyper

- 英文别名：childcore
- 上游所列来源：Nostalgia for 90s/00s childhood.
- 上游参考例：90s kids' TV; Lisa Frank-adjacent.（识别线索，不表示已实看或获资产授权）
- 易混风格：[webcore](webcore.md)、[memphis-design](memphis-design.md)、[kawaii](kawaii.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#fffdf0",
    "surface": "#ffffff",
    "surface-strong": "#fff6cf",
    "border": "#1a1a1a",
    "text": "#1a1a1a",
    "text-muted": "#55524a",
    "primary": "#ff5757",
    "accent": "#3dd9eb",
    "rainbow-1": "#ff5757",
    "rainbow-2": "#ffb703",
    "rainbow-3": "#ffe74c",
    "rainbow-4": "#4dd671",
    "rainbow-5": "#3dd9eb",
    "rainbow-6": "#a06cff"
  },
  "radius": {
    "sm": "10px",
    "md": "16px",
    "lg": "22px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "3px 3px 0 var(--color-border)",
    "md": "5px 5px 0 var(--color-border)",
    "lg": "8px 8px 0 var(--color-border)"
  },
  "font": {
    "sans": "'Baloo 2', 'Comic Neue', system-ui, sans-serif",
    "display": "'Fredoka', 'Baloo 2', system-ui, sans-serif",
    "mono": "ui-monospace, monospace"
  },
  "text": {
    "xs": "0.75rem",
    "sm": "0.9rem",
    "base": "1rem",
    "lg": "1.15rem",
    "xl": "1.5rem",
    "2xl": "2rem",
    "3xl": "2.75rem",
    "4xl": "3.5rem",
    "5xl": "4.5rem"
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
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Hard black outlines + a rotating six-stop rainbow palette (`--color-rainbow-1` through `-6`) + a chunky offset shadow (`--shadow-sm/md/lg` all use flat `Npx Npx 0 var(--color-border)`, no blur). Every element looks like a sticker cut out and slapped onto the page.



### Defining traits

- Primary-color rainbows, stars, smileys
- Toy/cartoon motifs, stickers
- Chunky bubbly type
- Playful, nostalgic, hyper

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Not every rainbow slot has enough contrast against white/cream for text-on-fill — check each `--color-rainbow-N` against `--color-bg`/`--color-text` individually with 当前工程的对应校验, and use black text (`--color-border`) on the lighter slots (yellow, cyan).
- Bouncy easing (`--ease-standard` overshoots) and rainbow-cycling animation must respect `prefers-reduced-motion` — provide an instant-snap fallback.
- Keep the thick black outline as the primary legibility anchor — don't let busy rainbow fills replace it, since the outline is what keeps shapes readable against the cream background.



### Do

- ✅ Keep the thick black outline + flat offset shadow on every raised element — it's the load-bearing signature move.
- ✅ Rotate through the full 6-stop rainbow across sibling elements (tabs, badges, chart series) rather than repeating one color.
- ✅ Use bouncy, overshooting easing for entrances to sell the "toy" feel.

### Don't

- ❌ Swap the flat offset shadow for a soft blurred drop shadow — that reads as generic modern UI, not kidcore.
- ❌ Desaturate the rainbow into pastels — kidcore wants saturated primary/secondary hues.
- ❌ Skip the outline on smaller elements like badges/tooltips — inconsistent outlining breaks the sticker-sheet cohesion.

### Don't confuse this with…

*Commonly confused neighbors:* webcore, memphis-design, kawaii.

vs webcore: webcore is beveled/flat 90s browser chrome; kidcore is bold-outlined, rounded, and toy-like. vs memphis-design: memphis-design is a formal 80s design-history movement with squiggles/confetti shapes on a design-system level; kidcore is TV/toy nostalgia with rainbows and stickers. vs kawaii: kawaii is pastel and soft/round with big-eyed mascots; kidcore is saturated primary colors with hard black outlines.
