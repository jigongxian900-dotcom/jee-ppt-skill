# Grainy Gradient

Slug：`gradient-noise`｜分类：纹理、材料与渲染｜上游年代：2021–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/gradient-noise.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Smooth color gradient overlaid with fine grain
- Reduces banding, adds tactility
- Soft dreamy color fields
- Premium editorial feel

- 英文别名：noise gradient, grainy gradient
- 上游所列来源：Adding grain to smooth gradients for depth.
- 上游参考例：Vercel/Linear backgrounds; A24-style sites.（识别线索，不表示已实看或获资产授权）
- 易混风格：[mesh-gradient](mesh-gradient.md)、[film-grain](film-grain.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#1c1626",
    "surface": "#241d31",
    "surface-strong": "#2e2540",
    "border": "rgba(255,255,255,0.10)",
    "text": "#f4f1f8",
    "text-muted": "#b8aec7",
    "primary": "#ff8a5c",
    "accent": "#7c6cf0",
    "grad-a": "#2a1b3d",
    "grad-b": "#6b3fa0",
    "grad-c": "#ff8a5c"
  },
  "radius": {
    "sm": "8px",
    "md": "14px",
    "lg": "22px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 3px 10px rgba(0,0,0,0.25)",
    "md": "0 10px 30px rgba(0,0,0,0.35)",
    "lg": "0 24px 60px rgba(0,0,0,0.45)"
  },
  "font": {
    "sans": "'Inter', system-ui, -apple-system, sans-serif",
    "display": "'Söhne', 'Inter', system-ui, sans-serif",
    "mono": "'JetBrains Mono', ui-monospace, monospace"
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
    "standard": "cubic-bezier(0.2, 0, 0, 1)",
    "bg-image": "radial-gradient(120% 90% at 15% -10%, var(--color-grad-c) 0%, var(--color-grad-b) 45%, var(--color-grad-a) 100%)",
    "grain-svg": "url(\"data:image/svg+xml"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A soft multi-stop radial gradient (`--bg-image`) fills the page, then an SVG `feTurbulence`-generated noise layer (`--grain-svg`) is composited on top at `mix-blend-mode: overlay` — on every surface that carries the gradient, not just the page background — to kill banding and give the color field a tactile, filmic texture instead of a flat digital gradient.



### Defining traits

- Smooth color gradient overlaid with fine grain
- Reduces banding, adds tactility
- Soft dreamy color fields
- Premium editorial feel

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Never set body text directly over the raw `--bg-image` gradient without a flat text-safe zone or scrim — gradient contrast varies across its stops and will fail in the darker/lighter regions.
- Respect `prefers-reduced-motion: reduce` for any animated gradient-shift or grain-shimmer effect — replace with a static frame.
- Keep `--grain-svg` opacity low (≤0.35 as tokened) and never layer it directly under small text — noise reduces edge crispness of glyphs.



### Do

- ✅ Pair every gradient surface with the same `--grain-svg` overlay — a gradient without grain looks like a different, unfinished style.
- ✅ Keep dense text (tables, forms) on flat, grain-only surfaces.
- ✅ Use soft, wide gradient stops — abrupt color transitions defeat the "dreamy" quality.

### Don't

- ❌ Apply hard-edged gradients with only 2 stops and no grain.
- ❌ Overdo grain opacity so it reads as static/noise rather than texture.
- ❌ Put body copy directly on the raw gradient with no contrast safeguard.

### Don't confuse this with…

*Commonly confused neighbors:* mesh-gradient, film-grain.
