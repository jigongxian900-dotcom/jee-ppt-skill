# Sumi-e (Japanese Ink Wash)

Slug：`sumi-e`｜分类：历史平面设计｜上游年代：14th century–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/sumi-e.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Monochrome black ink gradients (bokashi) on cream rice-paper backgrounds
- Visible brush-stroke texture and ink-bleed edges
- Deliberate negative space (ma) as a compositional element
- Asymmetric, organic compositions with a single red seal (hanko) accent

- 英文别名：ink wash painting, suibokuga, brush ink style
- 上游所列来源：Traditional East Asian ink wash painting, brought to Japan via Zen Buddhist monks from Song-dynasty China.
- 上游参考例：Sesshu Toyo's landscape scrolls; Hasegawa Tohaku 'Pine Trees' screen.（识别线索，不表示已实看或获资产授权）
- 易混风格：[ukiyo-e](ukiyo-e.md)、[japandi](japandi.md)、`wabi-sabi`（上游别名，先在目录消歧）

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f4efe4",
    "surface": "#faf6ec",
    "surface-2": "#ede5d3",
    "text": "#1c1c1c",
    "text-muted": "#5a564c",
    "primary": "#232323",
    "accent": "#b13d2c",
    "ink-grey": "#8c8676",
    "ink-wash": "#3d3a33"
  },
  "radius": {
    "sm": "2px",
    "md": "6px",
    "lg": "14px",
    "pill": "999px"
  },
  "shadow": {
    "ink-bleed": "0 6px 18px rgba(28,28,28,0.14)",
    "ink-bleed-sm": "0 2px 8px rgba(28,28,28,0.10)"
  },
  "blur": {},
  "font": {
    "sans": "'Shippori Mincho', 'Noto Serif JP', 'Zen Old Mincho', serif",
    "display": "'Zen Old Mincho', 'Shippori Mincho', serif",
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
    "standard": "cubic-bezier(0.4, 0.0, 0.2, 1)"
  },
  "extra": {
    "ink-gradient": "linear-gradient(160deg, #232323 0%, #5a564c 55%, transparent 100%)",
    "seal-stamp": "0 0 0 2px #b13d2c"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A single ink value (near-black) graded from a dense, wet stroke to a dry, almost-vanished trail (bokashi), painted across a warm cream rice-paper ground. The composition leaves most of the surface empty — negative space (ma) is the design, not the leftover — and the whole thing is asymmetric and organic, never gridded. One small red seal (hanko) is the only color, placed deliberately off-balance.



### Defining traits

- Monochrome black ink gradients (bokashi) on cream rice-paper backgrounds
- Visible brush-stroke texture and ink-bleed edges
- Deliberate negative space (ma) as a compositional element
- Asymmetric, organic compositions with a single red seal (hanko) accent

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Near-black ink text (`--color-text: #1c1c1c`) on cream (`--color-bg: #f4efe4`) passes AA comfortably — verify with 当前工程的对应校验 on every text/background pairing, especially `--color-text-muted` on `--color-surface-2`.
- Don't let the ink-gradient fade obscure button or label text — keep the gradient decorative (background/border) and set label text at full opacity on a solid ink value.
- The negative-space philosophy can tempt over-thin touch targets — keep real hit areas at 44px even when the visual mark is small.
- Keep focus rings a solid, visible ink or seal-red outline; the style's minimalism should never remove focus indication.



### Do

- ✅ Leave real empty space — ma is structural, not leftover margin.
- ✅ Keep color to one red seal accent; everything else stays ink-on-paper.
- ✅ Let strokes/borders taper or fade rather than terminate abruptly.

### Don't

- ❌ Add multiple accent colors — sumi-e is monochrome-plus-one-red-seal, not a palette.
- ❌ Use bold flat outlines or heavy borders — that's ukiyo-e's woodblock language, not ink wash.
- ❌ Treat this as an interior-design/product mood board (soft neutrals, rounded furniture) — that's japandi; sumi-e is a painting technique with visible brushwork.

### Don't confuse this with…

*Commonly confused neighbors:* ukiyo-e, japandi, wabi-sabi.
