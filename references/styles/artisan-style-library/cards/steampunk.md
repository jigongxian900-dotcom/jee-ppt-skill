# Steampunk

Slug：`steampunk`｜分类：复古未来主义｜上游年代：1980s–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/steampunk.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Brass, copper, wood, leather materials
- Exposed gears, cogs, rivets, pipes, gauges
- Ornate Victorian serif type and filigree
- Analog steam-powered anachronistic tech

- 英文别名：Victorian sci-fi, gaslamp
- 上游所列来源：Coined 1987 (K.W. Jeter); Victorian-era speculative tech.
- 上游参考例：The Difference Engine; Wild Wild West; BioShock Infinite-adjacent.（识别线索，不表示已实看或获资产授权）
- 易混风格：[dieselpunk](dieselpunk.md)、[victorian](victorian.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#241b12",
    "surface": "#34281a",
    "surface-strong": "#422f1c",
    "border": "#8a6a3a",
    "text": "#f2e2c4",
    "text-muted": "#cbb188",
    "primary": "#b5762b",
    "accent": "#7a9e8e",
    "brass": "#c99a3d",
    "rivet": "#5a4326"
  },
  "radius": {
    "sm": "3px",
    "md": "6px",
    "lg": "10px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 4px rgba(0,0,0,0.4)",
    "md": "0 6px 14px rgba(0,0,0,0.5)",
    "lg": "0 14px 30px rgba(0,0,0,0.55)",
    "bevel": "inset 0 1px 0 rgba(255,229,173,0.25), inset 0 -2px 3px rgba(0,0,0,0.5)"
  },
  "font": {
    "sans": "'Rockwell', 'Roboto Slab', Georgia, serif",
    "display": "'Playfair Display', 'Old Standard TT', 'Georgia', serif",
    "mono": "'Courier Prime', ui-monospace, monospace"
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
    "brass-sheen": "linear-gradient(160deg, #e0b563, var(--color-brass) 50%, #8f6a2a)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Brass-and-leather machinery treated as architecture: every raised surface gets a `--brass-sheen` metallic gradient edge, a riveted border, and a hard inset bevel (`--shadow-bevel`) that reads like stamped metal plating, not flat color. Ornate serif display type sits over a dark mahogany/tobacco surface as if engraved on a brass plaque.



### Defining traits

- Brass, copper, wood, leather materials
- Exposed gears, cogs, rivets, pipes, gauges
- Ornate Victorian serif type and filigree
- Analog steam-powered anachronistic tech

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- The dark tobacco/brass palette is low-key by design — verify `--color-text-muted` on `--color-surface` still clears body-text contrast, not just headline contrast.
- Ornate display serifs (`--font-display`) get illegible at small sizes and in filigree-heavy headers — cap their use to headings ≥ `--text-xl` and use `--font-sans` for body copy.
- Bevel/inset shadows can visually hide focus rings — always pair focus with a solid `--color-accent` outline, not just a shadow shift.



### Do

- ✅ Treat every raised surface as stamped or cast metal — bevel, rivets, sheen.
- ✅ Reserve ornate display type for headings; keep body text in a readable slab/serif.
- ✅ Use verdigris (`--color-accent`) sparingly as the "aged copper" counterpoint to brass.

### Don't

- ❌ Flatten the bevel shadows into plain drop shadows — that loses the machined-metal read.
- ❌ Set long paragraphs in the filigree display font.
- ❌ Mix in glossy/plastic gradients — everything should read as forged or oxidized metal, wood, or leather.

### Don't confuse this with…

*Commonly confused neighbors:* dieselpunk, victorian.

vs dieselpunk: steampunk is ornate brass/copper Victorian clockwork (rounded, filigreed); dieselpunk is blunt riveted steel interwar machine-age (angular, stenciled). vs victorian: victorian is the historical decorative style itself; steampunk fictionalizes it with visible mechanical technology.
