# Vienna Secession

Slug：`vienna-secession`｜分类：历史平面设计｜上游年代：1897–1905

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/vienna-secession.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Geometric grids of squares married to ornament
- Gold leaf, decorative symbolism
- Custom geometric lettering
- Bridge between Art Nouveau and Deco

- 英文别名：Secessionist, Wiener Werkstätte
- 上游所列来源：Vienna (Gustav Klimt, Koloman Moser, Josef Hoffmann).
- 上游参考例：Klimt Beethoven Frieze; Ver Sacrum journal.（识别线索，不表示已实看或获资产授权）
- 易混风格：[art-nouveau](art-nouveau.md)、[art-deco](art-deco.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f2ede1",
    "surface": "#ffffff",
    "surface-strong": "#e9e1cd",
    "border": "#1a1a1a",
    "text": "#1a1a1a",
    "text-muted": "#5c5647",
    "primary": "#b8942f",
    "accent": "#6b1f2a",
    "violet": "#4b3a63"
  },
  "radius": {
    "sm": "0px",
    "md": "0px",
    "lg": "0px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 0 rgba(26,26,26,0.2)",
    "md": "0 2px 0 rgba(26,26,26,0.25)",
    "lg": "0 4px 0 rgba(26,26,26,0.3)"
  },
  "font": {
    "sans": "'Josefin Sans', 'Century Gothic', sans-serif",
    "display": "'Cinzel', 'Josefin Sans', serif",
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
    "standard": "cubic-bezier(0.4, 0, 0.2, 1)"
  },
  "extra": {
    "grid-squares": "repeating-linear-gradient(90deg, var(--color-primary) 0 6px, transparent 6px 18px)",
    "gold-border": "4px solid var(--color-primary)",
    "square-corner": "10px"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A thin repeating row of small gold squares (`--grid-squares`) run as a border band along the top or bottom edge of every surface — a direct UI translation of Hoffmann's checkerboard grids and the gold-square friezes in Klimt's Beethoven Frieze and the *Ver Sacrum* journal mastheads. Everything sits on sharp `--radius-sm: 0px` corners with heavy 2px black rules, so the gold-square band reads as jewelry laid on a stark geometric frame rather than as decoration for its own sake — the bridge between Art Nouveau's organic line and Deco's coming rigor.



### Defining traits

- Geometric grids of squares married to ornament
- Gold leaf, decorative symbolism
- Custom geometric lettering
- Bridge between Art Nouveau and Deco

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- `--color-primary` gold reads beautifully as an ornament band but fails contrast as body text on `--color-bg` or `--color-surface` — reserve it for borders, fills, and short labels, and verify any text use with 当前工程的对应校验.
- The all-flat `0 Xpx 0` shadow system doubles as a state cue (offset grows on hover/active) — since it carries no blur or color shift, pair it with a genuine `outline`/border-color change so state isn't conveyed by shadow alone.
- Keep `--font-display` (Cinzel, a geometric serif) to short headline/label use; body and form copy stays in `--font-sans` (Josefin Sans) at `--text-base` or larger, since Cinzel's wide letterforms slow reading at small sizes.
- The `--grid-squares` checkerboard band must remain a fixed-height edge strip and never run behind body text or form fields — verify with 当前工程的对应校验 if it ever sits near text.



### Do

- ✅ Repeat the `--grid-squares` gold-square band on the same edge (top or bottom) across nav, card, and modal for a consistent grid rhythm.
- ✅ Keep every corner at `--radius-sm: 0px` — the sharp square is as core to the identity as the gold.
- ✅ Use the flat offset shadow system (`0 Xpx 0`, no blur) consistently instead of soft drop shadows.

### Don't

- ❌ Round any corner — even slightly — it breaks the grid-geometry language immediately.
- ❌ Set body text in gold (`--color-primary`) or in the Cinzel display face.
- ❌ Add blur to any shadow; Vienna Secession shadows are always flat, hard-edged offsets.

### Don't confuse this with…

*Commonly confused neighbors:* art-nouveau, art-deco.

vs art-nouveau: Art Nouveau (its French/Belgian contemporary) commits fully to organic whiplash curves; Vienna Secession, as the Austrian break-off, deliberately reins that curve in with a strict geometric grid of squares — ornament disciplined by structure. vs art-deco: Art Deco (its successor, c. 1920s-30s) fully commits to the geometric grid and drops the figurative/symbolic ornament; Vienna Secession is the transitional half-step where Klimt's gold symbolism and Hoffmann's grid still coexist.
