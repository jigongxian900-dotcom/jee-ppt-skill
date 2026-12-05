# Airbrush / 70s-80s Illustration

Slug：`airbrush`｜分类：纹理、材料与渲染｜上游年代：1970s–1980s

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/airbrush.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Smooth gradient shading and soft glows
- Chrome, lasers, fantasy sci-fi scenes
- Highly polished rendered surfaces
- Retro album/poster illustration

- 英文别名：airbrushed, van art
- 上游所列来源：Airbrush illustration golden age (sci-fi/van art).
- 上游参考例：70s-80s sci-fi paperback covers; van murals.（识别线索，不表示已实看或获资产授权）
- 易混风格：[synthwave](synthwave.md)、[chrome-metal](chrome-metal.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#1a0f2e",
    "surface": "#2b1b3d",
    "surface-strong": "#3d2554",
    "border": "#6b4a8a",
    "text": "#fdf3e7",
    "text-muted": "rgba(253, 243, 231, 0.72)",
    "primary": "#ff6b35",
    "accent": "#ff2e88",
    "chrome": "#cbd5e1"
  },
  "radius": {
    "sm": "8px",
    "md": "16px",
    "lg": "32px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 10px rgba(255,107,53,0.25)",
    "md": "0 10px 30px rgba(255,46,136,0.28)",
    "lg": "0 24px 60px rgba(255,107,53,0.3)"
  },
  "font": {
    "sans": "'Avenir Next', 'Century Gothic', system-ui, sans-serif",
    "display": "'Eurostile', 'Century Gothic', sans-serif",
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
    "standard": "cubic-bezier(0.3, 0, 0.15, 1)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Smooth, sourceless radial gradients that fake airbrush shading: every raised surface gets a soft glow blooming from one corner (`--color-primary` → `--color-accent`), oversized soft radii, and diffuse warm-hued shadows instead of hard drop shadows. Nothing is flat — every surface looks like it was rendered with a spray gun and a stencil.



### Defining traits

- Smooth gradient shading and soft glows
- Chrome, lasers, fantasy sci-fi scenes
- Highly polished rendered surfaces
- Retro album/poster illustration

### Accessibility corrections (required)

- Gradient-filled buttons can wash out contrast at the fade edge — check the lightest region of `--glow-fill` against `--color-text` with 当前工程的对应校验, not just the deepest hue.
- Soft diffuse shadows are not enough for focus visibility — add a solid 2px `--color-chrome` or `--color-accent` outline on `:focus-visible`.
- Keep dense body copy on flat `--color-surface`, never directly on the `--glow-fill` gradient, so text doesn't cross a shifting-contrast background.



### Do

- ✅ Let every hero surface bloom from one gradient light source, consistently positioned.
- ✅ Use generous, soft radii — hard corners break the airbrushed illusion.
- ✅ Reserve `--color-chrome` for structural accents (dividers, knobs) to sell the "polished metal" contrast.

### Don't

- ❌ Don't flatten fills to solid color — the gradient glow is the entire signature move.
- ❌ Don't stack more than one glow direction per surface; it reads as noisy, not airbrushed.
- ❌ Don't use hard, sharp-edged shadows — they belong to a different (brutalist/skeuomorphic) style family.

### Don't confuse this with…

*Commonly confused neighbors:* synthwave, chrome-metal.
