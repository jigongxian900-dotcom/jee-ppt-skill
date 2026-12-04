# Mallsoft

Slug：`mallsoft`｜分类：亚文化与情绪｜上游年代：2014–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/mallsoft.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Empty-mall photography, muzak nostalgia
- Faded teal/beige 90s retail palette
- Fountains, food courts, plants
- Melancholic consumer nostalgia

- 英文别名：mall vaporwave
- 上游所列来源：Vaporwave subgenre evoking dead shopping malls.
- 上游参考例：Mallsoft album art; dead-mall photography.（识别线索，不表示已实看或获资产授权）
- 易混风格：[vaporwave](vaporwave.md)、[liminal-spaces](liminal-spaces.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#2f3b3a",
    "surface": "#3d4c48",
    "surface-strong": "#4a5c56",
    "border": "rgba(212, 196, 168, 0.28)",
    "text": "#f1ead9",
    "text-muted": "#c9c0a8",
    "primary": "#d98fae",
    "accent": "#6fb8ae",
    "fountain": "#7fa39c",
    "marquee": "#e0b060"
  },
  "radius": {
    "sm": "3px",
    "md": "6px",
    "lg": "10px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 6px rgba(0,0,0,0.30)",
    "md": "0 6px 18px rgba(0,0,0,0.36)",
    "lg": "0 14px 34px rgba(0,0,0,0.42)",
    "haze": "inset 0 0 40px rgba(217,143,174,0.10)"
  },
  "font": {
    "sans": "'Century Gothic', 'Trebuchet MS', system-ui, sans-serif",
    "display": "'Copperplate', 'Trebuchet MS', serif",
    "mono": "'Courier New', ui-monospace, monospace"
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
    "bg-image": "radial-gradient(140% 100% at 50% -10%, #3d4c48 0%, #2f3b3a 60%, #24302f 100%)",
    "haze-fill": "linear-gradient(160deg, rgba(111,184,174,0.12), rgba(217,143,174,0.06))",
    "tile-line": "repeating-linear-gradient(90deg, rgba(212,196,168,0.05) 0 2px, transparent 2px 40px)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A faded teal-and-beige retail haze sits over every surface — a soft `--haze-fill` gradient wash plus a barely-visible `--tile-line` repeating stripe that reads as distant escalator rails or food-court tile, all lit as if by dying skylights. Radii stay small and unglamorous (real 90s retail fixtures, not app-store rounding), and corners feel slightly worn rather than crisp.



### Defining traits

- Empty-mall photography, muzak nostalgia
- Faded teal/beige 90s retail palette
- Fountains, food courts, plants
- Melancholic consumer nostalgia

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- The whole palette is intentionally low-contrast and hazy — verify `--color-text` and `--color-text-muted` against `--color-bg`/`--color-surface` with 当前工程的对应校验 and nudge text lightness up if it fails, without losing the faded mood.
- `--tile-line` and `--haze-fill` textures must stay under ~12% opacity behind text blocks; anything stronger competes with reading.
- Avoid animating the haze/vignette continuously — a static melancholic stillness is the point, and constant motion undercuts both the mood and motion-sensitivity needs.



### Do

- ✅ Keep everything slightly desaturated and dim — no surface should read as "bright."
- ✅ Reuse the `--tile-line` and `--haze-fill` textures across every large surface for cohesion.
- ✅ Let `--color-marquee` gold stand in for "signage" accents sparingly, like a lit sign in a dark corridor.

### Don't

- ❌ Saturate the palette up to full vaporwave neon — that's a different, louder style.
- ❌ Use crisp, modern radii or shadows — mallsoft fixtures are dated, not sleek.
- ❌ Overuse motion — this is a still, contemplative aesthetic, not an animated one.

### Don't confuse this with…

*Commonly confused neighbors:* vaporwave, liminal-spaces.
