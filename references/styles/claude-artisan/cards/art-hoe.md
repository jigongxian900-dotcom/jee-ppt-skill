# Art Hoe

Slug：`art-hoe`｜分类：亚文化与情绪｜上游年代：2015–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/art-hoe.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Van Gogh/sunflower motifs, paint splatter
- Warm earthy + bright accents
- Journals, film photos, collage
- Creative, expressive, personal

- 英文别名：artsy aesthetic
- 上游所列来源：Art-student creative-expression subculture.
- 上游参考例：Art Hoe Tumblr collective.（识别线索，不表示已实看或获资产授权）
- 易混风格：[cottagecore](cottagecore.md)、[maximalism](maximalism.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f5ead9",
    "surface": "#fdf3e0",
    "surface-strong": "#f7e2c3",
    "border": "#3a2b1e",
    "text": "#3a2b1e",
    "text-muted": "#6b5847",
    "primary": "#c1440e",
    "accent": "#d4a017",
    "olive": "#6b7a3f",
    "clay": "#b5651d"
  },
  "radius": {
    "sm": "6px",
    "md": "12px",
    "lg": "18px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 6px rgba(58,43,30,0.14)",
    "md": "0 8px 20px rgba(58,43,30,0.18)",
    "lg": "0 16px 36px rgba(58,43,30,0.22)"
  },
  "font": {
    "sans": "'Nunito Sans', 'Avenir Next', system-ui, sans-serif",
    "display": "'Playfair Display', 'Cormorant Garamond', Georgia, serif",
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
    "standard": "cubic-bezier(0.33, 1, 0.68, 1)",
    "tilt-card": "rotate(-1.2deg)",
    "tilt-badge": "rotate(2deg)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

The scrapbook tilt: every card, photo, and badge sits very slightly rotated (`--ease-tilt-card`, `--ease-tilt-badge`) against a warm cream page, as if it were taped or glued in by hand, with a heavier ink-dark border standing in for a torn paper edge. Warm earthy neutrals carry the page; a single terracotta or ochre accent (never both loudly) does the work of a paint daub or highlighter mark. Display headlines run in a serif that reads like a journal title, not a UI label.



### Defining traits

- Van Gogh/sunflower motifs, paint splatter
- Warm earthy + bright accents
- Journals, film photos, collage
- Creative, expressive, personal

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Rotated cards must not rotate their text past a few degrees — cap `--ease-tilt-card` well under 3deg or comprehension and readability suffer, especially for low-vision users.
- `--color-text-muted` (#6b5847) on `--color-bg` (#f5ead9) is close to the AA edge — verify with 当前工程的对应校验 before shipping body copy at that pairing.
- Respect `prefers-reduced-motion`: any "wet paint"/collage entrance animation must reduce to a simple fade.



### Do

- ✅ Vary the tilt angle slightly per card so the page reads as hand-assembled, not templated.
- ✅ Keep one accent color per composition (terracotta OR ochre) so it reads as a highlighter mark, not a rainbow.
- ✅ Use the serif display font sparingly for titles; keep body copy in the humanist sans for readability.

### Don't

- ❌ Tilt every single element uniformly — that reads as a CSS bug, not a collage.
- ❌ Use pure white or cool greys — the warmth of the cream/clay palette is the whole point.
- ❌ Overload every card with texture; leave breathing room like a journal page margin.

### Don't confuse this with…

*Commonly confused neighbors:* cottagecore, maximalism.
