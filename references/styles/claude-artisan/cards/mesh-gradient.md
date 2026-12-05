# Mesh Gradient

Slug：`mesh-gradient`｜分类：拟物与触感｜上游年代：2021–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/mesh-gradient.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Multi-point smooth gradients that blend many hues
- Organic, cloud-like color transitions
- Used as hero backgrounds
- Often animated/shifting

- 英文别名：gradient mesh, fluid gradient
- 上游所列来源：Popularized by design tools (Mesh Gradient generators, Figma plugins).
- 上游参考例：Stripe backgrounds; Apple event key art.（识别线索，不表示已实看或获资产授权）
- 易混风格：[aurora-ui](aurora-ui.md)、[holographic](holographic.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#0b0b16",
    "surface": "rgba(255, 255, 255, 0.06)",
    "surface-strong": "rgba(255, 255, 255, 0.11)",
    "border": "rgba(255, 255, 255, 0.14)",
    "text": "#f5f4fb",
    "text-muted": "rgba(245, 244, 251, 0.70)",
    "primary": "#7c6bff",
    "accent": "#ff8fd6",
    "mesh-a": "#4f46e5",
    "mesh-b": "#06b6d4",
    "mesh-c": "#f472b6",
    "mesh-d": "#fbbf24"
  },
  "radius": {
    "sm": "10px",
    "md": "16px",
    "lg": "26px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 4px 14px rgba(0,0,0,0.30)",
    "md": "0 10px 30px rgba(0,0,0,0.36)",
    "lg": "0 22px 56px rgba(0,0,0,0.42)"
  },
  "font": {
    "sans": "'Inter', system-ui, -apple-system, sans-serif",
    "display": "'Cabinet Grotesk', 'Inter', sans-serif",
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
    "entrance": "cubic-bezier(0, 0, 0, 1)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A four-plus-point color mesh (`--color-mesh-a/b/c/d`) blended into one smooth, cloud-like field that fills hero backgrounds — no visible hard stops, no radial-only symmetry. Layer UI surfaces as low-opacity glass on top so the mesh keeps moving/reading through, and optionally animate the mesh points slowly for a living-background effect.



### Defining traits

- Multi-point smooth gradients that blend many hues
- Organic, cloud-like color transitions
- Used as hero backgrounds
- Often animated/shifting

### Accessibility corrections (required)

- Mesh hues shift wildly across the canvas — text placed anywhere on it needs a 当前工程的对应校验 pass at the specific coordinates it sits over, not just an average; add a `--color-surface-strong` floor behind text blocks.
- If the mesh animates, gate it behind `prefers-reduced-motion: reduce` and freeze to a single frame.
- Keep primary CTAs off the busiest mesh intersections (where 2+ hues overlap) — place them over calmer single-hue regions or on a card.



### Do

- ✅ Use 4 mesh points minimum to avoid a plain two-color gradient look.
- ✅ Keep foreground UI on translucent-but-legible surfaces, not raw mesh.
- ✅ Slow any animation to 20s+ per cycle — fast mesh motion reads as glitchy, not fluid.

### Don't

- ❌ Use fewer than 3 mesh colors — it collapses into an ordinary gradient.
- ❌ Place body text directly on unmodified mesh.
- ❌ Animate mesh and aurora glow effects together in the same view — pick one moving background system.

### Don't confuse this with…

*Commonly confused neighbors:* aurora-ui, holographic.
