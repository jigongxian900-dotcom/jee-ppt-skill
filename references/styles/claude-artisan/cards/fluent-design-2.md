# Fluent Design 2 (Fluent 2)

Slug：`fluent-design-2`｜分类：扁平与平台系统｜上游年代：2017–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/fluent-design-2.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Five fundamentals: light, depth, motion, material, scale
- Materials: solid, Mica, Acrylic, Smoke
- Mica tints long-lived surfaces with desktop color
- Reveal highlight, subtle depth, rounded corners

- 英文别名：Fluent, Fluent Design System, Windows 11 design
- 上游所列来源：Microsoft; Fluent (2017), Fluent 2 refresh (2021+ for Windows 11).
- 上游参考例：Windows 11; Microsoft 365; Teams.（识别线索，不表示已实看或获资产授权）
- 易混风格：[material-design-3](material-design-3.md)、[acrylic-fluent](acrylic-fluent.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f3f3f3",
    "surface": "rgba(255,255,255,0.70)",
    "mica": "rgba(243,243,243,0.85)",
    "acrylic": "rgba(252,252,252,0.60)",
    "text": "#1b1b1b",
    "text-muted": "#616161",
    "primary": "#0f6cbd",
    "accent": "#005fb8",
    "stroke": "rgba(0,0,0,0.10)"
  },
  "radius": {
    "sm": "4px",
    "md": "8px",
    "lg": "12px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 4px rgba(0,0,0,0.14)",
    "md": "0 8px 16px rgba(0,0,0,0.14)",
    "lg": "0 32px 64px rgba(0,0,0,0.19)",
    "card-stroke": "inset 0 0 0 1px rgba(0,0,0,0.06), inset 0 -1px 0 rgba(0,0,0,0.10)"
  },
  "blur": {
    "acrylic": "30px",
    "acrylic-thin": "60px"
  },
  "font": {
    "sans": "'Segoe UI Variable', 'Segoe UI', system-ui, sans-serif",
    "display": "'Segoe UI Variable Display', 'Segoe UI', sans-serif",
    "mono": "'Cascadia Code', ui-monospace, monospace"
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
    "standard": "cubic-bezier(0.33, 0, 0.67, 1)",
    "decel": "cubic-bezier(0.1, 0.9, 0.2, 1)",
    "accel": "cubic-bezier(0.7, 0, 1, 0.5)"
  },
  "extra": {
    "acrylic-noise": "0.02",
    "reveal-highlight": "radial-gradient(circle at var(--x,50%) var(--y,50%), rgba(255,255,255,0.35), transparent 60%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Microsoft's system built on five fundamentals (light, depth, motion, material, scale) and four materials (Solid, Mica, Acrylic, Smoke). Mica tints long-lived surfaces with the desktop color; Acrylic frosts transient ones. Subtle depth, rounded corners, reveal highlight.



### Defining traits

- Five fundamentals: light, depth, motion, material, scale
- Materials: solid, Mica, Acrylic, Smoke
- Mica tints long-lived surfaces with desktop color
- Reveal highlight, subtle depth, rounded corners

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Acrylic/Mica are mode-aware but still need contrast checks for text over them — verify both light and dark.
- Provide the fallback to Solid material when transparency is disabled.
- Keep the reveal-highlight subtle; never make it the only focus cue.



### Do

- ✅ Use Mica for base/long-lived surfaces, Acrylic for transient flyouts.
- ✅ Honor the accent color the OS/user picks.
- ✅ Keep corners and depth restrained and consistent.

### Don't

- ❌ Over-blur everything — Windows 11 uses Mica (opaque) for most surfaces.
- ❌ Confuse Acrylic (transient) with base surfaces.
- ❌ Ignore light/dark mode adaptation.

### Don't confuse this with…

*Commonly confused neighbors:* material-design-3, acrylic-fluent.

vs glassmorphism: Fluent's Acrylic adds noise texture and is a *system material* for transient surfaces; most Fluent surfaces are actually opaque Mica, not glass.
