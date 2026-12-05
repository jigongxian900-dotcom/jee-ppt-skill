# Material Design 3 / Material You

Slug：`material-design-3`｜分类：扁平与平台系统｜上游年代：2021–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/material-design-3.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Dynamic color extracted from user wallpaper (tonal palettes)
- Larger rounded shapes, shape-morphing tokens
- Expressive spring-physics motion
- Design tokens as single source of truth; updated components

- 英文别名：M3, Material You, M3 Expressive
- 上游所列来源：Google; Material You (2021), Material 3 Expressive (Google I/O 2025).
- 上游参考例：Android 12+; Google apps; Wear OS 5.（识别线索，不表示已实看或获资产授权）
- 易混风格：[material-design](material-design.md)、[fluent-design-2](fluent-design-2.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#fef7ff",
    "surface": "#fef7ff",
    "surface-container": "#f3edf7",
    "surface-variant": "#e7e0ec",
    "text": "#1d1b20",
    "text-muted": "#49454f",
    "primary": "#6750a4",
    "on-primary": "#ffffff",
    "secondary": "#625b71",
    "tertiary": "#7d5260",
    "outline": "#79747e",
    "error": "#b3261e"
  },
  "radius": {
    "xs": "4px",
    "sm": "8px",
    "md": "12px",
    "lg": "16px",
    "xl": "28px",
    "pill": "999px"
  },
  "shadow": {
    "e1": "0 1px 2px rgba(0,0,0,0.30), 0 1px 3px 1px rgba(0,0,0,0.15)",
    "e2": "0 1px 2px rgba(0,0,0,0.30), 0 2px 6px 2px rgba(0,0,0,0.15)",
    "e3": "0 4px 8px 3px rgba(0,0,0,0.15), 0 1px 3px rgba(0,0,0,0.30)"
  },
  "blur": {},
  "font": {
    "sans": "'Roboto', 'Roboto Flex', system-ui, sans-serif",
    "display": "'Roboto Flex', 'Roboto', system-ui, sans-serif",
    "mono": "'Roboto Mono', monospace"
  },
  "text": {
    "label-sm": "0.6875rem",
    "label-md": "0.75rem",
    "body-md": "0.875rem",
    "body-lg": "1rem",
    "title-md": "1rem",
    "title-lg": "1.375rem",
    "headline-md": "1.75rem",
    "headline-lg": "2rem",
    "display-md": "2.8125rem",
    "display-lg": "3.5625rem"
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
    "emphasized": "cubic-bezier(0.2, 0, 0, 1)",
    "spatial-expressive": "cubic-bezier(0.38, 1.21, 0.22, 1)"
  },
  "extra": {
    "state-hover": "rgba(103,80,164,0.08)",
    "state-pressed": "rgba(103,80,164,0.12)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Google's token-driven system: dynamic color (tonal palettes, optionally from wallpaper), large rounded shapes with shape-morphing, systematic elevation, and expressive spring-physics motion. Follow the M3 token spec rather than approximating.



### Defining traits

- Dynamic color extracted from user wallpaper (tonal palettes)
- Larger rounded shapes, shape-morphing tokens
- Expressive spring-physics motion
- Design tokens as single source of truth; updated components

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Use the tonal system's on-color roles (on-primary, on-surface) so contrast is guaranteed by construction.
- State layers must be visible on all backgrounds; don't remove them.
- Respect reduced-motion for the expressive spring transitions.



### Do

- ✅ Theme via design tokens, not hardcoded hex.
- ✅ Use the 3 tonal palettes (primary/secondary/tertiary) + surfaces coherently.
- ✅ Apply shape and motion tokens for the 'expressive' feel.

### Don't

- ❌ Mix M2 shadows/components with M3 — pick one version.
- ❌ Hardcode colors instead of using role tokens.
- ❌ Skip state layers, making touch targets feel dead.

### Don't confuse this with…

*Commonly confused neighbors:* material-design, fluent-design-2.

vs Material 2: M3/Material You adds dynamic color, larger rounded shapes, tonal surfaces and (2025) shape-morphing + spring motion; M2 is flatter, more shadow-driven, fixed-color. vs Fluent 2: Fluent uses Mica/Acrylic materials and Segoe; Material uses tonal elevation and Roboto.
