# Dreampunk

Slug：`dreampunk`｜分类：复古未来主义｜上游年代：2010s–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/dreampunk.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Hazy, ethereal, foggy gradients
- Soft glow, indistinct forms
- Liminal, otherworldly calm
- Ambient, hypnagogic

- 英文别名：oneiric aesthetic
- 上游所列来源：Surreal, dream-logic offshoot of vaporwave/ambient.
- 上游参考例：Dreampunk music visuals; 2814 album art.（识别线索，不表示已实看或获资产授权）
- 易混风格：[vaporwave](vaporwave.md)、[dreamcore](dreamcore.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#171b2e",
    "surface": "rgba(255, 255, 255, 0.06)",
    "surface-strong": "rgba(255, 255, 255, 0.11)",
    "border": "rgba(180, 200, 255, 0.22)",
    "text": "#eef1ff",
    "text-muted": "rgba(238, 241, 255, 0.68)",
    "primary": "#7c9cff",
    "accent": "#9df0e0"
  },
  "radius": {
    "sm": "12px",
    "md": "20px",
    "lg": "32px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 14px rgba(90, 110, 220, 0.20)",
    "md": "0 10px 40px rgba(90, 110, 220, 0.28)",
    "lg": "0 24px 70px rgba(90, 110, 220, 0.34)"
  },
  "blur": {
    "backdrop": "22px"
  },
  "font": {
    "sans": "'Nunito Sans', system-ui, sans-serif",
    "display": "'Quicksand', 'Nunito Sans', sans-serif",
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
    "standard": "cubic-bezier(0.16, 1, 0.3, 1)"
  },
  "extra": {
    "fog-fill": "linear-gradient(160deg, rgba(124,156,255,0.14), rgba(157,240,224,0.06))"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Every surface dissolves into `--fog-fill`: a low-opacity periwinkle-to-mint gradient over a heavily blurred (`--blur-backdrop: 22px`) translucent panel, with edges softened by large radii (`--radius-lg: 32px`) so nothing feels solid or fully in focus. Depth comes from diffuse, wide-spread glow shadows rather than sharp elevation.



### Defining traits

- Hazy, ethereal, foggy gradients
- Soft glow, indistinct forms
- Liminal, otherworldly calm
- Ambient, hypnagogic

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Low-opacity `--color-surface` and `--color-text-muted` are the two biggest contrast risks here — verify composited text-on-fog values with 当前工程的对应校验, not the nominal hex alone.
- Provide a `@media (prefers-reduced-transparency: reduce)` fallback that raises `--color-surface` opacity and drops the blur, since the whole aesthetic relies on translucency.
- All "drift" and "breathe" motion must respect `prefers-reduced-motion` — freeze on a static mid-state rather than removing the effect abruptly.



### Do

- ✅ Let every edge soften — large radii, blur, and diffuse shadows, never a hard line.
- ✅ Use slow, drifting motion for state changes instead of snappy transitions.
- ✅ Keep a near-opaque legibility floor under any text-bearing surface.

### Don't

- ❌ Use hard-edged shadows or sharp corners — that breaks the liminal, unfocused mood.
- ❌ Rely on saturated, punchy color — dreampunk stays desaturated and pastel-cool.
- ❌ Animate everything constantly at full speed; the pacing should feel unhurried and ambient.

### Don't confuse this with…

*Commonly confused neighbors:* vaporwave, dreamcore.

vs vaporwave: vaporwave is saturated pink/cyan with explicit 80s/90s consumer nostalgia (grids, statues, VHS); dreampunk is desaturated, foggy, and mood-first with no explicit retro iconography. vs dreamcore: dreamcore leans into uncanny/surreal imagery and liminal-space photography; dreampunk is the UI-token translation of that mood into soft glowing interface material.
