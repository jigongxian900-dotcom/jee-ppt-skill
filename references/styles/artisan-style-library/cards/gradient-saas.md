# Modern Gradient SaaS

Slug：`gradient-saas`｜分类：扁平与平台系统｜上游年代：2019–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/gradient-saas.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Vibrant gradient hero + soft blurred blobs
- Rounded cards, subtle shadows, gradient buttons
- Friendly geometric sans
- Optimistic, clean, conversion-focused

- 英文别名：startup gradient, SaaS landing
- 上游所列来源：Ubiquitous startup landing-page look.
- 上游参考例：Countless YC/startup landing pages.（识别线索，不表示已实看或获资产授权）
- 易混风格：[aurora-ui](aurora-ui.md)、[corporate-memphis](corporate-memphis.md)、[mesh-gradient](mesh-gradient.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#ffffff",
    "surface": "#ffffff",
    "surface-strong": "#f5f4ff",
    "border": "#e6e3fb",
    "text": "#1a1533",
    "text-muted": "#635f7a",
    "primary": "#6d5bf6",
    "accent": "#ff6fa5",
    "blob-a": "#8b7bff",
    "blob-b": "#ff9ac2",
    "blob-c": "#6fe3ff"
  },
  "radius": {
    "sm": "10px",
    "md": "16px",
    "lg": "24px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 8px rgba(109,91,246,0.08)",
    "md": "0 10px 30px rgba(109,91,246,0.14)",
    "lg": "0 24px 60px rgba(109,91,246,0.20)"
  },
  "font": {
    "sans": "'Manrope', 'Inter', system-ui, sans-serif",
    "display": "'Manrope', 'Inter', system-ui, sans-serif",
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
    "btn-gradient": "linear-gradient(120deg, var(--color-primary), var(--color-accent))"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Soft blurred color blobs (`--blob-a`, `--blob-b`, `--blob-c` in violet/pink/cyan) floating behind a clean white canvas, with every primary CTA carrying a two-stop `--btn-gradient` (violet → pink) instead of a flat fill. Cards stay crisp white with tinted purple shadows (`rgba(109,91,246,...)`) so even the elevation reads on-brand.



### Defining traits

- Vibrant gradient hero + soft blurred blobs
- Rounded cards, subtle shadows, gradient buttons
- Friendly geometric sans
- Optimistic, clean, conversion-focused

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- White text on `--btn-gradient` must be checked at both gradient stops (violet and pink) — pick a text color/weight that clears contrast against the lighter stop, since gradients are only as accessible as their weakest point.
- Blurred background blobs must stay decorative and behind all text-bearing surfaces (`z-index` below cards) — never let hero copy sit directly on unblurred blob color without a white/near-white panel beneath it.
- Verify `--color-text-muted` (#635f7a) on `--color-surface-strong` (pale lavender) still passes 4.5:1 — pastel-on-pastel is a common failure mode here.



### Do

- ✅ Keep the gradient confined to CTAs, hero blobs, and progress indicators — not every surface.
- ✅ Let white/near-white cards do the heavy lifting for content; the gradient is atmosphere, not substance.
- ✅ Tint shadows toward the primary color instead of neutral gray for cohesion.

### Don't

- ❌ Put the full `--btn-gradient` behind body text — reserve it for short CTA labels.
- ❌ Stack more than 2–3 blurred blobs in one viewport — it turns "optimistic" into "muddy." 
- ❌ Use sharp, non-blurred gradient shapes — the softness of the blur is what reads as friendly rather than aggressive.

### Don't confuse this with…

*Commonly confused neighbors:* aurora-ui, corporate-memphis, mesh-gradient.
