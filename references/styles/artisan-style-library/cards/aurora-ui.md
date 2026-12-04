# Aurora UI

Slug：`aurora-ui`｜分类：拟物与触感｜上游年代：2020–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/aurora-ui.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Large soft blurred color blobs behind content
- Aurora-like overlapping gradients
- Often paired with glass surfaces
- Dark backgrounds with luminous color washes

- 英文别名：gradient glow, aurora gradients
- 上游所列来源：Popularized ~2020 across product marketing sites (Stripe-influenced).
- 上游参考例：Stripe landing pages; many AI startup sites (2023–2024).（识别线索，不表示已实看或获资产授权）
- 易混风格：[glassmorphism](glassmorphism.md)、[mesh-gradient](mesh-gradient.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#080b1a",
    "bg-gradient-a": "#0d2b4e",
    "bg-gradient-b": "#1a0f3d",
    "surface": "rgba(255, 255, 255, 0.06)",
    "surface-strong": "rgba(255, 255, 255, 0.12)",
    "border": "rgba(255, 255, 255, 0.14)",
    "text": "#f4f6ff",
    "text-muted": "rgba(244, 246, 255, 0.7)",
    "primary": "#6ee7ff",
    "accent": "#b98bff",
    "glow-a": "#33e6b0"
  },
  "radius": {
    "sm": "10px",
    "md": "16px",
    "lg": "22px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 4px 16px rgba(0,0,0,0.3)",
    "md": "0 10px 32px rgba(0,0,0,0.4)",
    "lg": "0 20px 56px rgba(0,0,0,0.5)"
  },
  "blur": {
    "backdrop": "20px"
  },
  "font": {
    "sans": "'Inter', system-ui, -apple-system, sans-serif",
    "display": "'Inter', system-ui, sans-serif",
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
    "standard": "cubic-bezier(0.2, 0, 0, 1)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Large, soft, blurred color blobs (`--color-glow-a`, `--color-primary`, `--color-accent`) glow behind a near-black canvas, overlapping like a real aurora; content sits on minimal glass surfaces so the color wash reads through the edges. The glow is positioned, not centered — asymmetric placement plus heavy blur (`--blur-backdrop`) is what separates this from a flat gradient hero.



### Defining traits

- Large soft blurred color blobs behind content
- Aurora-like overlapping gradients
- Often paired with glass surfaces
- Dark backgrounds with luminous color washes

### Accessibility corrections (required)

- The glow gradients sit behind text at low opacity by design — verify `--color-text` over the busiest part of `--bg-image` still passes contrast with 当前工程的对应校验, and add a `--color-bg` floor tint behind any dense text block.
- Animated drifting blobs must respect `prefers-reduced-motion: reduce` — freeze them to a static position.
- Don't rely on hue alone (glow-a vs primary vs accent) to distinguish interactive states; pair with shape/label changes for colorblind users.



### Do

- ✅ Keep the aurora glow confined to 2–3 large, softly overlapping shapes — more reads as noise.
- ✅ Use glass surfaces (`--color-surface`) so the glow visibly transmits through card edges.
- ✅ Reserve full-saturation color for text/icons; keep background glow at low opacity.

### Don't

- ❌ Put the aurora glow directly behind dense body copy or tables.
- ❌ Use more than one accent hue per glow cluster — it turns muddy fast.
- ❌ Forget the reduced-motion fallback if blobs animate.

### Don't confuse this with…

*Commonly confused neighbors:* glassmorphism, mesh-gradient.
