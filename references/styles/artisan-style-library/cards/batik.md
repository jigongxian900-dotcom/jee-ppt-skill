# Batik

Slug：`batik`｜分类：纹理、材料与渲染｜上游年代：6th century-present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/batik.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Intricate repeating organic/geometric pattern (florals, parang, kawung motifs)
- Fine crackle/veining lines from wax-resist cracking during dyeing
- Warm indigo/rust/ochre dye palette on a natural cloth ground

- 英文别名：wax-resist dyeing, tulis, cap batik
- 上游所列来源：Wax-resist textile dyeing practiced across Indonesia (especially Java), Malaysia, and West Africa, in which molten wax is applied to cloth before dyeing to resist color and then boiled away.
- 上游参考例：Javanese tulis (hand-drawn) batik sarongs; Yogyakarta and Solo court batik patterns; West African wax-print cloth.（识别线索，不表示已实看或获资产授权）
- 易混风格：`textile-knit-embroidery`（上游别名，先在目录消歧）、[terrazzo](terrazzo.md)、[marble](marble.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f3e6cd",
    "surface": "#faf1de",
    "surface-2": "#e7d3ab",
    "text": "#2b1c12",
    "text-muted": "#6b5335",
    "primary": "#2c4a6e",
    "accent": "#b5501f",
    "ochre": "#c68a2e",
    "indigo-deep": "#1c3350"
  },
  "radius": {
    "sm": "6px",
    "md": "14px",
    "lg": "26px",
    "pill": "999px"
  },
  "shadow": {
    "cloth": "0 10px 26px rgba(43,28,18,0.18)",
    "cloth-sm": "0 4px 12px rgba(43,28,18,0.14)"
  },
  "blur": {
    "none": "0px"
  },
  "font": {
    "sans": "'Cormorant Garamond', 'Marcellus', system-ui, serif",
    "display": "'Marcellus', 'Cormorant Garamond', serif",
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
    "standard": "cubic-bezier(0.33, 0.0, 0.2, 1)"
  },
  "extra": {
    "crackle-veins": "repeating-conic-gradient(from 20deg at 30% 40%, rgba(43,28,18,0.05) 0deg 4deg, transparent 4deg 26deg)",
    "motif-border": "repeating-linear-gradient(90deg, #2c4a6e 0 6px, #c68a2e 6px 8px, transparent 8px 22px)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

An intricate, repeating organic pattern (florals, birds, geometric parang/kawung motifs) covers the surface edge to edge, but every filled shape carries fine, irregular crackle/veining lines — the fossilized trace of the wax coating cracking during the dye bath, letting dye seep into hairline fractures. The palette stays warm and earthy: indigo, rust, and ochre dyes layered on a natural, slightly warm cloth ground, never a bright synthetic color.



### Defining traits

- Intricate repeating organic/geometric pattern (florals, parang, kawung motifs)
- Fine crackle/veining lines from wax-resist cracking during dyeing
- Warm indigo/rust/ochre dye palette on a natural cloth ground
- Motifs applied edge-to-edge, not as an isolated decorative accent

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Deep brown-black text (`--color-text: #2b1c12`) on the warm cream ground (`--color-bg: #f3e6cd`) measures roughly 13.3:1 — verify every pairing with 当前工程的对应校验, and re-check `--color-text-muted` on `--color-surface-2` (~5.8:1) if either value shifts.
- Keep `--crackle-veins` and `--motif-border` restricted to decorative backgrounds/borders — never place body text directly over a busy repeating motif without a clean text layer underneath.
- The deep indigo primary (`--color-primary`) on cream passes AA for buttons/links; confirm the reverse (cream text on indigo fill) too before shipping the primary button.
- Keep focus rings solid and high-contrast (indigo) — decorative crackle texture must never substitute for a visible focus indicator.



### Do

- ✅ Treat batik as a specific, respected craft technique — indigo/rust/ochre on natural cloth, not a generic "ethnic pattern" filler.
- ✅ Let the crackle-vein texture repeat consistently across every filled surface.
- ✅ Keep the repeating motif dense and edge-to-edge — batik patterns rarely leave large empty fields.

### Don't

- ❌ Flatten the palette into bright, saturated synthetic colors — batik dye colors are warm, earthy, and slightly muted.
- ❌ Use the pattern as a one-off decorative sticker; it should read as continuous cloth.
- ❌ Caricature or generalize the motifs — reference real parang/kawung-style repeating patterns, not invented "tribal" clichés.

### Don't confuse this with…

*Commonly confused neighbors:* textile-knit-embroidery, terrazzo, marble.
