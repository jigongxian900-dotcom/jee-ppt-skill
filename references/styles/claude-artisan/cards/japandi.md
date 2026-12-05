# Japandi

Slug：`japandi`｜分类：极简、编辑与有机｜上游年代：2017–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/japandi.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Muted earthy neutrals, natural materials
- Calm, warm, functional restraint
- Handcraft imperfection (wabi-sabi)
- Negative space and balance

- 英文别名：Japanese Scandinavian
- 上游所列来源：Hybrid of Japanese wabi-sabi and Scandinavian minimalism.
- 上游参考例：Muji-adjacent interiors; premium wellness brands.（识别线索，不表示已实看或获资产授权）
- 易混风格：[scandinavian](scandinavian.md)、[zen-wabisabi](zen-wabisabi.md)、[minimalism](minimalism.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f1ece2",
    "surface": "#faf7f0",
    "surface-strong": "#e8e0d0",
    "border": "#d8cdb8",
    "text": "#2f2a22",
    "text-muted": "#6b6153",
    "primary": "#8a6b4a",
    "accent": "#7c8a6f",
    "ink": "#3d3527"
  },
  "radius": {
    "sm": "2px",
    "md": "4px",
    "lg": "6px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 2px rgba(47,42,34,0.08)",
    "md": "0 4px 10px rgba(47,42,34,0.10)",
    "lg": "0 10px 24px rgba(47,42,34,0.12)"
  },
  "font": {
    "sans": "'Zen Kaku Gothic New', 'Work Sans', system-ui, sans-serif",
    "display": "'Shippori Mincho', 'Noto Serif JP', serif",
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
    "grain": "url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='120' height='120'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2' stitchTiles='stitch'/%3E%3CfeColorMatrix type='saturate' values='0'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='0.035'/%3E%3C/svg%3E\")",
    "brush-line": "linear-gradient(90deg, var(--color-primary) 0%, var(--color-primary) 40%, transparent 40%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Nearly-flat surfaces in warm neutrals (`--color-bg` #f1ece2 through `--color-surface-strong` #e8e0d0) with barely-there radii (`--radius-sm` 2px, `--radius-md` 4px) so nothing looks digitally rounded — corners feel milled, not CSS-rounded. A single `--brush-line` accent (a horizontal rule that's 40% solid, 60% transparent, mimicking an ink brush stroke) marks section starts, and a 3.5%-opacity SVG `--grain` texture sits over flat fills so surfaces read as paper/wood rather than screen-flat vector.



### Defining traits

- Muted earthy neutrals, natural materials
- Calm, warm, functional restraint
- Handcraft imperfection (wabi-sabi)
- Negative space and balance

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- The muted palette runs close together in luminance — verify `--color-text-muted` (#6b6153) against `--color-bg` (#f1ece2) explicitly; it sits near the edge of AA at small sizes.
- The `--grain` texture must stay under ~4% opacity and never sit directly beneath body text at 1x zoom — bump it up and it starts to read as noise/dirt on-screen.
- Keep focus rings solid `--color-primary`, 2px minimum — the restrained palette means a subtle default outline can vanish against `--color-surface`.



### Do

- ✅ Let whitespace do the separating — favor `--space-8`/`--space-12` gaps over borders or shadows.
- ✅ Use `--font-display` (Shippori Mincho) sparingly, for section titles only, to keep the calm register.
- ✅ Apply `--grain` consistently across all flat surfaces so the "material" feels continuous.

### Don't

- ❌ Add drop shadows beyond `--shadow-sm`/`--shadow-md` — depth here comes from tone, not elevation.
- ❌ Introduce saturated color; the accent green and clay-brown are as bold as this palette gets.
- ❌ Round corners past `--radius-lg` (6px) — anything softer starts reading as generic "friendly SaaS," not Japandi.

### Don't confuse this with…

*Commonly confused neighbors:* scandinavian, zen-wabisabi, minimalism.
