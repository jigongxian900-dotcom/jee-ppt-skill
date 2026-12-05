# Balletcore

Slug：`balletcore`｜分类：亚文化与情绪｜上游年代：2022–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/balletcore.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Soft pinks, cream, tulle, ribbon
- Delicate, graceful, romantic
- Serif/script accents
- Ethereal femininity

- 英文别名：coquette ballet
- 上游所列来源：Ballet-inspired soft feminine aesthetic.
- 上游参考例：Balletcore fashion moodboards.（识别线索，不表示已实看或获资产授权）
- 易混风格：[coquette](coquette.md)、[light-academia](light-academia.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#fdf3f1",
    "surface": "#fffbfa",
    "surface-strong": "#fbe4e3",
    "border": "#e7b8bd",
    "text": "#5a3a3f",
    "text-muted": "#8a6266",
    "primary": "#c98a9c",
    "accent": "#b9a6d9"
  },
  "radius": {
    "sm": "10px",
    "md": "18px",
    "lg": "28px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 8px rgba(90,58,63,0.1)",
    "md": "0 8px 20px rgba(90,58,63,0.12)",
    "lg": "0 16px 36px rgba(90,58,63,0.14)"
  },
  "font": {
    "sans": "'Nunito', 'Quicksand', system-ui, sans-serif",
    "display": "'Cormorant Garamond', 'Playfair Display', serif",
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
    "standard": "cubic-bezier(0.34, 1.2, 0.64, 1)"
  },
  "extra": {
    "ribbon-border": "2px dashed var(--color-border)",
    "satin-fill": "linear-gradient(160deg, #fffbfa 0%, #fce8e7 100%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A satin-fill gradient (`--satin-fill`) wash on raised surfaces combined with a dashed "ribbon" border (`--ribbon-border: 2px dashed var(--color-border)`) that evokes tied pointe-shoe ribbons — soft blush surfaces, generously rounded corners, and a display serif for headings that reads as delicate rather than loud.



### Defining traits

- Soft pinks, cream, tulle, ribbon
- Delicate, graceful, romantic
- Serif/script accents
- Ethereal femininity

### Accessibility corrections (required)

- `--color-text-muted` (#8a6266) on `--color-bg` (#fdf3f1) is a soft muted-on-pastel pairing — verify with 当前工程的对应校验 and darken for body copy if it fails AA.
- Dashed ribbon borders are decorative, not a focus indicator — give interactive elements a solid `--color-primary` focus ring at 2px minimum.
- Keep primary body text on `--color-surface` (near-white) rather than the deeper `--surface-strong` blush, to preserve reading contrast.



### Do

- ✅ Use the dashed ribbon motif consistently as the connective visual thread across borders and dividers.
- ✅ Keep the palette restricted to blush, cream, and one lavender accent — restraint reads as delicate, not childish.
- ✅ Pair the display serif with generous line-height for a graceful, airy feel.

### Don't

- ❌ Don't sharpen corners — balletcore depends on soft, generous radii throughout.
- ❌ Don't saturate the pinks past pastel; oversaturated pink reads as barbiecore, not balletcore.
- ❌ Don't skip the ribbon border on cards/modals — a plain solid border loses the signature move.

### Don't confuse this with…

*Commonly confused neighbors:* coquette, light-academia.
