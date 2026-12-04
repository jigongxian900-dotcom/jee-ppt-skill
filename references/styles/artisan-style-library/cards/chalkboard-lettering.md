# Chalkboard Lettering

Slug：`chalkboard-lettering`｜分类：历史平面设计｜上游年代：20th century–present (modern chalk-art revival)

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/chalkboard-lettering.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Matte near-black or slate backgrounds with textured chalk-dust strokes
- Playful hand-drawn display lettering with varied stroke weight
- Doodled flourishes, underlines, and borders framing text
- Slightly uneven, hand-drawn edges on every shape

- 英文别名：chalk art, cafe chalkboard style, hand-lettered chalk
- 上游所列来源：Café and market chalkboard signage, revived as a hand-lettering art form in the 2010s.
- 上游参考例：Dana Tanamachi chalk lettering; neighborhood café menu boards.（识别线索，不表示已实看或获资产授权）
- 易混风格：[folk-art-naive](folk-art-naive.md)、[grunge](grunge.md)、`punk-diy`（上游别名，先在目录消歧）

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#1f2421",
    "surface": "#262b27",
    "surface-2": "#323830",
    "text": "#f5f5f0",
    "text-muted": "#b8bdb4",
    "primary": "#f5f5f0",
    "accent": "#f4a6c1",
    "chalk-teal": "#8fd9c4",
    "chalk-yellow": "#f5e08a"
  },
  "radius": {
    "sm": "3px",
    "md": "8px",
    "lg": "16px",
    "pill": "999px"
  },
  "shadow": {
    "shadow-chalk-dust": "0 2px 6px rgba(0,0,0,0.40)",
    "shadow-chalk-glow": "0 0 8px rgba(245,245,240,0.18)"
  },
  "blur": {
    "dust": "0.4px"
  },
  "font": {
    "sans": "'Patrick Hand', 'Comic Neue', cursive",
    "display": "'Caveat', 'Kalam', cursive",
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
    "standard": "cubic-bezier(0.34, 1.2, 0.64, 1)"
  },
  "extra": {
    "chalk-texture": "radial-gradient(circle at 20% 30%, rgba(255,255,255,0.03) 0 1px, transparent 1px), radial-gradient(circle at 70% 60%, rgba(255,255,255,0.025) 0 1px, transparent 1px)",
    "wobble": "rotate(-0.4deg)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A matte near-black slate ground carries hand-lettered display type built from textured chalk-white and pastel chalk-dust strokes — every letterform sits a little off true, with doodled flourishes, underlines, and swashes filling the leftover space the way a barista fills a menu board before opening. Nothing is vector-crisp: edges carry a faint grain, and shapes lean, wobble, and overlap the way a hand holding actual chalk would draw them.



### Defining traits

- Matte near-black/slate backgrounds with textured chalk-white and pastel chalk-dust strokes
- Playful hand-drawn display lettering with varied stroke weight
- Doodled flourishes, underlines, and borders framing text
- Slightly uneven, hand-drawn edges on every shape

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- `--color-text` (#f5f5f0, chalk white) on `--color-bg` (#1f2421, matte slate) — verify with 当前工程的对应校验; passes AA very comfortably (well above 12:1).
- Pastel chalk accents (`--color-accent` #f4a6c1, `--color-chalk-teal` #8fd9c4, `--color-chalk-yellow` #f5e08a) are decorative strokes, not body-text colors — check each individually against slate before using it for any text, since pastels are lower contrast than the primary chalk white.
- Cursive display lettering (`--font-display`) is for headlines/short labels only; keep body copy in the more legible `--font-sans` hand-print face.
- The wobble/rotation effect must stay small (a degree or two) and never applied to focus rings or hit-testable control boundaries — keep the actual clickable box rectangular and full-size even if its drawn outline wobbles.



### Do

- ✅ Keep every stroke slightly uneven — a hairline of grain/wobble reads as "drawn by hand," not "rendered."
- ✅ Reserve the pastel chalk colors (teal, yellow, pink) for accents and doodles, keep body copy in chalk white.
- ✅ Add small hand-drawn flourishes (underlines, swashes, stars) as connective decoration between elements.

### Don't

- ❌ Use a crisp, vector-perfect sans-serif for headlines — that undercuts the entire hand-lettered premise.
- ❌ Add heavy grain, scratches, or scanline noise across the whole surface — that's grunge/VHS-glitch territory, not this clean matte-slate look.
- ❌ Overpopulate the board with unrelated flat-color illustration blocks — that drifts toward folk-art-naive; keep the visual language to chalk strokes and lettering.

### Don't confuse this with…

*Commonly confused neighbors:* folk-art-naive, grunge, punk-diy.
