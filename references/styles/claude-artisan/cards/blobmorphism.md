# Blobmorphism

Slug：`blobmorphism`｜分类：极简、编辑与有机｜上游年代：2019–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/blobmorphism.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Irregular gooey blob backgrounds and masks
- Bright gradient-filled blobs
- Playful, friendly, soft
- Animated morphing shapes

- 英文别名：blob design, blob shapes
- 上游所列来源：Trend of amorphous blob shapes as UI/decoration.
- 上游参考例：Dribbble blob illustration sets; startup hero backgrounds.（识别线索，不表示已实看或获资产授权）
- 易混风格：[organic-design](organic-design.md)、[claymorphism](claymorphism.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#fef6ef",
    "surface": "#ffffff",
    "surface-strong": "#fff0e0",
    "border": "#ffd9b8",
    "text": "#2c1e3a",
    "text-muted": "#6b5a7d",
    "primary": "#ff6b6b",
    "accent": "#4ecdc4",
    "yellow": "#ffd93d"
  },
  "radius": {
    "sm": "14px",
    "md": "32px 48px 28px 40px",
    "lg": "56px 40px 64px 36px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 4px 12px rgba(255,107,107,0.18)",
    "md": "0 12px 28px rgba(78,205,196,0.22)",
    "lg": "0 20px 44px rgba(255,107,107,0.24)"
  },
  "font": {
    "sans": "'Quicksand', 'Baloo 2', system-ui, sans-serif",
    "display": "'Baloo 2', 'Fredoka', system-ui, sans-serif",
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
    "standard": "cubic-bezier(0.34, 1.56, 0.64, 1)",
    "entrance": "cubic-bezier(0.34, 1.56, 0.64, 1)",
    "exit": "cubic-bezier(0.5, 0, 0.75, 0)"
  },
  "extra": {
    "blob-gradient": "linear-gradient(135deg, #ff6b6b 0%, #ffd93d 50%, #4ecdc4 100%)",
    "blob-shape-a": "32px 48px 28px 40px",
    "blob-shape-b": "48px 28px 40px 32px"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Oversized irregular blob shapes — asymmetric four-value `border-radius` strings like `--radius-md` (`32px 48px 28px 40px`) — sit behind or clip content, filled with the `--blob-gradient` (red → yellow → teal) and animated to slowly morph between `--blob-shape-a` and `--blob-shape-b`. Unlike organic-design's muted naturals, blobmorphism is loud and candy-colored: bright gradient blobs as decoration and as container shapes for cards and image masks alike.



### Defining traits

- Irregular gooey blob backgrounds and masks
- Bright gradient-filled blobs
- Playful, friendly, soft
- Animated morphing shapes

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- The shape-morphing animation (blob interpolation, hover overshoot) must respect `prefers-reduced-motion: reduce` — freeze on `--blob-shape-a` and drop the bounce easing to a simple opacity fade.
- Never place body text directly over `--blob-gradient` — the gradient spans light yellow to saturated red/teal and will fail contrast at some point along it; put text on flat `--color-surface` instead.
- `--color-text-muted` (#6b5a7d) on `--color-bg` (#fef6ef) needs verification at small sizes — reserve for secondary labels ≥14px.



### Do

- ✅ Keep blobs as background/decoration or container shape, never as the direct surface for body text.
- ✅ Vary blob-shape values slightly per instance so they don't look like one stamped asset repeated.
- ✅ Pair blob shapes with rounded-but-simple typography (`--font-display`) to keep the whole system friendly.

### Don't

- ❌ Use sharp/angular typography or hairline rules — it fights the soft, gooey premise.
- ❌ Overuse the full three-stop gradient on small UI chrome; save it for hero-scale shapes.
- ❌ Let blobs clip interactive controls (buttons, close icons) — keep hit targets inside the shape's rectangular bounds.

### Don't confuse this with…

*Commonly confused neighbors:* organic-design, claymorphism.
