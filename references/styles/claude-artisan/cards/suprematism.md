# Suprematism

Slug：`suprematism`｜分类：历史平面设计｜上游年代：1913–1920s

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/suprematism.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Pure geometric abstraction floating in space
- Limited palette, often on white ground
- Feeling over representation
- Circles, rectangles, crosses, tilted planes

- 英文别名：Malevich style
- 上游所列来源：Russia (Kazimir Malevich).
- 上游参考例：Malevich 'Black Square'; 'Suprematist Composition'.（识别线索，不表示已实看或获资产授权）
- 易混风格：[constructivism](constructivism.md)、[de-stijl](de-stijl.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f7f7f5",
    "surface": "#ffffff",
    "surface-strong": "#efefec",
    "border": "#16161a",
    "text": "#16161a",
    "text-muted": "#55555c",
    "primary": "#d21f1f",
    "accent": "#1c4fa0",
    "black": "#16161a",
    "ochre": "#e0a415"
  },
  "radius": {
    "sm": "0px",
    "md": "0px",
    "lg": "0px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "none",
    "md": "none",
    "lg": "none"
  },
  "font": {
    "sans": "'Futura', 'Helvetica Neue', system-ui, sans-serif",
    "display": "'Futura', 'Helvetica Neue', sans-serif",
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
    "tilt-plane": "8deg",
    "plane-red": "var(--color-primary)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A flat, solid-color geometric plane — a rectangle or bar, never a card-shaped rounded rect — tilted a few degrees off-axis and set adrift with zero shadow, zero gradient, zero border-radius. The tilt is the only "energy" allowed; everything else stays perfectly flat, as if cut from colored paper and dropped onto a white void. Repeat the tilted-plane accent as a background motif behind nav and card, never as a one-off hero graphic.



### Defining traits

- Pure geometric abstraction floating in space
- Limited palette, often on white ground
- Feeling over representation
- Circles, rectangles, crosses, tilted planes

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Zero shadows mean interactive affordance depends entirely on border weight and color — keep the 2px black border on every clickable element so buttons don't read as flat decoration.
- The limited red/blue/ochre/black palette must still clear 4.5:1 against `--color-bg`; verify each accent color pairing individually with 当前工程的对应校验, since two of them (`--color-accent` blue, `--color-ochre`) sit close to the AA line on white.
- Reserve rotation (`--tilt-plane`) for decorative background elements only — never rotate body copy or form labels, since tilted text is measurably slower to read.



### Do

- ✅ Keep every surface perfectly flat — no shadow, no blur, no gradient fill.
- ✅ Limit the palette to black, white, and 2–3 pure hues (red/blue/ochre) system-wide.
- ✅ Use rotation sparingly and only on non-text geometric accents.

### Don't

- ❌ Add drop shadows or rounded corners "for polish" — it breaks the flat-plane logic entirely.
- ❌ Introduce a fourth or fifth accent color — Suprematism's power is restraint.
- ❌ Rotate paragraphs or form fields — tilt is for shapes, not for reading.

### Don't confuse this with…

*Commonly confused neighbors:* constructivism, de-stijl. vs constructivism: Suprematism is non-objective and feeling-driven with no political/typographic machinery; Constructivism reintroduces diagonal typography, photomontage, and propaganda function on top of the same geometric vocabulary. vs De Stijl: De Stijl locks to a strict orthogonal grid (Mondrian) with primary colors only; Suprematism's planes float off-grid and tilt freely.
