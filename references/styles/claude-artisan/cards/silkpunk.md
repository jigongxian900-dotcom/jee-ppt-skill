# Silkpunk

Slug：`silkpunk`｜分类：复古未来主义｜上游年代：2015–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/silkpunk.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Bamboo, silk, paper, lacquer materials
- Organic bio-mechanics (airships, kites)
- Classical Chinese/Asian motifs
- Elegant, flowing, nature-integrated tech

- 英文别名：East-Asian retrofuturism
- 上游所列来源：Coined by Ken Liu; East-Asian-inspired bio/mechanical tech.
- 上游参考例：Ken Liu 'The Grace of Kings'.（识别线索，不表示已实看或获资产授权）
- 易混风格：[steampunk](steampunk.md)、[biopunk](biopunk.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f3ead9",
    "surface": "#faf6ec",
    "surface-strong": "#ece0c6",
    "border": "#cbb98c",
    "text": "#2b241c",
    "text-muted": "#6c5f4c",
    "primary": "#a3282c",
    "accent": "#4f7a67",
    "lacquer": "#7a1518"
  },
  "radius": {
    "sm": "4px",
    "md": "14px",
    "lg": "32px 8px 32px 8px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 6px rgba(43, 36, 28, 0.12)",
    "md": "0 8px 18px rgba(43, 36, 28, 0.14)",
    "lg": "0 18px 36px rgba(43, 36, 28, 0.16)"
  },
  "font": {
    "sans": "'Noto Sans SC', 'Noto Sans', system-ui, sans-serif",
    "display": "'Noto Serif SC', 'Songti SC', Georgia, serif",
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
    "standard": "cubic-bezier(0.22, 1, 0.36, 1)"
  },
  "extra": {
    "lacquer-bar": "4px solid var(--color-lacquer)",
    "silk-sheen": "linear-gradient(120deg, rgba(255,255,255,0.5) 0%, rgba(255,255,255,0) 30%, rgba(255,255,255,0.25) 55%, rgba(255,255,255,0) 80%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A diagonal silk-sheen highlight (`--silk-sheen`, a soft translucent band swept across the surface) layered over warm paper/lacquer tones, with asymmetric radii (`--radius-lg: 32px 8px 32px 8px`) that evoke a folded kite or lacquered box rather than a uniform rounded rectangle. A 4px lacquer-red bar (`--lacquer-bar`) marks primary emphasis, like a painted seal.



### Defining traits

- Bamboo, silk, paper, lacquer materials
- Organic bio-mechanics (airships, kites)
- Classical Chinese/Asian motifs
- Elegant, flowing, nature-integrated tech

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- The warm paper-on-paper palette (`--color-bg` vs `--color-surface-strong`) needs contrast verification — default body text to `--color-text` on `--color-surface`.
- `--silk-sheen` is an animated/gradient overlay — respect `prefers-reduced-motion` by freezing or removing the sweep animation, and ensure it never reduces text contrast where it crosses a text block.
- Asymmetric radii (`--radius-lg`) can visually imply direction/hierarchy unintentionally — keep the same fold orientation across all cards for consistency, not mirrored at random.



### Do

- ✅ Keep the asymmetric fold radius consistent in orientation across every card-like surface.
- ✅ Use the lacquer-red bar sparingly as a seal/emphasis mark, not a full-surface fill.
- ✅ Let the silk sheen stay subtle and diagonal — a whisper of light, not a visible stripe.

### Don't

- ❌ Symmetrize the radius into a plain rounded rectangle — the asymmetry is the signature.
- ❌ Overuse jade/lacquer together at full saturation in the same component — let one lead.
- ❌ Apply the sheen animation without a reduced-motion fallback.

### Don't confuse this with…

*Commonly confused neighbors:* steampunk, biopunk.
