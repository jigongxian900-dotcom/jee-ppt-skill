# Primer

Slug：`primer`｜分类：扁平与平台系统｜上游年代：2017–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/primer.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Developer-tool clarity, dense but calm
- Mona Sans / system fonts, octicon iconography
- Robust light/dark theming
- Content-first, code-friendly

- 英文别名：GitHub Primer
- 上游所列来源：GitHub.
- 上游参考例：GitHub.com.（识别线索，不表示已实看或获资产授权）
- 易混风格：[atlassian-design](atlassian-design.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f6f8fa",
    "surface": "#ffffff",
    "surface-strong": "#f6f8fa",
    "border": "#d0d7de",
    "text": "#1f2328",
    "text-muted": "#59636e",
    "primary": "#1f883d",
    "accent": "#0969da",
    "danger": "#cf222e"
  },
  "radius": {
    "sm": "6px",
    "md": "6px",
    "lg": "12px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 0 rgba(31, 35, 40, 0.04)",
    "md": "0 3px 6px rgba(140, 149, 159, 0.15)",
    "lg": "0 8px 24px rgba(140, 149, 159, 0.2)"
  },
  "font": {
    "sans": "-apple-system, 'Segoe UI', 'Noto Sans', 'Helvetica Neue', sans-serif",
    "display": "-apple-system, 'Segoe UI', sans-serif",
    "mono": "ui-monospace, 'SFMono-Regular', 'Consolas', monospace"
  },
  "text": {
    "xs": "0.75rem",
    "sm": "0.8125rem",
    "base": "0.875rem",
    "lg": "1rem",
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
    "6": "20px",
    "8": "28px",
    "12": "40px",
    "16": "56px",
    "24": "80px"
  },
  "ease": {
    "standard": "cubic-bezier(0.4, 0, 0.2, 1)"
  },
  "extra": {
    "focus-ring": "0 0 0 3px rgba(9, 105, 218, 0.3)",
    "code-diff-add": "#d1f4dc"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Dense-but-calm developer-tool clarity: hairline `--color-border` at 1px everywhere, tight 6px radii, and a restrained two-color system (`--color-primary` green for affirmative actions, `--color-accent` blue for links/info) laid over a near-white `--color-bg`/`--color-surface` pairing. Content density beats whitespace — this style trusts the user to scan, not be guided by generous air.



### Defining traits

- Developer-tool clarity, dense but calm
- Mona Sans / system fonts, octicon iconography
- Robust light/dark theming
- Content-first, code-friendly

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- The style relies on subtle borders instead of shadows for separation — verify `--color-border` still reads at 3:1 against both `--color-bg` and `--color-surface` in dark theme variants.
- Green/red status pairs (`--color-primary`/`--color-danger`) must never be the *only* signal — pair with icon or text label for colorblind users.
- Dense layouts compress line-height; keep body text at 1.5 line-height even though the UI chrome itself runs tighter.



### Do

- ✅ Keep borders hairline (1px) and consistent everywhere — that discipline is the whole style.
- ✅ Reserve `--color-primary` (green) for the single primary action per view.
- ✅ Ship a full dark-theme token swap; this style is defined partly by doing theming well.

### Don't

- ❌ Add decorative shadows or gradients — Primer reads as flat and structural.
- ❌ Let icon-only buttons ship without accessible labels — density is not an excuse.
- ❌ Loosen the border/radius discipline "for variety" — consistency is the signature move here.

### Don't confuse this with…

*Commonly confused neighbors:* atlassian-design.
