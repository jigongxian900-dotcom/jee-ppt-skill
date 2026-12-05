# Arts & Crafts

Slug：`arts-and-crafts`｜分类：历史平面设计｜上游年代：1880s–1910

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/arts-and-crafts.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Intricate botanical patterns and repeats
- Handcraft over machine production
- Earthy natural palettes
- Ornamental borders, medieval revival type

- 英文别名：William Morris style
- 上游所列来源：UK (William Morris, John Ruskin).
- 上游参考例：Morris & Co wallpapers; Kelmscott Press.（识别线索，不表示已实看或获资产授权）
- 易混风格：[art-nouveau](art-nouveau.md)、[victorian](victorian.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#ece2cd",
    "surface": "#fbf5e6",
    "surface-strong": "#e3d3ac",
    "border": "#6b4a2b",
    "text": "#2b2013",
    "text-muted": "#5c4a30",
    "primary": "#7a2e2e",
    "accent": "#4a6741"
  },
  "radius": {
    "sm": "3px",
    "md": "4px",
    "lg": "6px",
    "pill": "4px"
  },
  "shadow": {
    "sm": "0 1px 3px rgba(43,32,19,0.2)",
    "md": "0 4px 10px rgba(43,32,19,0.22)",
    "lg": "0 10px 22px rgba(43,32,19,0.26)"
  },
  "font": {
    "sans": "'Crimson Text', 'EB Garamond', Georgia, serif",
    "display": "'IM Fell English', 'Crimson Text', Georgia, serif",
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
    "standard": "ease-out"
  },
  "extra": {
    "leaf-repeat": "repeating-linear-gradient(135deg, var(--color-accent) 0 3px, transparent 3px 14px)",
    "border-frame": "3px double var(--color-border)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A thick double-line ornamental border (`--border-frame`, 3px double) framing every raised surface, paired with a thin repeating diagonal "leaf-stitch" band (`--leaf-repeat`) used as an accent edge — a direct UI translation of Morris & Co's block-printed botanical repeat borders and the hand-set title pages of Kelmscott Press. The point is handcraft-over-machine: nothing is a perfect pill or a crisp digital gradient, every edge is drawn as if woodblock-printed.



### Defining traits

- Intricate botanical patterns and repeats
- Handcraft over machine production
- Earthy natural palettes
- Ornamental borders, medieval revival type

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Dense ornamental borders and repeat patterns must stay at the edges of a surface — keep the interior body-text area on plain `--color-surface` with no pattern behind it, and verify text/background pairs with 当前工程的对应校验.
- The display font (`--font-display`, a medieval-revival serif) is decorative and should be reserved for headings and short labels; set all paragraph and form-field text in `--font-sans` at `--text-base` or larger.
- Earthy, muted palette values (`--color-text-muted` on `--color-bg`) can drop below body-text contrast minimums — confirm with 当前工程的对应校验 before shipping any muted-on-muted pairing.
- Ensure focus-visible outlines use `--color-primary` or `--color-accent` at full opacity, not the muted border tones, so keyboard focus doesn't disappear into the ornament.



### Do

- ✅ Repeat the `--border-frame` double-line border on every card, nav, and modal.
- ✅ Keep botanical repeat patterns confined to borders/edges, never behind running text.
- ✅ Pair the medieval-revival display font sparingly with a calm serif body font.

### Don't

- ❌ Use a true circular pill anywhere — Arts & Crafts corners are hand-cut, not machined.
- ❌ Let the leaf-repeat pattern run behind body copy or form fields.
- ❌ Introduce a saturated, modern digital color outside the earthy palette.

### Don't confuse this with…

*Commonly confused neighbors:* art-nouveau, victorian.

vs art-nouveau: art-nouveau abstracts the botanical line into a fluid whiplash curve; Arts & Crafts keeps the plant motif literal, symmetrical, and block-printed. vs victorian: Victorian piles on multiple competing typefaces, gilt, and jewel tones for commercial exuberance; Arts & Crafts deliberately restrains itself to one earthy palette and one repeat motif as a reaction against that very excess.
