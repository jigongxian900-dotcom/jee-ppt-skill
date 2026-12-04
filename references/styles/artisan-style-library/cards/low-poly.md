# Low Poly

Slug：`low-poly`｜分类：纹理、材料与渲染｜上游年代：2012–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/low-poly.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Visible triangular facets and flat shading
- Crystalline geometric forms
- Gradient facet lighting
- Stylized, game-adjacent

- 英文别名：lowpoly, faceted 3D
- 上游所列来源：Stylized faceted 3D from real-time graphics constraints.
- 上游参考例：Indie game art; low-poly hero backgrounds.（识别线索，不表示已实看或获资产授权）
- 易混风格：[isometric](isometric.md)、[voxel](voxel.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#1b2a4a",
    "surface": "#24365c",
    "surface-strong": "#2f4570",
    "border": "#3c5480",
    "text": "#eef3fb",
    "text-muted": "#aebedc",
    "primary": "#ff7f5c",
    "accent": "#46e0c8",
    "facet-dark": "#16223c"
  },
  "radius": {
    "sm": "2px",
    "md": "4px",
    "lg": "6px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 6px rgba(0,0,0,0.35)",
    "md": "0 8px 20px rgba(0,0,0,0.4)",
    "lg": "0 18px 40px rgba(0,0,0,0.45)"
  },
  "font": {
    "sans": "'Space Grotesk', 'Rajdhani', system-ui, sans-serif",
    "display": "'Space Grotesk', system-ui, sans-serif",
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
    "standard": "cubic-bezier(0.2, 0, 0, 1)"
  },
  "extra": {
    "facet-corner": "polygon(0 0, 100% 0, 100% 100%, 22% 100%, 0 70%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Surfaces are cut into visible triangular facets using `clip-path: polygon(...)` (see `--facet-corner`) so a single flat-color element reads as an angular, faceted crystal rather than a smooth rounded shape. Facets alternate between a base color and a darker `--color-facet-dark` to fake flat per-triangle shading from one fixed light direction, exactly like unlit low-poly 3D renders — never a smooth gradient across the whole shape.



### Defining traits

- Visible triangular facets and flat shading
- Crystalline geometric forms
- Gradient facet lighting
- Stylized, game-adjacent

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Never clip interactive hit areas with `clip-path` in a way that shrinks the clickable region below the visual shape — keep the real click target rectangular and layer the facet as a visual-only pseudo-element.
- `--color-facet-dark` (`#16223c`) against `--color-bg` (`#1b2a4a`) is a near-invisible seam by design — never place text in that sliver; verify any text elsewhere with 当前工程的对应校验.
- Keep faceting off dense text containers (tables, forms, paragraphs) entirely — reserve it for chrome, illustration, and single-word buttons/badges.



### Do

- ✅ Keep the facet-cut angle and corner consistent across all faceted elements.
- ✅ Use `--color-facet-dark` only as a shadow sliver, never as a primary fill.
- ✅ Reserve full faceting for hero/decorative elements; keep dense-content components rectangular.

### Don't

- ❌ Shrink the actual click target to match a clipped visual corner.
- ❌ Facet every element uniformly — it should read as occasional crystalline accents, not wallpaper.
- ❌ Use smooth gradients across a whole faceted shape — shading must be flat, per-facet.

### Don't confuse this with…

*Commonly confused neighbors:* isometric, voxel.
