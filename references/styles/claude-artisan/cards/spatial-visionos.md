# Spatial / visionOS

Slug：`spatial-visionos`｜分类：玻璃与透明材质｜上游年代：2023–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/spatial-visionos.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Floating glass panels in 3D space
- Depth, parallax, and light-based hierarchy
- Eye/hand-driven interaction affordances
- Translucent materials over the real world

- 英文别名：spatial design, visionOS, mixed reality UI
- 上游所列来源：Apple visionOS (Vision Pro, 2023–2024).
- 上游参考例：Apple Vision Pro visionOS UI.（识别线索，不表示已实看或获资产授权）
- 易混风格：[liquid-glass](liquid-glass.md)、[glassmorphism](glassmorphism.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#05070c",
    "bg-gradient-a": "#0a1220",
    "bg-gradient-b": "#141b2e",
    "surface": "rgba(255, 255, 255, 0.08)",
    "surface-strong": "rgba(255, 255, 255, 0.14)",
    "border": "rgba(255, 255, 255, 0.16)",
    "text": "#f5f7fa",
    "text-muted": "rgba(245, 247, 250, 0.70)",
    "primary": "#4da3ff",
    "accent": "#b98cff",
    "glow": "rgba(77, 163, 255, 0.35)"
  },
  "radius": {
    "sm": "14px",
    "md": "22px",
    "lg": "32px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 6px 18px rgba(0,0,0,0.35)",
    "md": "0 16px 40px rgba(0,0,0,0.45)",
    "lg": "0 32px 80px rgba(0,0,0,0.55)",
    "inset-hi": "inset 0 1px 0 rgba(255,255,255,0.28)"
  },
  "blur": {
    "backdrop": "24px",
    "backdrop-strong": "40px"
  },
  "font": {
    "sans": "'SF Pro Display', 'Inter', system-ui, -apple-system, sans-serif",
    "display": "'SF Pro Display', system-ui, sans-serif",
    "mono": "'SF Mono', ui-monospace, monospace"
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
    "standard": "cubic-bezier(0.22, 1, 0.36, 1)",
    "entrance": "cubic-bezier(0, 0, 0, 1)",
    "exit": "cubic-bezier(0.4, 0, 1, 1)"
  },
  "extra": {
    "bg-image": "radial-gradient(90% 70% at 30% 0%, var(--color-bg-gradient-b) 0%, var(--color-bg-gradient-a) 45%, var(--color-bg) 100%)",
    "glass-fill": "linear-gradient(160deg, rgba(255,255,255,0.14), rgba(255,255,255,0.03))",
    "glass-border": "1px solid var(--color-border)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Panels of heavily-blurred glass (`--blur-backdrop: 24px`, `--blur-backdrop-strong: 40px`) that appear to float in front of a dark, depth-graded scene (`--bg-image`, a radial gradient from indigo through near-black), each with a strong inner-highlight (`--shadow-inset-hi`) along its top edge and an outsized, soft drop shadow (`--shadow-lg`) to sell physical distance from the background. Unlike flat glassmorphism, every panel implies a z-depth — larger blur and shadow the "closer" the panel floats.



### Defining traits

- Floating glass panels in 3D space
- Depth, parallax, and light-based hierarchy
- Eye/hand-driven interaction affordances
- Translucent materials over the real world

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Text on glass over the dark depth-graded scene needs a contrast floor — verify `--color-text` against the *worst-case* composited background (where `--color-surface` sits over the darkest part of `--bg-image`) with 当前工程的对应校验.
- Because "depth" is communicated via blur/shadow intensity, also encode hierarchy with size and spacing — blur-only depth cues are lost for users with low vision or `prefers-reduced-transparency`.
- Provide a solid, opaque fallback panel via `@supports not (backdrop-filter:…)` and respect `prefers-reduced-motion` for any parallax/hover-lift animation tied to gaze simulation.



### Do

- ✅ Vary blur/shadow strength by implied z-depth — closer panels get stronger blur and larger shadows.
- ✅ Keep the background scene (`--bg-image`) singular and dark so floating glass panels have contrast to read against.
- ✅ Make toggles/knobs and other state-bearing controls opaque even when their track is glass.

### Don't

- ❌ Flatten every panel to the same blur/shadow value — that collapses the spatial illusion into plain glassmorphism.
- ❌ Put dense tables or long-form text directly on `--blur-backdrop-strong` glass.
- ❌ Use bright, busy backgrounds — visionOS depth relies on a dark, calm scene as the base layer.

### Don't confuse this with…

*Commonly confused neighbors:* liquid-glass, glassmorphism.
