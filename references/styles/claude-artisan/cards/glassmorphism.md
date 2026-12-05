# Glassmorphism

Slug：`glassmorphism`｜分类：玻璃与透明材质｜上游年代：2020–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/glassmorphism.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Frosted translucent panels via background blur
- Thin light border + subtle inner highlight
- Vivid colorful background shows through
- Layered floating cards with depth

- 英文别名：glass UI, frosted glass, glass morphism
- 上游所列来源：Coined by Michał Malewicz (2020); echoes macOS Big Sur / Windows Acrylic.
- 上游参考例：macOS Big Sur Control Center; Windows 11 Acrylic; countless 2020–2022 dashboards.（识别线索，不表示已实看或获资产授权）
- 易混风格：[liquid-glass](liquid-glass.md)、[frutiger-aero](frutiger-aero.md)、[acrylic-fluent](acrylic-fluent.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#0f172a",
    "bg-gradient-a": "#1e3a8a",
    "bg-gradient-b": "#7c3aed",
    "surface": "rgba(255, 255, 255, 0.10)",
    "surface-strong": "rgba(255, 255, 255, 0.18)",
    "border": "rgba(255, 255, 255, 0.22)",
    "text": "#f8fafc",
    "text-muted": "rgba(248, 250, 252, 0.72)",
    "primary": "#38bdf8",
    "accent": "#e879f9"
  },
  "radius": {
    "sm": "10px",
    "md": "16px",
    "lg": "24px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 4px 16px rgba(0,0,0,0.18)",
    "md": "0 8px 32px rgba(0,0,0,0.28)",
    "lg": "0 16px 48px rgba(0,0,0,0.36)",
    "inset-hi": "inset 0 1px 0 rgba(255,255,255,0.35)"
  },
  "blur": {
    "backdrop": "16px",
    "backdrop-strong": "28px"
  },
  "font": {
    "sans": "'Inter', system-ui, -apple-system, sans-serif",
    "display": "'Inter', system-ui, sans-serif",
    "mono": "'JetBrains Mono', ui-monospace, monospace"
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
    "entrance": "cubic-bezier(0, 0, 0, 1)",
    "exit": "cubic-bezier(0.3, 0, 1, 1)"
  },
  "extra": {
    "bg-image": "radial-gradient(120% 120% at 0% 0%, #1e3a8a 0%, #0f172a 55%, #7c3aed 120%)",
    "glass-fill": "linear-gradient(135deg, rgba(255,255,255,0.18), rgba(255,255,255,0.06))",
    "glass-border": "1px solid rgba(255,255,255,0.22)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Frosted translucent panel: `backdrop-filter: blur()` + a 1px light top border + a subtle inner highlight, floating over a vivid gradient. Repeat the exact same glass recipe on every raised surface — the material must feel like one system, not stickers.



### Defining traits

- Frosted translucent panels via background blur
- Thin light border + subtle inner highlight
- Vivid colorful background shows through
- Layered floating cards with depth

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Body text over glass fails contrast constantly — put a scrim (`--color-scrim`) or a tint floor behind any text block and verify with 当前工程的对应校验 (compositing the alpha).
- Provide a solid-surface fallback with `@supports not (backdrop-filter:…)` and `@media (prefers-reduced-transparency: reduce)`.
- Keep focus rings solid and high-contrast — a glowy translucent ring is not a visible focus indicator.



### Do

- ✅ Use one vivid, busy background so the blur has something to refract.
- ✅ Layer at most 2 glass levels over an opaque base.
- ✅ Tint glass fills toward the accent for state, not just change opacity.

### Don't

- ❌ Stack glass on glass on glass — it turns to mud.
- ❌ Put long-form body text directly on blur with no scrim.
- ❌ Use it on a flat/plain background where the blur does nothing.

### Don't confuse this with…

*Commonly confused neighbors:* liquid-glass, frutiger-aero, acrylic-fluent.
