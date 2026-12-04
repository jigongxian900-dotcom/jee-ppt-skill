# Dada

Slug：`dada`｜分类：历史平面设计｜上游年代：1916–1924

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/dada.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Photomontage and chance composition
- Ransom-note mixed typography
- Anti-art, absurd, provocative
- Collage of found media

- 英文别名：Dadaism
- 上游所列来源：Zurich (Cabaret Voltaire), Berlin, NY (Tzara, Höch, Heartfield).
- 上游参考例：Hannah Höch photomontages; Heartfield political montage.（识别线索，不表示已实看或获资产授权）
- 易混风格：[dadaist-web](dadaist-web.md)、[punk-zine](punk-zine.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#eae4d6",
    "surface": "#f5f1e6",
    "surface-strong": "#ded4b8",
    "border": "#16151a",
    "text": "#16151a",
    "text-muted": "#4a473f",
    "primary": "#c21807",
    "accent": "#e8b700",
    "newsprint": "rgba(22, 21, 26, 0.06)"
  },
  "radius": {
    "sm": "0px",
    "md": "0px",
    "lg": "0px",
    "pill": "0px"
  },
  "shadow": {
    "sm": "2px 2px 0 var(--color-border)",
    "md": "4px 3px 0 var(--color-border)",
    "lg": "6px 5px 0 var(--color-border)"
  },
  "font": {
    "sans": "'Courier New', ui-monospace, monospace",
    "display": "'Times New Roman', Georgia, serif",
    "stencil": "'Arial Black', Impact, sans-serif",
    "mono": "'Courier New', ui-monospace, monospace"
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
    "standard": "linear"
  },
  "extra": {
    "tear-rotate-a": "rotate(-1.4deg)",
    "tear-rotate-b": "rotate(0.9deg)",
    "newsprint-texture": "repeating-linear-gradient(115deg, var(--color-newsprint) 0 2px, transparent 2px 5px)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Ransom-note typography — three or four clashing type families forced onto one label (monospace, serif, stencil display) — stacked on a "torn paper" rectangle that's rotated a couple degrees off true, sitting over a faint repeating newsprint-hatch texture, with a hard offset shadow (no blur) instead of a soft one. It should look assembled from scraps of found print material by chance rather than drawn by a single hand. Repeat the torn-and-rotated treatment on every surface so the whole interface reads as one cut-up composition, not a single ironic accent.



### Defining traits

- Photomontage and chance composition
- Ransom-note mixed typography
- Anti-art, absurd, provocative
- Collage of found media

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Ransom-note type mixing must stop at headlines, badges, and buttons — never mix three fonts inside one sentence of body copy or form instructions; keep paragraphs in a single legible face (`--font-sans`).
- Rotation (`--tear-rotate-a/b`) should never exceed a couple degrees and must never be applied to input fields or anything the user needs to read character-by-character while typing.
- `--color-primary` (a strong red) and `--color-accent` (ochre) on the warm `--color-bg`/`--color-surface` tones both need contrast verification — run 当前工程的对应校验 on every text/fill pairing before shipping, since Dada's deliberately "found" palette wasn't designed for accessibility.
- Keep the `--newsprint-texture` hatch at very low opacity behind any text block, or move text off the texture entirely onto a flat `--color-surface` patch.



### Do

- ✅ Mix 2–3 clashing type families (stencil, serif, monospace) across chrome elements, never within one line of body text.
- ✅ Keep rotation small and inconsistent per-element — no two torn scraps should tilt identically.
- ✅ Use hard offset shadows (`--shadow-sm/md/lg`) everywhere instead of blurred ones, to keep the cut-paper feel.

### Don't

- ❌ Rotate or ransom-note-mix an input field, form label, or any text the user must read precisely.
- ❌ Let the newsprint texture sit directly under body text at full strength.
- ❌ Round any corner — Dada's torn-paper edges are always straight, just off-axis.

### Don't confuse this with…

*Commonly confused neighbors:* dadaist-web, punk-zine. vs dadaist-web: dadaist-web pushes the same chance/collage logic into deliberately broken web-native chrome (overlapping z-index, glitch cursors, marquee text); this spec stays print-collage rooted — torn paper, typewriter type, rubber stamps. vs punk-zine: punk zine culture is a direct descendant (photocopier grain, cut-and-tape lettering) but is explicitly anti-establishment/DIY in tone; Dada is earlier, more absurdist and philosophical (anti-art as protest against WWI-era rationalism) than punk's anti-authority stance.
