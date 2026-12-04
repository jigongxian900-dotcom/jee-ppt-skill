# Vercel Geist

Slug：`geist`｜分类：扁平与平台系统｜上游年代：2023–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/geist.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- High-contrast black/white, precise geometry
- Geist Sans/Mono, tight grid
- Subtle gradients and grain accents
- Developer-premium minimalism

- 英文别名：Geist, Vercel design
- 上游所列来源：Vercel Geist design system + Geist typeface.
- 上游参考例：Vercel.com; Next.js docs.（识别线索，不表示已实看或获资产授权）
- 易混风格：[minimalism](minimalism.md)、[shadcn-ui](shadcn-ui.md)、[bento-grid](bento-grid.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#0a0a0a",
    "surface": "#111111",
    "surface-strong": "#191919",
    "border": "#2a2a2a",
    "text": "#fafafa",
    "text-muted": "#a1a1a1",
    "primary": "#fafafa",
    "accent": "#0072f5"
  },
  "radius": {
    "sm": "6px",
    "md": "8px",
    "lg": "12px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 2px rgba(0,0,0,0.5)",
    "md": "0 4px 16px rgba(0,0,0,0.55)",
    "lg": "0 12px 32px rgba(0,0,0,0.6)"
  },
  "font": {
    "sans": "'Geist', 'Geist Sans', system-ui, -apple-system, sans-serif",
    "display": "'Geist', system-ui, sans-serif",
    "mono": "'Geist Mono', ui-monospace, monospace"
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
    "standard": "cubic-bezier(0.16, 1, 0.3, 1)",
    "hairline": "1px solid var(--color-border)",
    "grain-image": "url(\"data:image/svg+xml"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Near-pure black (`#0a0a0a`) surfaces built up in three tight steps (`--color-bg` → `--color-surface` → `--color-surface-strong`), separated only by 1px hairline borders (`--color-border`) and a faint SVG grain texture (`--grain-image`) — no gradients, no glow, just precise geometric type in Geist Sans/Mono. The hairline is the primary structural device; depth comes from tone-stepping, not shadow.



### Defining traits

- High-contrast black/white, precise geometry
- Geist Sans/Mono, tight grid
- Subtle gradients and grain accents
- Developer-premium minimalism

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- The three near-black tone steps (`bg`/`surface`/`surface-strong`) are visually subtle — never rely on tone alone to signal state; pair with the `--hairline` border or an icon.
- `--color-text-muted` (#a1a1a1) on `--color-surface` sits near the AA boundary for small text — verify with 当前工程的对应校验 before shipping body copy at that pairing.
- The grain overlay must stay decorative (`pointer-events: none`, low opacity) and never applied behind small text, where it can degrade legibility further.



### Do

- ✅ Build depth from tone-stepping + hairlines, not drop shadows or color.
- ✅ Use `--color-accent` blue as the only saturated color in the interface, reserved for links/primary actions.
- ✅ Keep grain texture subtle and consistent — one texture recipe reused everywhere, never varied per component.

### Don't

- ❌ Add colorful gradients or glows — Geist's restraint is the signature, not an accident.
- ❌ Use pure `#000000`/`#ffffff` — the whole palette is deliberately off-black/off-white.
- ❌ Skip the hairline border on "flat" components — without it, tone-stepped surfaces blend together.

### Don't confuse this with…

*Commonly confused neighbors:* minimalism, shadcn-ui, bento-grid.
