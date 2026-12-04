# Pixel Art / 8-bit

Slug：`pixel-art`｜分类：纹理、材料与渲染｜上游年代：1970s–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/pixel-art.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Visible grid of chunky pixels
- Limited palettes (NES/Game Boy)
- Dithering for gradients
- Nostalgic, playful, game-y

- 英文别名：8-bit, 16-bit, retro game
- 上游所列来源：Constraint of early raster displays, now deliberate style.
- 上游参考例：Game Boy/NES games; Celeste; pixel-art portfolios.（识别线索，不表示已实看或获资产授权）
- 易混风格：[voxel](voxel.md)、[crt](crt.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#0f1e2e",
    "surface": "#1c3a4f",
    "surface-strong": "#2a5470",
    "border": "#7fd8c5",
    "text": "#eaf6f2",
    "text-muted": "#9fc9c0",
    "primary": "#f4c542",
    "accent": "#ef5b5b",
    "pixel-grid": "rgba(0, 0, 0, 0.25)"
  },
  "radius": {
    "sm": "0px",
    "md": "0px",
    "lg": "0px",
    "pill": "0px"
  },
  "shadow": {
    "sm": "4px 4px 0 #0a1622",
    "md": "6px 6px 0 #0a1622",
    "lg": "8px 8px 0 #0a1622"
  },
  "font": {
    "sans": "'Press Start 2P', 'VT323', monospace",
    "display": "'Press Start 2P', monospace",
    "mono": "'VT323', ui-monospace, monospace"
  },
  "text": {
    "xs": "0.7rem",
    "sm": "0.8rem",
    "base": "0.95rem",
    "lg": "1.1rem",
    "xl": "1.3rem",
    "2xl": "1.7rem",
    "3xl": "2.1rem",
    "4xl": "2.6rem",
    "5xl": "3.4rem"
  },
  "space": {
    "1": "8px",
    "2": "16px",
    "3": "16px",
    "4": "24px",
    "6": "32px",
    "8": "40px",
    "12": "56px",
    "16": "72px",
    "24": "96px"
  },
  "ease": {
    "standard": "steps(4, end)"
  },
  "extra": {
    "pixel-grid-bg": "linear-gradient(var(--color-pixel-grid) 1px, transparent 1px), linear-gradient(90deg, var(--color-pixel-grid) 1px, transparent 1px)",
    "dither-fill": "repeating-conic-gradient(#f4c542 0% 25%, #ef5b5b 0% 50%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

`image-rendering: pixelated` on every bitmap, `--pixel-grid-bg` (a crossed 1px `linear-gradient` grid) exposed at large sizes to make the underlying pixel unit visible, and a `--dither-fill` repeating-conic-gradient standing in for dithered gradients (real dithering, not smooth CSS gradients, simulate a limited palette). Zero border-radius and hard `NNpx NNpx 0` offset shadows keep every shape locked to the pixel grid — nothing in this style may render on a sub-pixel or anti-aliased edge.



### Defining traits

- Visible grid of chunky pixels
- Limited palettes (NES/Game Boy)
- Dithering for gradients
- Nostalgic, playful, game-y

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Pixel/bitmap display fonts (`Press Start 2P`) are hard to read at body-copy sizes — cap their use to headings/labels and use the more legible `VT323`/mono stack for any paragraph-length text, per the `--font-sans` fallback order.
- `image-rendering: pixelated` on scaled images can make thin lines vanish or moiré at non-integer zoom — always scale bitmap assets by whole-number multiples.
- Respect `prefers-reduced-motion` for the stepped loading/toggle animations — collapse to instant state changes rather than looping sprite frames.



### Do

- ✅ Scale every bitmap and grid unit by whole-number multiples only.
- ✅ Use `steps()` easing for all motion — smooth easing breaks the frame-by-frame illusion.
- ✅ Keep the palette limited to the defined tokens; simulate extra tones with `--dither-fill`, not new hex values.

### Don't

- ❌ Anti-alias or blur any edge — `image-rendering: pixelated` and hard shadows only.
- ❌ Set body text in the pixel display font below ~14px equivalent.
- ❌ Round any corner or soften any shadow.

### Don't confuse this with…

*Commonly confused neighbors:* voxel, crt.
