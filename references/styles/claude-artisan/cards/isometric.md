# Isometric

Slug：`isometric`｜分类：纹理、材料与渲染｜上游年代：2015–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/isometric.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Parallel projection, no perspective vanishing
- 30° axonometric grids
- Cutaway rooms/cities, tiny detailed scenes
- Clean vector or soft 3D

- 英文别名：iso illustration, 2.5D
- 上游所列来源：Flat 2.5D illustration trend.
- 上游参考例：Tech explainer illustrations; game art.（识别线索，不表示已实看或获资产授权）
- 易混风格：[low-poly](low-poly.md)、[soft-3d](soft-3d.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#eef1fb",
    "surface": "#ffffff",
    "surface-strong": "#e2e7f9",
    "border": "#c7d0f0",
    "text": "#1c2340",
    "text-muted": "#5b6486",
    "primary": "#6d5ef5",
    "accent": "#14b8a6",
    "iso-shadow-a": "#4c46c9",
    "iso-shadow-b": "#8f89ff"
  },
  "radius": {
    "sm": "6px",
    "md": "10px",
    "lg": "16px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 3px 0 var(--color-iso-shadow-a)",
    "md": "6px 6px 0 var(--color-iso-shadow-a)",
    "lg": "10px 10px 0 var(--color-iso-shadow-a)"
  },
  "font": {
    "sans": "'Poppins', 'Inter', system-ui, sans-serif",
    "display": "'Poppins', system-ui, sans-serif",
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
    "iso-facet": "linear-gradient(155deg, #ffffff 0%, var(--color-surface-strong) 100%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Every "raised" surface gets a hard-offset, un-blurred shadow in `--color-iso-shadow-a` — `6px 6px 0` — instead of a soft blur, simulating the flat side-face of an axonometric block sitting at a fixed 30° projection. A secondary lighter tone (`--color-iso-shadow-b`) and a diagonal `--iso-facet` gradient stand in for the "top face" catching light versus the "side face" in shade, so even flat 2D cards read as extruded 3D volumes without an actual 3D transform.



### Defining traits

- Parallel projection, no perspective vanishing
- 30° axonometric grids
- Cutaway rooms/cities, tiny detailed scenes
- Clean vector or soft 3D

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Hard-offset shadows can be mistaken for borders by low-vision users — keep a real `--color-border` outline in addition to the shadow so shape boundaries don't rely on shadow color alone.
- The active/pressed state (shadow flush to 0) removes the only depth cue for "clicked" — pair it with a fill or icon change so state isn't shadow-only.
- Check `--color-iso-shadow-a` (`#4c46c9`) text-on-shadow combinations with 当前工程的对应校验 before using the shadow color as a text or icon color.



### Do

- ✅ Keep the shadow offset direction (down-right, 30°) identical on every block.
- ✅ Reserve the raised-shadow treatment for genuinely interactive/elevated elements.
- ✅ Use `--iso-facet` to distinguish "top" (light) vs "side" (shadow) faces consistently.

### Don't

- ❌ Blur any of the hard offset shadows — blur breaks the axonometric-block illusion.
- ❌ Mix true perspective (vanishing-point) illustration into an isometric layout.
- ❌ Rotate the shadow angle per element — one global light source only.

### Don't confuse this with…

*Commonly confused neighbors:* low-poly, soft-3d.
