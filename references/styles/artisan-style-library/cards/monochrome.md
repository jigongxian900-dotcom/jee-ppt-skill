# Monochrome / Grayscale

Slug：`monochrome`｜分类：极简、编辑与有机｜上游年代：Timeless

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/monochrome.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Single hue or pure grayscale
- Contrast and texture do the work
- Photography-forward, elegant
- Optional single accent color

- 英文别名：black and white, single-hue
- 上游所列来源：Reductive palette discipline.
- 上游参考例：Fashion houses (COS, Céline); photography portfolios.（识别线索，不表示已实看或获资产授权）
- 易混风格：[minimalism](minimalism.md)、[swiss-design](swiss-design.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#ffffff",
    "surface": "#f4f4f4",
    "surface-strong": "#e6e6e6",
    "border": "#c9c9c9",
    "text": "#0a0a0a",
    "text-muted": "#5a5a5a",
    "primary": "#0a0a0a",
    "accent": "#d0021b"
  },
  "radius": {
    "sm": "0px",
    "md": "2px",
    "lg": "4px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 2px rgba(0,0,0,0.08)",
    "md": "0 4px 10px rgba(0,0,0,0.10)",
    "lg": "0 12px 28px rgba(0,0,0,0.14)"
  },
  "font": {
    "sans": "'Helvetica Neue', 'Inter', Arial, sans-serif",
    "display": "'Times New Roman', 'Georgia', serif",
    "mono": "ui-monospace, 'Courier New', monospace"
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
    "grain": "repeating-conic-gradient(from 0deg, rgba(0,0,0,0.015) 0deg 1deg, transparent 1deg 2deg)",
    "hairline": "1px solid var(--color-text)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Contrast and texture, not color, carry every visual decision: near-pure `--color-text` black against `--color-bg` white, a single tightly-rationed `--color-accent` red used only for the one thing that must never be missed (an alert, a live indicator), and a serif `--font-display` paired against a clean sans body to create hierarchy purely through typographic contrast rather than hue.



### Defining traits

- Single hue or pure grayscale
- Contrast and texture do the work
- Photography-forward, elegant
- Optional single accent color

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- `--color-text-muted` gray-on-white must still clear 4.5:1 for body copy — verify explicitly, since "muted gray" is exactly where this style tends to slip below threshold.
- Because color carries almost no semantic weight, status/error states leaning on `--color-accent` red alone need an icon or text label too.
- Serif display type at small sizes can lose legibility on screens — cap `--font-display` usage to `--text-xl` and above.



### Do

- ✅ Ration `--color-accent` to one meaningful use per view — its rarity is what gives it power.
- ✅ Let large, well-cropped photography and generous whitespace do the visual work.
- ✅ Use hairline rules for structure instead of boxes/shadows wherever possible.

### Don't

- ❌ Introduce a second accent hue — the entire system depends on staying single-hue.
- ❌ Let muted grays creep below 4.5:1 contrast for body text.
- ❌ Add heavy shadows or gradients — this style stays flat and print-like.

### Don't confuse this with…

*Commonly confused neighbors:* minimalism, swiss-design.
