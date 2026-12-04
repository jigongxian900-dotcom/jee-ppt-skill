# Windows Aero Glass

Slug：`aero-glass`｜分类：玻璃与透明材质｜上游年代：2006–2012

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/aero-glass.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Translucent window chrome with Gaussian blur
- Colored glass tint with reflective sheen
- Rounded window corners and glow
- Live thumbnails / Flip 3D

- 英文别名：Aero, Vista glass, Aero Glass
- 上游所列来源：Microsoft Windows Vista (2006) and Windows 7 Aero.
- 上游参考例：Windows Vista / 7 title bars and taskbar.（识别线索，不表示已实看或获资产授权）
- 易混风格：[glassmorphism](glassmorphism.md)、[frutiger-aero](frutiger-aero.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#0d2a4a",
    "bg-gradient-a": "#14406e",
    "bg-gradient-b": "#0a1c33",
    "surface": "rgba(173, 216, 255, 0.22)",
    "surface-strong": "rgba(173, 216, 255, 0.35)",
    "border": "rgba(255, 255, 255, 0.55)",
    "text": "#f3faff",
    "text-muted": "rgba(243, 250, 255, 0.78)",
    "primary": "#3d8eeb",
    "accent": "#8fd7ff"
  },
  "radius": {
    "sm": "6px",
    "md": "10px",
    "lg": "14px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 6px rgba(0,0,0,0.3)",
    "md": "0 8px 24px rgba(0,0,0,0.4), 0 0 12px rgba(141,206,255,0.3)",
    "lg": "0 20px 50px rgba(0,0,0,0.45), 0 0 24px rgba(141,206,255,0.35)",
    "inset-hi": "inset 0 1px 0 rgba(255,255,255,0.7)"
  },
  "blur": {
    "backdrop": "12px"
  },
  "font": {
    "sans": "'Segoe UI', Tahoma, system-ui, sans-serif",
    "display": "'Segoe UI', Tahoma, sans-serif",
    "mono": "'Consolas', ui-monospace, monospace"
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
    "standard": "cubic-bezier(0.2, 0, 0.1, 1)"
  },
  "extra": {
    "bg-image": "radial-gradient(120% 100% at 50% -20%, #1f5794 0%, #0d2a4a 55%, #071829 100%)",
    "glass-fill": "linear-gradient(180deg, rgba(210,235,255,0.4) 0%, rgba(173,216,255,0.15) 45%, rgba(120,170,220,0.1) 100%)",
    "glass-sheen": "linear-gradient(to bottom, rgba(255,255,255,0.65) 0%, rgba(255,255,255,0.08) 40%, rgba(255,255,255,0) 70%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A saturated blue-glass tint (`--glass-fill`) with a hard, bright specular streak across the top third of every surface (`--glass-sheen`), a thin bright rim (`--color-border` at 55% white), and a colored outer glow (`--shadow-md`/`--shadow-lg` include a soft blue halo, not just a black drop shadow). The blur is comparatively shallow (`--blur-backdrop: 12px`) — Aero reads as *glossy and reflective* first, blurred second.



### Defining traits

- Translucent window chrome with Gaussian blur
- Colored glass tint with reflective sheen
- Rounded window corners and glow
- Live thumbnails / Flip 3D

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- The saturated blue tint plus light text needs explicit contrast verification — `--color-text-muted` over `--color-surface` at 22% opacity composites lighter than it looks in a mockup; check the real composite with 当前工程的对应校验.
- Provide a solid, opaque fallback for `backdrop-filter` and honor `prefers-reduced-transparency`.
- The glow shadow is decorative, not a state indicator — always pair a glowing focus/active state with a visible outline or border change too.
- Keep the sheen gradient out of any region where body text sits; it reduces contrast in its brightest 0–40% band.



### Do

- ✅ Put the sheen highlight only in the top third of a surface — that's what sells "glass," not an even gradient.
- ✅ Pair every glass surface with a colored glow shadow, not a plain black one.
- ✅ Keep blur shallow (10–14px) — Aero is glossier and less diffuse than glassmorphism.

### Don't

- ❌ Skip the sheen and call flat tinted panels "Aero" — the reflective streak is the tell.
- ❌ Use a plain black drop shadow; Aero's glow is always tinted toward the accent blue.
- ❌ Push blur past ~16px — that drifts into modern glassmorphism territory and loses the 2007 read.

### Don't confuse this with…

*Commonly confused neighbors:* glassmorphism, frutiger-aero.

vs glassmorphism: glassmorphism is a flat, low-saturation frosted panel (16–28px blur, neutral white tint, no directional sheen). Aero Glass is more saturated blue, shallower blur (~12px), and always carries a bright specular sheen streak plus a colored glow shadow — it's glossy, not just frosted. vs Frutiger Aero: Frutiger Aero is the broader early-2000s optimism aesthetic (nature photography, water droplets, bright gradients across a whole brand); Aero Glass is specifically the Windows OS *window-chrome material* — the glass, not the imagery around it.
