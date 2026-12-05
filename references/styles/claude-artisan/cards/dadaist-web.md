# Dadaist / Collage Web

Slug：`dadaist-web`｜分类：粗野主义与反设计｜上游年代：2015–present (from 1916 Dada)

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/dadaist-web.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Cut-and-paste photomontage, ransom-note type
- Absurd juxtaposition and chaos
- Mixed media scraps and stickers
- Anti-rational composition

- 英文别名：dada web, collage UI
- 上游所列来源：Digital revival of Dada photomontage and chance-based layout.
- 上游参考例：Art-school microsites; fashion editorial pages.（识别线索，不表示已实看或获资产授权）
- 易混风格：[anti-design](anti-design.md)、[punk-zine](punk-zine.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#fff6ea",
    "surface": "#ffffff",
    "surface-strong": "#ffe37a",
    "border": "#101010",
    "text": "#101010",
    "text-muted": "#514c3f",
    "primary": "#ff3b30",
    "accent": "#0043ff",
    "sticker": "#34c759",
    "scrap-shadow": "rgba(16, 16, 16, 0.9)"
  },
  "radius": {
    "sm": "0px",
    "md": "2px",
    "lg": "3px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "3px 3px 0 var(--color-scrap-shadow)",
    "md": "6px 6px 0 var(--color-scrap-shadow)",
    "lg": "9px 9px 0 var(--color-scrap-shadow)"
  },
  "font": {
    "sans": "'Helvetica Neue', Arial, sans-serif",
    "display": "'Times New Roman', 'Georgia', serif",
    "stamp": "'Courier New', ui-monospace, monospace",
    "mono": "'Courier New', ui-monospace, monospace"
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
    "standard": "cubic-bezier(0.34, 1.56, 0.64, 1)"
  },
  "extra": {
    "scrap-rotate-1": "rotate(-2.2deg)",
    "scrap-rotate-2": "rotate(1.8deg)",
    "scrap-rotate-3": "rotate(-0.7deg)",
    "cutout-border": "2px solid var(--color-border)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Every surface behaves like a cut-out paper scrap: hard `--color-scrap-shadow` drop shadow, a random rotation from `--extra-scrap-rotate-1/2/3`, and a visible `--extra-cutout-border` as if scissored from a magazine and glued down; mix serif "ransom note" display type with stamped monospace labels so nothing feels like it came from the same source document.



### Defining traits

- Cut-and-paste photomontage, ransom-note type
- Absurd juxtaposition and chaos
- Mixed media scraps and stickers
- Anti-rational composition

### Accessibility corrections (required)

- Ransom-note mixed typography must stay confined to decorative headlines/stickers — body copy, form labels, and errors need one consistent, upright, legible font (`--font-sans`).
- Rotation (`--scrap-rotate-*`) should be excluded from inputs, tables, and any text the user must read precisely or select/copy.
- Hard offset shadows are not focus indicators — add an explicit high-contrast focus outline on top of the scrap treatment for keyboard users.



### Do

- ✅ Vary rotation per scrap using the three provided angles so the page doesn't feel patterned/repetitive.
- ✅ Mix `--font-display` (serif ransom-note) and `--font-stamp` (monospace label) deliberately for contrast.
- ✅ Keep functional text (inputs, tables, errors) upright and in the plain sans stack.

### Don't

- ❌ Rotate or collage form fields, tables, or anything requiring precise reading/interaction.
- ❌ Use more than 3 distinct rotation angles across one view — cap it at the provided tokens.
- ❌ Smooth the bouncy `--ease-standard` into a linear ease — the slight overshoot is what sells "physically placed."

### Don't confuse this with…

*Commonly confused neighbors:* anti-design, punk-zine.
