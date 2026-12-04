# Base Web

Slug：`base-web`｜分类：扁平与平台系统｜上游年代：2018–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/base-web.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Highly themeable primitives
- Neutral, functional, mobility-app roots
- Strong theming tokens
- Accessible components

- 英文别名：Base, Uber Base
- 上游所列来源：Uber.
- 上游参考例：Uber web products.（识别线索，不表示已实看或获资产授权）
- 易混风格：[carbon-design](carbon-design.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#ffffff",
    "surface": "#ffffff",
    "surface-strong": "#f6f6f6",
    "border": "#e2e2e2",
    "text": "#000000",
    "text-muted": "#5e5e5e",
    "primary": "#276ef1",
    "accent": "#06c167"
  },
  "radius": {
    "sm": "4px",
    "md": "8px",
    "lg": "12px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 2px rgba(0,0,0,0.08)",
    "md": "0 4px 12px rgba(0,0,0,0.1)",
    "lg": "0 10px 24px rgba(0,0,0,0.12)"
  },
  "font": {
    "sans": "'Uber Move', 'Helvetica Neue', Arial, sans-serif",
    "display": "'Uber Move', 'Helvetica Neue', Arial, sans-serif",
    "mono": "'Uber Mono', ui-monospace, monospace"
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
    "seam": "var(--color-primary)",
    "seam-underline": "3px solid var(--seam)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A neutral, highly-themeable primitive set: near-flat surfaces (`--radius-sm/md/lg` stay small and consistent, 4/8/12px), a single confident brand blue (`--color-primary`) plus a functional green accent (`--color-accent`), and a signature "seam" underline (`--extra-seam-underline`) used to mark active navigation state instead of pills or backgrounds — everything is built to be re-themed by swapping tokens, not by changing structure.



### Defining traits

- Highly themeable primitives
- Neutral, functional, mobility-app roots
- Strong theming tokens
- Accessible components

### Accessibility corrections (required)

- The `--seam-underline` active-state indicator must never be the *only* signal of selection — pair it with `aria-current`/`aria-selected` and a text-weight or color change so it doesn't rely on a 3px line alone.
- `--color-text-muted` (#5e5e5e) on `--color-surface-strong` (#f6f6f6) is borderline — verify with 当前工程的对应校验 before shipping secondary text at small sizes.
- Because this system is built to be re-themed, run 当前工程的对应校验 again after any brand-color swap — the neutral scaffolding is safe, but a swapped `--color-primary`/`--color-accent` pair is not guaranteed to be.



### Do

- ✅ Keep the radius scale small and consistent (4/8/12px) across every component — that consistency is what makes it feel "systemic."
- ✅ Reserve `--color-accent` green specifically for positive/success/on states, not decoration.
- ✅ Use the seam-underline pattern consistently for any "currently active" indicator (nav, tabs, sortable headers).

### Don't

- ❌ Introduce large border-radius or heavy shadows — this system stays deliberately understated.
- ❌ Use `--seam-underline` as the sole accessible indicator of state — always pair with an ARIA attribute.
- ❌ Mix in a second brand accent color beyond `--color-primary`/`--color-accent`.

### Don't confuse this with…

*Commonly confused neighbors:* carbon-design.
