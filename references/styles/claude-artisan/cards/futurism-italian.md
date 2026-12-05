# Futurism (Italian)

Slug：`futurism-italian`｜分类：历史平面设计｜上游年代：1909–1944

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/futurism-italian.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Words-in-freedom: explosive dynamic typography
- Speed, machines, motion lines
- Diagonal, chaotic type on the page
- Celebration of technology and energy

- 英文别名：Futurismo, parole in libertà
- 上游所列来源：Italy (Filippo Marinetti).
- 上游参考例：Marinetti 'Zang Tumb Tumb'; Fortunato Depero.（识别线索，不表示已实看或获资产授权）
- 易混风格：[constructivism](constructivism.md)、[dada](dada.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#efe6d8",
    "surface": "#f7f1e6",
    "surface-strong": "#e9ddc7",
    "border": "#171512",
    "text": "#171512",
    "text-muted": "#4c4640",
    "primary": "#c81d1d",
    "accent": "#1c1c8a"
  },
  "radius": {
    "sm": "0px",
    "md": "0px",
    "lg": "0px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "3px 3px 0 var(--color-border)",
    "md": "6px 6px 0 var(--color-border)",
    "lg": "10px 10px 0 var(--color-border)"
  },
  "font": {
    "sans": "'Futura', 'Eurostile', Arial, sans-serif",
    "display": "'Bifur', 'Anton', 'Impact', sans-serif",
    "mono": "ui-monospace, monospace"
  },
  "text": {
    "xs": "0.75rem",
    "sm": "0.875rem",
    "base": "1rem",
    "lg": "1.125rem",
    "xl": "1.5rem",
    "2xl": "2.1rem",
    "3xl": "2.9rem",
    "4xl": "4rem",
    "5xl": "5.4rem"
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
    "standard": "cubic-bezier(0.7, 0, 0.2, 1)",
    "tilt-heading": "rotate(-2.5deg)",
    "tilt-badge": "rotate(3deg)",
    "speed-lines": "repeating-linear-gradient(115deg, rgba(23,21,18,0.05) 0 2px, transparent 2px 22px)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

"Words-in-freedom" (parole in libertà): headline type and badges thrown off the horizontal at a sharp diagonal (`--tilt-heading`, `--tilt-badge`), set in a heavy condensed display face, radiating over a field of fine diagonal "speed lines" (`--speed-lines`) that suggest velocity and mechanical energy even on a static page. Every raised surface gets a hard, unblurred offset shadow — like ink printed slightly out of register — reinforcing the sense of motion-blur without any actual animation. Repeat the diagonal tilt and speed-line texture across nav, card, and badge so the whole interface reads as one propulsive composition celebrating the machine.



### Defining traits

- Words-in-freedom: explosive dynamic typography
- Speed, machines, motion lines
- Diagonal, chaotic type on the page
- Celebration of technology and energy

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Diagonal tilt (`--tilt-heading`, `--tilt-badge`) is for short headline/badge text only — rotated body copy or form labels measurably slow reading speed, so keep paragraphs and inputs perfectly level.
- The condensed, heavy display face (`--font-display`) can crowd letterforms at small sizes — never drop below `--text-lg` for anything set in it, and use `--font-sans` for any body-length text.
- Motion cues here are implied by static diagonals and speed-lines, not animation, but if you do animate the "acceleration" easing (`cubic-bezier(0.7,0,0.2,1)`) on hover/press, disable it under `prefers-reduced-motion: reduce` and swap to an instant state change.
- Verify `--color-primary` (red) and `--color-accent` (navy) against the warm parchment `--color-bg`/`--color-surface` with 当前工程的对应校验 — both were tuned for poster impact, not digital AA compliance by default.



### Do

- ✅ Reserve diagonal tilt for headlines and badges — never for body copy, labels, or table cells.
- ✅ Use the hard, unblurred offset shadow system-wide instead of soft drop shadows, to keep the "poster printed on cheap stock" feel.
- ✅ Keep navigation and form fields level and calm so the diagonal energy elsewhere doesn't compromise usability.

### Don't

- ❌ Tilt an input field, paragraph, or anything requiring sustained reading.
- ❌ Blur the offset shadows — Futurism's shadows are hard registration marks, not soft depth.
- ❌ Overuse the heaviest display weight below `--text-lg` where it becomes illegible.

### Don't confuse this with…

*Commonly confused neighbors:* constructivism, dada. vs Constructivism: Constructivism (Soviet, Rodchenko/Lissitzky) shares diagonal dynamism but serves collective political propaganda with strict geometric photomontage; Italian Futurism is individualist, celebrates speed/war/machines, and its typography is expressive "words-in-freedom" rather than rigid constructed geometry. vs Dada: Dada is contemporaneous but anti-art and absurdist, built from chance collage of found media; Futurism is sincere and propulsive — it genuinely celebrates technology and velocity rather than mocking rational composition.
