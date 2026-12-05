# Textile / Knit / Embroidery

Slug：`textile`｜分类：纹理、材料与渲染｜上游年代：Craft heritage

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/textile.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Woven, knitted, or embroidered textures
- Visible thread and stitch detail
- Warm tactile materiality
- Cozy, crafted

- 英文别名：knit, embroidered, stitched
- 上游所列来源：Simulated fabric/stitch textures.
- 上游参考例：Apparel brands; cozy holiday campaigns.（识别线索，不表示已实看或获资产授权）
- 易混风格：[skeuomorphism](skeuomorphism.md)、[papercut](papercut.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#efe6d8",
    "surface": "#f7f1e6",
    "surface-strong": "#ece0cd",
    "border": "#c9b28c",
    "text": "#3a2a20",
    "text-muted": "#6b5744",
    "primary": "#b5502f",
    "accent": "#4a6b4d",
    "thread": "#d9c299"
  },
  "radius": {
    "sm": "6px",
    "md": "10px",
    "lg": "16px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 3px rgba(58,42,32,0.12)",
    "md": "0 4px 12px rgba(58,42,32,0.16)",
    "lg": "0 10px 28px rgba(58,42,32,0.20)"
  },
  "font": {
    "sans": "'Quicksand', 'Nunito', system-ui, sans-serif",
    "display": "'Fraunces', 'Georgia', serif",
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
    "stitch-border": "repeating-linear-gradient(90deg, var(--color-thread) 0 8px, transparent 8px 16px)",
    "weave-fill": "repeating-linear-gradient(45deg, rgba(181,80,47,0.05) 0 6px, rgba(74,107,77,0.05) 6px 12px)",
    "stitch-dash": "2px dashed var(--color-thread)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Edges are sewn, not drawn: borders repeat as a `--stitch-dash` dashed thread line or a `--stitch-border` repeating hairline pattern in `--color-thread`, and any flat fill gets a faint `--weave-fill` diagonal cross-hatch (two interleaved 45°/-45° repeating gradients in primary/accent at ~5% opacity) that reads as a woven weft rather than a printed pattern.



### Defining traits

- Woven, knitted, or embroidered textures
- Visible thread and stitch detail
- Warm tactile materiality
- Cozy, crafted

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- `--stitch-dash`/`--stitch-border` are decorative-only; never use a dashed thread line as the sole affordance for an actionable border — pair with a solid state change on focus/hover.
- Keep `--weave-fill` opacity low (as tokened, ~5%) and never place it directly behind small text; verify contrast with 当前工程的对应校验 including the texture's darkest point.
- The rounded, soft `--font-sans` (Quicksand/Nunito) can compress at small sizes — check body text stays at `--text-sm` or larger for legibility.



### Do

- ✅ Use `--stitch-dash`/`--stitch-border` consistently as the "edge" language across all bordered primitives.
- ✅ Keep shadows soft and low (`--shadow-sm`/`--shadow-md`) — fabric doesn't cast crisp shadows.
- ✅ Favor warm, muted, cream-based surfaces over stark white or black.

### Don't

- ❌ Use hard 1px solid borders where a stitch treatment would read as more authentic.
- ❌ Apply `--weave-fill` at high opacity — it should whisper, not shout.
- ❌ Pair the style with cold, high-saturation neon accents.

### Don't confuse this with…

*Commonly confused neighbors:* skeuomorphism, papercut.
