# shadcn/ui (New York)

Slug：`shadcn-ui`｜分类：扁平与平台系统｜上游年代：2023–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/shadcn-ui.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Neutral, refined, subtle borders and rings
- Small radius (0.5rem), muted zinc/slate palette
- Accessible Radix primitives
- Understated developer-favorite polish

- 英文别名：shadcn, new-york style, radix + tailwind
- 上游所列来源：shadcn/ui (Radix + Tailwind) by shadcn; default of countless 2023+ apps.
- 上游参考例：shadcn/ui showcase; Vercel/Cal.com-style apps.（识别线索，不表示已实看或获资产授权）
- 易混风格：[minimalism](minimalism.md)、[geist](geist.md)、[linear-dark](linear-dark.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#ffffff",
    "surface": "#ffffff",
    "surface-strong": "#f4f4f5",
    "border": "#e4e4e7",
    "text": "#09090b",
    "text-muted": "#71717a",
    "primary": "#18181b",
    "accent": "#2563eb",
    "ring": "#a1a1aa"
  },
  "radius": {
    "sm": "0.375rem",
    "md": "0.5rem",
    "lg": "0.75rem",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 2px rgba(0,0,0,0.04)",
    "md": "0 1px 3px rgba(0,0,0,0.08), 0 1px 2px rgba(0,0,0,0.04)",
    "lg": "0 10px 15px rgba(0,0,0,0.08), 0 4px 6px rgba(0,0,0,0.05)"
  },
  "font": {
    "sans": "'Geist', 'Inter', system-ui, -apple-system, sans-serif",
    "display": "'Geist', 'Inter', system-ui, sans-serif",
    "mono": "'Geist Mono', ui-monospace, 'SFMono-Regular', monospace"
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
    "standard": "cubic-bezier(0.16, 1, 0.3, 1)"
  },
  "extra": {
    "ring-offset": "0 0 0 2px var(--color-bg)",
    "ring": "0 0 0 4px color-mix(in srgb, var(--color-ring) 35%, transparent)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A restrained zinc-neutral palette with one small consistent radius (`--radius-md: 0.5rem`) everywhere, a hairline `--color-border` on every surface, and a soft double-layer focus ring (`--ring` + `--ring-offset`) built from `color-mix`. Nothing shouts — the discipline is the point: every primitive uses the exact same border weight, radius, and ring recipe.



### Defining traits

- Neutral, refined, subtle borders and rings
- Small radius (0.5rem), muted zinc/slate palette
- Accessible Radix primitives
- Understated developer-favorite polish

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Because the palette is intentionally low-saturation, verify `--color-text-muted` on `--color-surface-strong` still clears 4.5:1 — muted-on-muted is the most common shadcn contrast failure.
- Never drop the two-layer focus ring (`--ring-offset` + `--ring`) — a single thin ring is easy to miss against the near-white background.
- Keep disabled-state opacity high enough (≥ 0.5 combined with the border) that disabled controls remain distinguishable from active ones without relying on color alone.



### Do

- ✅ Keep radius, border weight, and ring recipe identical across every primitive — consistency is the whole aesthetic.
- ✅ Use `--color-accent` (blue) sparingly, only for links/informational states, never as a dominant fill.
- ✅ Lean on `--shadow-sm`/`--shadow-md` restraint — most surfaces need only a border, not a shadow.

### Don't

- ❌ Introduce a second radius scale or a rounder "friendly" button — the flat 0.5rem discipline is load-bearing.
- ❌ Add saturated gradients or glows — this style is defined by its absence of decoration.
- ❌ Skip the focus-ring offset — a ring with no offset gap looks like a glitch, not a focus state.

### Don't confuse this with…

*Commonly confused neighbors:* minimalism, geist, linear-dark.
