# Cubism

Slug：`cubism`｜分类：历史平面设计｜上游年代：1907–1920s

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/cubism.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Fragmented, overlapping geometric planes viewed from multiple simultaneous perspectives
- Muted earthy ground (ochre, umber, black) punctuated by bolder collage color (sienna, blue)
- Thin black contour lines separating each plane, planes overlapping at odd angles

- 英文别名：synthetic cubism, papier collé, faceted design
- 上游所列来源：Paris, Pablo Picasso and Georges Braque, developing from analytic cubism's monochrome fracturing into synthetic cubism's collaged, multi-colored planes.
- 上游参考例：Picasso's Three Musicians and Still Life with Chair Caning; Braque's papier collé compositions.（识别线索，不表示已实看或获资产授权）
- 易混风格：[art-deco](art-deco.md)、[constructivism](constructivism.md)、[memphis-design](memphis-design.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#e8dcc3",
    "surface": "#f2e9d8",
    "surface-2": "#d9c9a3",
    "text": "#1c1610",
    "text-muted": "#5c4f3a",
    "primary": "#b5451f",
    "accent": "#2b4c6f",
    "ochre": "#c68a2e",
    "ink": "#16130f"
  },
  "radius": {
    "sm": "0px",
    "md": "2px",
    "lg": "4px",
    "pill": "999px"
  },
  "shadow": {
    "facet": "3px 3px 0 #16130f",
    "collage": "0 6px 18px rgba(22,19,15,0.28)"
  },
  "blur": {
    "none": "0px"
  },
  "font": {
    "sans": "Arial, Helvetica Neue, sans-serif",
    "display": "Georgia, Times New Roman, serif",
    "mono": "ui-monospace, monospace"
  },
  "text": {
    "xs": ".75rem",
    "sm": ".875rem",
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
    "standard": "cubic-bezier(.2,.8,.2,1)"
  },
  "extra": {
    "facet-gradient": "linear-gradient(115deg, rgba(181,69,31,0.14) 0 32%, rgba(43,76,111,0.12) 32% 61%, rgba(198,138,46,0.16) 61% 100%)",
    "collage-paper": "repeating-linear-gradient(4deg, rgba(22,19,15,0.04) 0 2px, transparent 2px 6px)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Overlapping, faceted planes seen from multiple angles at once, laid down like collaged paper cutouts — each plane a flat, slightly-off-register color with a thin black contour, planes intentionally overlapping their neighbors by a few pixels/degrees rather than sitting in clean isolation. Surfaces read as *assembled* rather than rendered: torn/cut paper edges, stenciled capital lettering fragments, faux-wood-grain or newsprint textures collaged in as background fill.



### Defining traits

- Fragmented, overlapping geometric planes viewed from multiple simultaneous perspectives
- Muted earthy ground (ochre, umber, black) punctuated by bolder collage color (sienna, blue)
- Thin black contour lines separating each plane, planes overlapping at odd angles
- Stenciled/fragmented lettering and collaged paper textures as period-accurate flourishes

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Body text `--color-text` (#1c1610) on `--color-bg` (#e8dcc3): approximate luminance contrast is roughly 12:1 — comfortably passes WCAG AA (4.5:1) and AAA (7:1) for normal text.
- Facet-plane backgrounds behind text must never drop below the same contrast ratio — place text only on the flat cream/ochre surfaces, not across a facet seam where two colors meet.
- Hard black contour lines are decorative, not a substitute for a visible focus ring; keep a distinct focus-visible outline in `--color-accent` at 2px+ with offset.
- Collage paper texture (`--collage-paper`) must stay under ~5% opacity so it never reduces effective text contrast.



### Do

- ✅ Overlap planes deliberately — a few degrees of rotation and a few px of overlap is what reads as "assembled," not messy.
- ✅ Keep contour lines thin, hard, and black — they're the connective tissue that makes fragmented planes read as one object.
- ✅ Reserve the bolder sienna/blue collage colors for a minority of the surface; let muted ochre/cream carry most of the composition.

### Don't

- ❌ Round any corners — cubism's planes are cut paper, not soft shapes; that's `--radius-sm: 0`, always.
- ❌ Let facets overlap directly on top of body copy — legibility comes first, decoration second.
- ❌ Drift into full analytic-cubism monochrome grey — this spec's palette is the warmer, bolder synthetic/collage phase.

### Don't confuse this with…

*Commonly confused neighbors:* art-deco, constructivism, memphis-design.
