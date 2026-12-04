# Atlassian Design System

Slug：`atlassian-design`｜分类：扁平与平台系统｜上游年代：2017–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/atlassian-design.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Friendly-professional productivity tone
- Blue/neutral palette, clear hierarchy
- Strong content + accessibility guidance
- Componentized (Atlaskit)

- 英文别名：ADS, Atlassian
- 上游所列来源：Atlassian.
- 上游参考例：Jira; Confluence; Trello.（识别线索，不表示已实看或获资产授权）
- 易混风格：[polaris](polaris.md)、[carbon-design](carbon-design.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f7f8f9",
    "surface": "#ffffff",
    "surface-strong": "#f1f2f4",
    "border": "#dcdfe4",
    "text": "#172b4d",
    "text-muted": "#44546f",
    "primary": "#0052cc",
    "accent": "#36b37e"
  },
  "radius": {
    "sm": "3px",
    "md": "6px",
    "lg": "10px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 2px rgba(9,30,66,0.13)",
    "md": "0 4px 8px rgba(9,30,66,0.14), 0 0 1px rgba(9,30,66,0.28)",
    "lg": "0 8px 16px rgba(9,30,66,0.16), 0 0 1px rgba(9,30,66,0.31)"
  },
  "font": {
    "sans": "'Charlie Sans', 'Segoe UI', system-ui, -apple-system, sans-serif",
    "display": "'Charlie Sans', 'Segoe UI', system-ui, sans-serif",
    "mono": "'SFMono-Regular', ui-monospace, monospace"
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
  },
  "extra": {
    "focus-ring": "0 0 0 2px rgba(0,82,204,0.4)",
    "accent-bar": "linear-gradient(90deg, var(--color-primary), var(--color-accent))"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A friendly-but-serious productivity palette built on Atlassian's signature deep navy text (`--color-text` #172b4d, not black) paired with a saturated blue primary (`#0052cc`) and green accent (`#36b37e`); the two-color pairing shows up literally as `--accent-bar`, a horizontal gradient bar used to mark featured/highlighted sections. Layered `9,30,66`-tinted shadows (a subtle navy tint instead of pure black) give cards and dialogs a soft, slightly-blue depth that's distinct from a neutral-gray shadow system.



### Defining traits

- Friendly-professional productivity tone
- Blue/neutral palette, clear hierarchy
- Strong content + accessibility guidance
- Componentized (Atlaskit)

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- The navy `--color-text` (#172b4d) is intentionally darker/warmer than pure black — verify it still clears 4.5:1 against both `--color-surface` and `--color-surface-strong` with 当前工程的对应校验 rather than lightening it toward gray.
- `--accent-bar`'s green end (#36b37e) has lower contrast than the blue end — never render text directly on the gradient bar itself; use it as a decorative edge only.
- Content-heavy productivity tools (Jira/Confluence-style) need `--color-text-muted` to stay legible at `--text-sm` for metadata rows — check it isn't dropped below 4.5:1 when reused at smaller sizes.



### Do

- ✅ Use the navy-tinted shadow (`rgba(9,30,66,…)`) consistently instead of a neutral gray shadow — it's what gives Atlassian surfaces their specific "cool" depth.
- ✅ Reserve `--accent-bar` for featured/highlighted section edges, not general decoration.
- ✅ Keep the crisp 2px `--focus-ring` on every interactive control for clear keyboard navigation.

### Don't

- ❌ Swap `--color-text` for pure black — the navy tint is a deliberate brand signature.
- ❌ Overuse the blue/green gradient bar as a background fill; it's an accent stripe, not a surface.
- ❌ Round corners more than `--radius-lg` (10px) — Atlassian stays crisper than Polaris or gradient-SaaS styles.

### Don't confuse this with…

*Commonly confused neighbors:* polaris, carbon-design.

vs polaris: Polaris uses a greener primary, near-flat 1px-line shadows, and warmer neutrals; Atlassian uses a bluer primary, navy-tinted layered shadows, and the signature navy text color. vs carbon-design: Carbon is zero-radius and IBM Plex-typeset with underline-based active states; Atlassian rounds corners modestly and signals state through fill/focus-ring changes.
