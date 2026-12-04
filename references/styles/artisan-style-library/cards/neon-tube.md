# Neon Sign / Tube

Slug：`neon-tube`｜分类：纹理、材料与渲染｜上游年代：Signage heritage → web

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/neon-tube.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Glowing tube strokes on dark ground
- Saturated pink/cyan/orange light bloom
- Flicker and reflection
- Nightlife, retro, vivid

- 英文别名：neon, neon glow, tube light
- 上游所列来源：Neon-tube signage simulated with glow.
- 上游参考例：Bar/nightlife branding; synthwave crossovers.（识别线索，不表示已实看或获资产授权）
- 易混风格：[synthwave](synthwave.md)、[cyberpunk](cyberpunk.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#0a0710",
    "surface": "#150e22",
    "surface-strong": "#1f1530",
    "border": "rgba(255, 79, 216, 0.35)",
    "text": "#fbeaff",
    "text-muted": "#c6a9d6",
    "primary": "#ff2ee0",
    "accent": "#24f0ff",
    "orange": "#ff9d2e",
    "glass-tube": "#2a1e3d"
  },
  "radius": {
    "sm": "6px",
    "md": "14px",
    "lg": "24px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 0 6px rgba(255,46,224,0.55), 0 0 2px rgba(255,46,224,0.9)",
    "md": "0 0 18px rgba(255,46,224,0.55), 0 0 40px rgba(255,46,224,0.30)",
    "lg": "0 0 32px rgba(36,240,255,0.45), 0 0 70px rgba(255,46,224,0.30)"
  },
  "font": {
    "sans": "'Futura', 'Poppins', system-ui, sans-serif",
    "display": "'Pacifico', 'Brush Script MT', cursive",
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
    "standard": "cubic-bezier(0.2, 0, 0, 1)",
    "tube-text-glow": "0 0 4px #fff, 0 0 12px var(--color-primary), 0 0 28px var(--color-primary), 0 0 48px rgba(255,46,224,0.5)",
    "tube-stroke": "2px solid var(--color-primary)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Every emphasized element is drawn as a lit glass tube: a saturated stroke (`--tube-stroke`) plus a layered multi-radius glow (`--shadow-sm/md/lg` stacking tight and wide blurs) and, on text, a matching text-shadow glow (`--tube-text-glow`) that simulates light bleeding from the tube into dark surrounding glass — always on a near-black ground so the glow has somewhere dark to bloom into.



### Defining traits

- Glowing tube strokes on dark ground
- Saturated pink/cyan/orange light bloom
- Flicker and reflection
- Nightlife, retro, vivid

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Glow-only differentiation (lit vs. unlit) is a contrast risk for low-vision users — pair every "unlit/disabled" state with reduced opacity AND an explicit label/icon change, not glow alone.
- Body copy must never sit in `--tube-text-glow` — reserve the glow for short headlines/labels and set long-form text in flat `--color-text` for legibility.
- Flicker/pulse animations are a strong motion trigger — gate them behind `@media (prefers-reduced-motion: no-preference)` and default to a static glow otherwise.



### Do

- ✅ Keep the base ground near-black so glow has contrast to bloom against.
- ✅ Limit lit/glowing elements to 1-2 per view — a wall of neon reads as noise, not signage.
- ✅ Use `--tube-stroke` consistently as the "on" state signal across primitives.

### Don't

- ❌ Put neon glow on a light background — it disappears.
- ❌ Set paragraph text in `--tube-text-glow` or the script `--font-display`.
- ❌ Animate flicker on every element simultaneously.

### Don't confuse this with…

*Commonly confused neighbors:* synthwave, cyberpunk.
