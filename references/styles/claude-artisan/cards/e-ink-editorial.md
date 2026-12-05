# E-Ink Editorial

Slug：`e-ink-editorial`｜分类：扁平与平台系统｜上游年代：2000s-present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/e-ink-editorial.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Near-monochrome charcoal on warm e-paper
- Crisp hairlines, labels, and reading-first hierarchy
- No decorative shadows, transparency, or color-dependent meaning

- 英文别名：e-ink UI, paper display editorial
- 上游所列来源：Reflective e-paper displays and newspaper design: a monochrome interface designed for durable reading, not luminous spectacle.
- 上游参考例：E-reader interfaces, newsroom dashboards, and legible long-form editorial systems.（识别线索，不表示已实看或获资产授权）
- 易混风格：[monochrome](monochrome.md)、[editorial-layout](editorial-layout.md)、[raw-html](raw-html.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#e7e5dc",
    "surface": "#f2f0e7",
    "surface-2": "#d5d3ca",
    "text": "#22221f",
    "text-muted": "#62615b",
    "primary": "#22221f",
    "accent": "#59574f",
    "inverted": "#f2f0e7"
  },
  "radius": {
    "sm": "0",
    "md": "0",
    "lg": "0",
    "pill": "999px"
  },
  "shadow": {
    "line": "0 1px 0 #22221f",
    "none": "none"
  },
  "blur": {},
  "font": {
    "sans": "Arial, Helvetica, sans-serif",
    "display": "Georgia, serif",
    "mono": "'Courier New', monospace"
  },
  "text": {
    "xs": ".75rem",
    "sm": ".875rem",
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
    "standard": "cubic-bezier(.2,.8,.2,1)"
  },
  "extra": {
    "dither": "repeating-linear-gradient(45deg, rgba(34,34,31,.045) 0 1px, transparent 1px 4px)"
  }
}
```

## 上游风格机制与纠偏

### Signature system

Near-monochrome charcoal on warm e-paper. Crisp hairlines, labels, and reading-first hierarchy. No decorative shadows, transparency, or color-dependent meaning. The component library repeats this language across navigation, actions, fields, cards, and status rather than using it as a one-off hero decoration.

### Accessibility corrections

- Verify every body-text pairing with 当前工程的对应校验; this palette should not rely on texture, decoration, or saturation for legibility.
- Keep visible keyboard focus on every interactive element and retain it against the style's busiest background treatment.
- Respect `prefers-reduced-motion`; decorative movement must pause or collapse to a static state.
- Use semantic headings, buttons, form labels, and status text before applying any visual treatment.

### Do

- Repeat the signature move throughout relevant components so the style reads as a system.
- Use the starter theme as the first source for color, spacing, and interaction values.
- Keep body copy on the most stable surface in the palette.

### Do not

- Add unrelated gradients, glass, or soft shadows that conflict with the style's visual grammar.
- Turn every component into a decorative artifact; interaction and reading still lead.
- Remove focus, labels, or disabled-state clarity for the sake of the look.

### Distinguish from adjacent styles

Do not confuse E-Ink Editorial with monochrome, editorial-layout, raw-html. Its defining difference is: near-monochrome charcoal on warm e-paper.
