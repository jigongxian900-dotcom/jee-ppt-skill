# Acrylic (Fluent Material)

Slug：`acrylic-fluent`｜分类：玻璃与透明材质｜上游年代：2017–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/acrylic-fluent.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Translucency + blur + subtle noise texture
- Light-dismiss transient surfaces (menus, flyouts)
- Mode-aware (light/dark)
- Sits beneath interactive UI as a base layer

- 英文别名：Fluent acrylic, Windows 11 acrylic
- 上游所列来源：Microsoft Fluent Design System.
- 上游参考例：Windows 11 flyouts, command bars, context menus.（识别线索，不表示已实看或获资产授权）
- 易混风格：[glassmorphism](glassmorphism.md)、[liquid-glass](liquid-glass.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f3f3f3",
    "surface": "rgba(255, 255, 255, 0.65)",
    "surface-strong": "rgba(255, 255, 255, 0.85)",
    "border": "rgba(0, 0, 0, 0.08)",
    "text": "#1b1b1b",
    "text-muted": "#5c5c5c",
    "primary": "#0067c0",
    "accent": "#744da9"
  },
  "radius": {
    "sm": "4px",
    "md": "8px",
    "lg": "12px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 2px rgba(0,0,0,0.08)",
    "md": "0 4px 16px rgba(0,0,0,0.10), 0 0 0 1px rgba(0,0,0,0.04)",
    "lg": "0 12px 32px rgba(0,0,0,0.14)"
  },
  "blur": {
    "backdrop": "30px",
    "backdrop-strong": "40px"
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
    "standard": "cubic-bezier(0.8, 0, 0.2, 1)",
    "entrance": "cubic-bezier(0.1, 0.9, 0.2, 1)",
    "exit": "cubic-bezier(0.7, 0, 0.84, 0)"
  },
  "extra": {
    "acrylic-tint": "linear-gradient(180deg, rgba(255,255,255,0.75), rgba(255,255,255,0.45))",
    "acrylic-noise": "repeating-conic-gradient(rgba(0,0,0,0.015) 0% 0.5%, transparent 0% 1%)",
    "acrylic-border": "1px solid rgba(255,255,255,0.5)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A neutral, mode-aware acrylic tint (`--acrylic-tint`) layered over a heavy blur (`--blur-backdrop: 30px`, up to `--blur-backdrop-strong: 40px`) plus a fine repeating-conic noise texture (`--acrylic-noise`) that keeps the material from looking like plain frosted glass — it should read matte and slightly chalky, not glossy. Acrylic is reserved for *transient, light-dismiss* surfaces (menus, flyouts, command bars) that sit as a base layer beneath opaque, fully-legible controls.



### Defining traits

- Translucency + blur + subtle noise texture
- Light-dismiss transient surfaces (menus, flyouts)
- Mode-aware (light/dark)
- Sits beneath interactive UI as a base layer

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Never place editable or long-form text directly on the acrylic layer — always promote it to `--color-surface-strong` (near-opaque) first, then verify with 当前工程的对应校验.
- Respect `prefers-reduced-transparency`: fall back acrylic surfaces to a flat, opaque `--color-surface-strong` fill with no blur or noise.
- Light-dismiss surfaces must remain keyboard-dismissible (Escape) and trap focus appropriately — the visual "lightness" of the material shouldn't imply lighter interaction requirements.
- The noise texture is decorative only; keep its opacity low enough (`~0.015`) that it never competes with text antialiasing.



### Do

- ✅ Reserve acrylic for transient, light-dismiss chrome (menus, flyouts, command bars).
- ✅ Layer the noise texture at very low opacity — it should read as "matte," never as visible static.
- ✅ Keep all text and interactive controls on a solid surface layered above the acrylic base.

### Don't

- ❌ Use acrylic as a persistent card material for primary content — that's glassmorphism's job, not Fluent's.
- ❌ Skip the noise texture and call a plain blurred tint "acrylic" — the matte grain is what differentiates it.
- ❌ Put body text or form fields directly on the acrylic layer.

### Don't confuse this with…

*Commonly confused neighbors:* glassmorphism, liquid-glass.

vs glassmorphism: glassmorphism sits over a vivid, colorful background and is meant to be seen decoratively on persistent cards; Acrylic sits on a neutral, mode-aware base (`#f3f3f3` light / dark equivalent), always carries a noise texture, and is scoped specifically to transient light-dismiss chrome. vs Liquid Glass: Liquid Glass is a dynamic, refractive, spring-animated material; Acrylic is static, matte, and noise-textured — it never bends or highlights the content behind it.
