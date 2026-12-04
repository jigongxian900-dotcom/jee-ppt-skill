# Cottagecore

Slug：`cottagecore`｜分类：亚文化与情绪｜上游年代：2018–present (peak 2020)

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/cottagecore.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Soft floral, gingham, pastoral palettes
- Mushrooms, wildflowers, baking, cottages
- Handwritten/serif type, warm nostalgia
- Cozy, wholesome, slow-living

- 英文别名：farmcore, countrycore
- 上游所列来源：Tumblr/TikTok idealized rural life.
- 上游参考例：Cottagecore Tumblr; 'Anne with an E' moodboards.（识别线索，不表示已实看或获资产授权）
- 易混风格：[light-academia](light-academia.md)、[fairycore](fairycore.md)、[goblincore](goblincore.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f6f0e3",
    "surface": "#fffdf7",
    "surface-strong": "#ede2c8",
    "border": "#b8a473",
    "text": "#3f3423",
    "text-muted": "#6b5c3f",
    "primary": "#7a8450",
    "accent": "#c1694f",
    "gingham": "rgba(122, 132, 80, 0.16)"
  },
  "radius": {
    "sm": "6px",
    "md": "12px",
    "lg": "20px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 5px rgba(63, 52, 35, 0.10)",
    "md": "0 6px 14px rgba(63, 52, 35, 0.14)",
    "lg": "0 12px 26px rgba(63, 52, 35, 0.16)"
  },
  "font": {
    "sans": "'Nunito', system-ui, sans-serif",
    "display": "'Playfair Display', 'Lora', Georgia, serif",
    "script": "'Caveat', cursive",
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
    "standard": "cubic-bezier(0.4, 0, 0.2, 1)",
    "entrance": "cubic-bezier(0, 0, 0.2, 1)",
    "exit": "cubic-bezier(0.4, 0, 1, 1)"
  },
  "extra": {
    "stitch-border": "2px dashed var(--color-border)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Handmade domesticity: a dashed `--stitch-border` (like gingham bias tape) framing panels, a `--font-script` accent for little handwritten notes ("baked fresh!"), and a warm cream/olive/rust palette that reads like a quilt. The whole UI should feel stitched together rather than manufactured.



### Defining traits

- Soft floral, gingham, pastoral palettes
- Mushrooms, wildflowers, baking, cottages
- Handwritten/serif type, warm nostalgia
- Cozy, wholesome, slow-living

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- `--font-script` is decorative-only — never use it for body copy, form labels people must read precisely, or error text; keep those in `--font-sans`.
- Dashed `--stitch-border` at 2px can read as a focus ring; give real focus states a distinct solid outline in `--color-accent` so they aren't lost in the decoration.
- Verify `--color-text-muted` on `--color-surface-strong` (both warm mid-tones) clears 4.5:1 before shipping body text on it.



### Do

- ✅ Reserve the script font for short accent phrases, never paragraphs.
- ✅ Use the dashed stitch-border motif consistently as the style's one structural signature.
- ✅ Keep the palette warm and muted — olive, rust, cream, never a cool gray.

### Don't

- ❌ Oversaturate florals/greens into a garish, cartoonish palette — cottagecore is sun-faded, not neon.
- ❌ Use hard drop shadows or sharp corners — everything should feel soft and handmade.
- ❌ Let gingham/stitch textures compete with body text for attention.

### Don't confuse this with…

*Commonly confused neighbors:* light-academia, fairycore, goblincore.

vs light academia: light academia is about books and study; cottagecore is about gardens, baking, and domestic craft. vs fairycore: fairycore is ethereal/magical with sparkle and glow; cottagecore stays grounded and rustic. vs goblincore: goblincore is intentionally messy/muddy/"ugly-cute"; cottagecore is tidy and idealized.
