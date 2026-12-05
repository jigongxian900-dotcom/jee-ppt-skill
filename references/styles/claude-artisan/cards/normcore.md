# Normcore

Slug：`normcore`｜分类：亚文化与情绪｜上游年代：2013–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/normcore.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Neutral, generic, unbranded plainness
- Beige/gray/denim ordinariness
- Anti-trend, blends in
- Comfort over statement

- 英文别名：anti-fashion minimal
- 上游所列来源：Deliberate unremarkable ordinariness (K-Hole 2013).
- 上游参考例：Normcore fashion editorials.（识别线索，不表示已实看或获资产授权）
- 易混风格：[minimalism](minimalism.md)、[monochrome](monochrome.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#e9e7e2",
    "surface": "#f5f4f1",
    "surface-strong": "#dcdad4",
    "border": "#b8b5ad",
    "text": "#2f2e2b",
    "text-muted": "#6a6862",
    "primary": "#4a5568",
    "accent": "#7c8a99",
    "denim": "#5c7189"
  },
  "radius": {
    "sm": "4px",
    "md": "6px",
    "lg": "8px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 2px rgba(47,46,43,0.08)",
    "md": "0 2px 6px rgba(47,46,43,0.1)",
    "lg": "0 6px 14px rgba(47,46,43,0.12)"
  },
  "font": {
    "sans": "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif",
    "display": "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif",
    "mono": "ui-monospace, 'Courier New', monospace"
  },
  "text": {
    "xs": "0.75rem",
    "sm": "0.875rem",
    "base": "1rem",
    "lg": "1.125rem",
    "xl": "1.25rem",
    "2xl": "1.5rem",
    "3xl": "2rem",
    "4xl": "2.5rem",
    "5xl": "3.25rem"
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
    "standard": "ease",
    "plain-rule": "1px solid var(--color-border)",
    "generic-accent-line": "2px solid var(--color-denim)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Refuse every trend cue: system fonts, `1px solid` plain rules (`--plain-rule`), gentle low-key shadows, and a muted beige/gray/denim palette that could belong to any decade — the entire signature move is the *absence* of a signature move, applied with total consistency so it reads as intentional restraint, not an unfinished design.



### Defining traits

- Neutral, generic, unbranded plainness
- Beige/gray/denim ordinariness
- Anti-trend, blends in
- Comfort over statement

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Because the whole palette is low-saturation beige/gray, double-check `--color-text-muted` on `--color-surface-strong` clears 4.5:1 with 当前工程的对应校验 — "quiet" easily drifts into "too low-contrast" without a saturated color to fall back on.
- Since this style relies on `--plain-rule` (a thin 1px border) as the primary affordance for inputs and dividers, ensure focus states still add a visibly thicker `--generic-accent-line` — a barely-different 1px border alone is not a sufficient focus indicator.
- Resist any inherited motion/shadow flourishes from a component library default theme — normcore requires actively stripping decoration, not just picking muted colors.



### Do

- ✅ Use system UI fonts exclusively — no custom display or script fonts anywhere.
- ✅ Keep every shadow subtle and neutral-toned; normcore should look barely elevated at all.
- ✅ Apply `--plain-rule` consistently as the single connective visual language across all components.

### Don't

- ❌ Add any bold accent color, gradient, or glow — it immediately breaks the "unremarkable" premise.
- ❌ Introduce a display/script font for headlines — headlines just get bigger, not fancier.
- ❌ Over-round corners into pill shapes by default — normcore favors small, practical radii.

### Don't confuse this with…

*Commonly confused neighbors:* minimalism, monochrome.
