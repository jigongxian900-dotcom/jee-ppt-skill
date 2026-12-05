# Asymmetric / Broken Grid

Slug：`asymmetric-layout`｜分类：极简、编辑与有机｜上游年代：2017–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/asymmetric-layout.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Intentional off-grid, overlapping elements
- Dynamic tension and asymmetry
- Layered z-depth, diagonal flow
- Editorial, expressive

- 英文别名：broken grid, offset layout
- 上游所列来源：Reaction to templated symmetric layouts.
- 上游参考例：Awwwards agency sites; fashion lookbooks.（识别线索，不表示已实看或获资产授权）
- 易混风格：[editorial-layout](editorial-layout.md)、[swiss-punk](swiss-punk.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f5f4f0",
    "surface": "#ffffff",
    "surface-strong": "#101010",
    "border": "#101010",
    "text": "#101010",
    "text-muted": "#55534c",
    "primary": "#ff3d1a",
    "accent": "#1a1aff"
  },
  "radius": {
    "sm": "0px",
    "md": "0px",
    "lg": "0px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "4px 4px 0 rgba(16,16,16,0.9)",
    "md": "8px 8px 0 rgba(16,16,16,0.9)",
    "lg": "14px 14px 0 rgba(16,16,16,0.9)"
  },
  "font": {
    "sans": "'Neue Haas Grotesk', 'Helvetica Neue', Arial, sans-serif",
    "display": "'Neue Haas Grotesk', 'Helvetica Neue', Arial, sans-serif",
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
    "standard": "cubic-bezier(0.7, 0, 0.3, 1)"
  },
  "extra": {
    "tilt-1": "rotate(-1.4deg)",
    "tilt-2": "rotate(1.1deg)",
    "overlap": "-14px"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Elements deliberately break grid alignment: cards and images sit at `--tilt-1`/`--tilt-2` (small ±1–1.5° rotations) and overlap their neighbors by `--overlap` (-14px), stacked with hard `--shadow-md`/`--shadow-lg` offset shadows (flat 8px/14px black offsets, no blur) that read as printed collage layers rather than soft elevation. Zero border-radius everywhere except the pill toggle — corners stay sharp so the diagonal tension of the tilts is the only softness in the system.



### Defining traits

- Intentional off-grid, overlapping elements
- Dynamic tension and asymmetry
- Layered z-depth, diagonal flow
- Editorial, expressive

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Overlapping elements (`--overlap: -14px`) must preserve a minimum 44×44px non-overlapped hit area for every interactive control — verify nothing critical is hidden under a higher z-index neighbor.
- Rotated text (`--tilt-1`/`--tilt-2`) should be reserved for decorative/short labels; long-form body copy must stay unrotated for readability and to avoid disorienting low-vision users.
- `--color-primary` (#ff3d1a) and `--color-accent` (#1a1aff) are both saturated — verify both against `--color-bg` and `--color-surface` with the contrast tool before using them for text, not just fills.



### Do

- ✅ Keep tilts small (1–1.5°) and inconsistent between neighbors — uniform tilt angles look accidental-templated, not intentional.
- ✅ Let the nav and body-copy blocks stay grid-perfect so the asymmetric elements have a stable baseline to break against.
- ✅ Use the hard offset shadows (`--shadow-sm/md/lg`) consistently — they're the system's stand-in for elevation, not decoration.

### Don't

- ❌ Round any corner beyond the toggle pill — sharp corners are what make the tilts read as deliberate composition, not sloppy CSS.
- ❌ Rotate data tables, forms, or long paragraphs — asymmetry belongs to hero/marketing layout, not functional UI.
- ❌ Let overlap hide focus rings or interactive affordances — z-index stacking must never break keyboard/focus visibility.

### Don't confuse this with…

*Commonly confused neighbors:* editorial-layout, swiss-punk.
