# macOS Vibrancy / Translucency

Slug：`macos-vibrancy`｜分类：玻璃与透明材质｜上游年代：2014–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/macos-vibrancy.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Sidebar/toolbar materials that sample and blur the desktop
- Vibrant text/icons that adapt to backdrop
- Subtle luminance blending
- System-level material tiers (menu, sidebar, HUD)

- 英文别名：vibrancy, NSVisualEffectView
- 上游所列来源：Apple OS X Yosemite (2014).
- 上游参考例：macOS Finder sidebar; Notification Center.（识别线索，不表示已实看或获资产授权）
- 易混风格：[glassmorphism](glassmorphism.md)、[liquid-glass](liquid-glass.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#dfe6ee",
    "surface": "rgba(255,255,255,0.55)",
    "surface-strong": "rgba(255,255,255,0.78)",
    "border": "rgba(0,0,0,0.08)",
    "text": "#1d1d1f",
    "text-muted": "rgba(29,29,31,0.6)",
    "primary": "#007aff",
    "accent": "#ff9f0a",
    "scrim": "rgba(255,255,255,0.4)"
  },
  "radius": {
    "sm": "8px",
    "md": "10px",
    "lg": "14px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 2px rgba(0,0,0,0.06)",
    "md": "0 8px 24px rgba(0,0,0,0.10)",
    "lg": "0 20px 48px rgba(0,0,0,0.14)",
    "inset-hi": "inset 0 1px 0 rgba(255,255,255,0.6)"
  },
  "blur": {
    "backdrop": "20px",
    "backdrop-strong": "30px"
  },
  "font": {
    "sans": "-apple-system, 'SF Pro Text', 'Helvetica Neue', system-ui, sans-serif",
    "display": "-apple-system, 'SF Pro Display', system-ui, sans-serif",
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
    "standard": "cubic-bezier(0.2, 0, 0, 1)"
  },
  "extra": {
    "bg-image": "linear-gradient(160deg, #a7c6f2 0%, #dfe6ee 45%, #f3d9c4 100%)",
    "vibrancy": "blur(var(--blur-backdrop)) saturate(1.8)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A blur-plus-saturate composite filter (`--vibrancy: blur(20px) saturate(1.8)`) applied to *system chrome* — sidebars, toolbars, notification panels — so that content-adaptive text and icons appear to pull color from whatever's behind them, boosted in saturation rather than just dimmed. Unlike decorative glass, vibrancy always sits at one of a few fixed material "tiers" (menu, sidebar, HUD, under-window) and is warm/neutral, never a loud accent color.



### Defining traits

- Sidebar/toolbar materials that sample and blur the desktop
- Vibrant text/icons that adapt to backdrop
- Subtle luminance blending
- System-level material tiers (menu, sidebar, HUD)

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Vibrancy's entire premise is content-adaptive color — this is unpredictable for contrast. Never rely on it for text; keep all readable text on an opaque `--color-surface-strong` layer and verify with 当前工程的对应校验.
- Honor "Reduce Transparency" (macOS system setting) by falling back `--vibrancy` to a flat opaque tint with no blur/saturate.
- Icon color should never be the *only* differentiator for state (selected/unselected) since vibrant tinting shifts with backdrop — pair with a background chip or outline.
- Keep material tiers consistent: don't mix a HUD-strength blur with a sidebar-strength one in the same view — it breaks the system's implied hierarchy.



### Do

- ✅ Apply vibrancy only to system chrome tiers (sidebar, toolbar, HUD, menu) — never to primary content cards.
- ✅ Use the `saturate(1.8)` boost, not just blur — that's what makes it feel "vibrant" rather than merely frosted.
- ✅ Keep interactive/readable text on a fully opaque surface layered above the vibrant material.

### Don't

- ❌ Apply vibrancy to body content or long-form reading surfaces.
- ❌ Drop the saturate boost and call plain blur "vibrancy" — desaturated blur is just frosted glass.
- ❌ Ignore the OS-level Reduce Transparency setting; it must have a real opaque fallback.

### Don't confuse this with…

*Commonly confused neighbors:* glassmorphism, liquid-glass.

vs glassmorphism: glassmorphism is decorative and used on persistent content cards over a vivid backdrop; Vibrancy is a *system material tier* reserved for chrome (sidebars, toolbars) and defined by its `saturate()` boost pulling color from the desktop, not by a colorful gradient background. vs Liquid Glass: Liquid Glass refracts and moves with spring physics as a dynamic "meta-material"; Vibrancy is static and its identity comes entirely from the saturation/luminance blend, with no refraction or specular highlight.
