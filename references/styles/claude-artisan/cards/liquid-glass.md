# Liquid Glass

Slug：`liquid-glass`｜分类：玻璃与透明材质｜上游年代：2025–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/liquid-glass.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Dynamic 'meta-material' that bends and refracts light like a lens
- Specular edge highlights and real-time refraction of content behind
- Hierarchy through depth, not color/size
- Fluid, springy motion; concentric rounded shapes matching hardware

- 英文别名：Apple Liquid Glass, iOS 26 glass
- 上游所列来源：Apple, announced WWDC June 2025; ships in iOS/iPadOS 26, macOS Tahoe, etc.
- 上游参考例：iOS 26 / macOS Tahoe system UI (tab bars, controls, sidebars).（识别线索，不表示已实看或获资产授权）
- 易混风格：[glassmorphism](glassmorphism.md)、[frutiger-aero](frutiger-aero.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#000000",
    "surface": "rgba(255,255,255,0.06)",
    "surface-strong": "rgba(255,255,255,0.14)",
    "border": "rgba(255,255,255,0.30)",
    "specular": "rgba(255,255,255,0.65)",
    "text": "#ffffff",
    "text-muted": "rgba(235,235,245,0.60)",
    "primary": "#0a84ff",
    "accent": "#64d2ff",
    "scrim": "rgba(0,0,0,0.35)"
  },
  "radius": {
    "sm": "12px",
    "md": "20px",
    "lg": "28px",
    "pill": "999px",
    "concentric": "22px"
  },
  "shadow": {
    "sm": "0 2px 10px rgba(0,0,0,0.25)",
    "md": "0 10px 40px rgba(0,0,0,0.35)",
    "lg": "0 20px 60px rgba(0,0,0,0.45)",
    "edge": "inset 0 1px 0 rgba(255,255,255,0.55), inset 0 -1px 0 rgba(255,255,255,0.10)"
  },
  "blur": {
    "backdrop": "20px",
    "backdrop-thick": "40px"
  },
  "font": {
    "sans": "-apple-system, 'SF Pro Text', system-ui, sans-serif",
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
    "standard": "cubic-bezier(0.4, 0, 0.2, 1)",
    "spring": "cubic-bezier(0.2, 0.9, 0.1, 1.1)",
    "entrance": "cubic-bezier(0.16, 1, 0.3, 1)"
  },
  "extra": {
    "lens-highlight": "linear-gradient(135deg, rgba(255,255,255,0.55) 0%, rgba(255,255,255,0.05) 40%, rgba(255,255,255,0) 70%)",
    "refraction": "saturate(1.8) brightness(1.1)",
    "glass-border": "1px solid rgba(255,255,255,0.30)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A dynamic 'meta-material' that refracts and specular-highlights the content behind it — brighter/springier than static glassmorphism. Hierarchy comes from depth (transparency, refraction) not color or size. Use concentric rounded shapes and fluid spring motion everywhere.



### Defining traits

- Dynamic 'meta-material' that bends and refracts light like a lens
- Specular edge highlights and real-time refraction of content behind
- Hierarchy through depth, not color/size
- Fluid, springy motion; concentric rounded shapes matching hardware

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Honor the system accessibility switches: Reduced Transparency (frostier/opaque), Increased Contrast (predominant black/white + contrasting borders), Reduced Motion (kill the elastic/spring behavior).
- Depth-only hierarchy is invisible to low-vision users — pair it with real contrast and never make refraction the *only* signal.
- On the web this is an approximation; provide an opaque high-contrast fallback path.



### Do

- ✅ Match corner radius concentrically to the enclosing shape/hardware.
- ✅ Use spring/entrance easing for a live, fluid feel.
- ✅ Let content behind drive the look — busy, colorful backdrops.

### Don't

- ❌ Copy static glassmorphism and call it Liquid Glass — it must refract and move.
- ❌ Use it as flat opaque panels with a fake highlight.
- ❌ Ignore the reduced-transparency/motion settings.

### Don't confuse this with…

*Commonly confused neighbors:* glassmorphism, frutiger-aero.

vs glassmorphism: glassmorphism is a *static* frosted look (one blur value, flat highlight); Liquid Glass is Apple's 2025 *dynamic* material that refracts live content and moves with spring physics. vs Frutiger Aero: Aero is glossy skeuomorphic 2000s optimism, not a refractive material.
