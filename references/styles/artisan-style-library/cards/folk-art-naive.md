# Folk Art / Naive Art

Slug：`folk-art-naive`｜分类：历史平面设计｜上游年代：18th–20th century

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/folk-art-naive.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Flattened perspective with no attempt at photographic realism
- Bold, saturated flat color fields
- Decorative repeating motifs: flowers, animals, everyday scenes
- Thick, confident hand-drawn outlines and warm handmade charm

- 英文别名：naive art, outsider folk painting, self-taught art
- 上游所列来源：Self-taught, untrained visual traditions worldwide — rural painters, sign-makers, and craftspeople outside academic art institutions.
- 上游参考例：Grandma Moses farm scenes; Henri Rousseau jungle paintings; Pennsylvania Dutch hex signs.（识别线索，不表示已实看或获资产授权）
- 易混风格：[chalkboard-lettering](chalkboard-lettering.md)、[memphis-design](memphis-design.md)、`psychedelic-art`（上游别名，先在目录消歧）

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#fbf1de",
    "surface": "#fff8ec",
    "surface-2": "#f3e2bf",
    "text": "#3a2317",
    "text-muted": "#6b4a35",
    "primary": "#d63b2f",
    "accent": "#2f7a63",
    "mustard": "#e0a629",
    "outline-ink": "#2b1a10"
  },
  "radius": {
    "sm": "6px",
    "md": "14px",
    "lg": "24px",
    "pill": "999px"
  },
  "shadow": {
    "shadow-outline": "0 3px 0 #2b1a10",
    "shadow-outline-sm": "0 2px 0 #2b1a10"
  },
  "blur": {},
  "font": {
    "sans": "'Fredoka', 'Baloo 2', system-ui, sans-serif",
    "display": "'Baloo 2', 'Fredoka', sans-serif",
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
    "motif-border": "repeating-linear-gradient(45deg, #d63b2f 0 6px, #e0a629 6px 12px, #2f7a63 12px 18px)",
    "outline-stroke": "3px solid #2b1a10"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Everything is flattened and drawn from confident hand, not trained eye: no vanishing-point perspective, just stacked, tilted, or scaled-by-importance shapes filled with bold saturated flat color and bounded by a thick, unwavering outline. Decorative repeating motifs — flowers, birds, hearts, farm animals — border the content the way a quilt or a hex sign borders its center, and every edge sits a few degrees off true, because it was drawn by hand and nobody smoothed it out.



### Defining traits

- Flattened perspective with no attempt at photographic realism
- Bold, saturated flat color fields
- Decorative repeating motifs: flowers, animals, everyday scenes
- Thick, confident hand-drawn outlines and warm handmade charm

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- `--color-text` (#3a2317) on `--color-bg` (#fbf1de) is a dark warm brown on warm cream — verify with 当前工程的对应校验; it clears AA comfortably (well above 7:1).
- The barn-red primary (#d63b2f) used as a button fill needs cream or white label text, not the muted brown body text color — check that pairing separately.
- Thick outlines are decorative, not a substitute for a visible focus ring — keep a distinct focus-visible outline (e.g. offset ink-colored ring) beyond the permanent border.
- Don't let decorative motif-borders creep into the content reading area; keep them to edges/frames so they never sit behind body text.



### Do

- ✅ Keep every fill flat and saturated — no gradients or glows, folk art is opaque color.
- ✅ Let outlines wobble slightly (a hair off straight) rather than using perfectly vector-crisp lines.
- ✅ Use the repeating motif border as a structural frame, echoed consistently across nav, card, and modal edges.

### Don't

- ❌ Add photographic realism, depth-of-field, or perspective shading — naive art is deliberately flat and untrained-looking.
- ❌ Reach for pastel or muted tones — the palette is bold and saturated, not soft.
- ❌ Turn the hand-drawn wobble into full-on chalk texture or grunge grain — that's chalkboard-lettering's and grunge's territory, not this one's clean flat-color charm.

### Don't confuse this with…

*Commonly confused neighbors:* chalkboard-lettering, memphis-design, psychedelic-art.
