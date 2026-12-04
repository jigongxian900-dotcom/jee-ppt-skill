# Woodcut / Linocut

Slug：`woodcut-linocut`｜分类：纹理、材料与渲染｜上游年代：15th century-present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/woodcut-linocut.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Bold, thick, hand-carved black outlines on every shape
- Visible gouge/cut-stroke texture filling color areas instead of flat fills
- High-contrast, limited palette: black/cream plus at most one spot color

- 英文别名：relief print, block print, linocut, woodblock (Western)
- 上游所列来源：Relief printmaking practiced across Europe and the Americas: an image is carved into wood or linoleum, inked, and pressed onto paper by hand or press.
- 上游参考例：Albrecht Dürer's woodcut prints; WPA-era American relief posters; contemporary linocut protest-poster illustration.（识别线索，不表示已实看或获资产授权）
- 易混风格：[ukiyo-e](ukiyo-e.md)、[risograph](risograph.md)、[papercut](papercut.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f2e8d3",
    "surface": "#f8f1e0",
    "surface-2": "#e9dcbc",
    "text": "#1c1712",
    "text-muted": "#5a4a35",
    "primary": "#1c1712",
    "accent": "#a4271f",
    "cream": "#f2e8d3",
    "carve-line": "#241d16"
  },
  "radius": {
    "sm": "0px",
    "md": "2px",
    "lg": "4px",
    "pill": "999px"
  },
  "shadow": {
    "print": "6px 6px 0 rgba(28,23,18,0.9)",
    "print-sm": "3px 3px 0 rgba(28,23,18,0.9)"
  },
  "blur": {
    "none": "0px"
  },
  "font": {
    "sans": "'Space Grotesk', 'Helvetica Neue', system-ui, sans-serif",
    "display": "'Bebas Neue', 'Anton', 'Arial Black', sans-serif",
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
    "standard": "cubic-bezier(0.2, 0.8, 0.2, 1)"
  },
  "extra": {
    "gouge-texture": "repeating-linear-gradient(35deg, rgba(28,23,18,0.10) 0px, rgba(28,23,18,0.10) 2px, transparent 2px, transparent 7px)",
    "ink-border": "3px solid #1c1712"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Every shape is bounded by a bold, slightly irregular black outline — carved by hand, so no edge is perfectly straight or perfectly parallel. Fill areas are never flat color; they carry a visible gouge-stroke texture (parallel or cross-hatched cut marks) that reads as "carved," not "drawn." The palette stays high-contrast and limited: black ink and cream paper as the base, with at most one spot color (traditionally red) layered on top, never a full-color range.



### Defining traits

- Bold, thick, hand-carved black outlines on every shape
- Visible gouge/cut-stroke texture filling color areas instead of flat fills
- High-contrast, limited palette: black/cream plus at most one spot color
- Chunky, deliberately imperfect edges — no crisp vector-smooth curves

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Ink-black text (`--color-text: #1c1712`) on cream (`--color-bg: #f2e8d3`) measures roughly 14.6:1 — verify every pairing with 当前工程的对应校验, especially `--color-text-muted` on `--color-surface-2` (still passes at ~7:1, but re-check if either value changes).
- Never let `--gouge-texture` sit directly under body text — apply it to card/button backgrounds only, and keep text on a clean color layer above it.
- The thick ink border already gives strong affordance; still add a distinct `focus-visible` outline (dashed, offset) since the default border doesn't change state on focus.
- Keep hit targets at real 44px even though the hand-carved outline can visually shrink the perceived clickable area.



### Do

- ✅ Keep every outline thick, black, and slightly irregular — no thin hairline strokes.
- ✅ Limit color to black/cream plus one spot color; resist adding a full palette.
- ✅ Texture fills with a visible gouge/cut pattern, not a flat tint.

### Don't

- ❌ Smooth the outlines into perfect vector curves — that kills the hand-carved read.
- ❌ Use soft drop shadows or blur — relief print shadows are hard-edged offsets, like a second impression.
- ❌ Reach for flat, evenly-saturated color fills — that's ukiyo-e's language, not this rougher Western/folk relief-print register.

### Don't confuse this with…

*Commonly confused neighbors:* ukiyo-e, risograph, papercut.
