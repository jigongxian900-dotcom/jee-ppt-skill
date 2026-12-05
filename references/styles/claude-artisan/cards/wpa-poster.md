# WPA / Vintage Poster

Slug：`wpa-poster`｜分类：历史平面设计｜上游年代：1935–1943

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/wpa-poster.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Flat screen-printed color areas
- Bold simplified shapes and shadows
- Limited ink palette, gradient skies
- Optimistic public-service messaging

- 英文别名：travel poster, screenprint poster, WPA
- 上游所列来源：US Works Progress Administration Federal Art Project.
- 上游参考例：WPA national park posters; vintage airline/travel posters.（识别线索，不表示已实看或获资产授权）
- 易混风格：[mid-century-modern](mid-century-modern.md)、[risograph](risograph.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#e8d9b5",
    "surface": "#f0e6c8",
    "surface-strong": "#dcc98f",
    "border": "#1c3d5a",
    "text": "#1c1c1c",
    "text-muted": "#4a3f2c",
    "primary": "#c1502e",
    "accent": "#1c3d5a",
    "mustard": "#d69c2f"
  },
  "radius": {
    "sm": "0px",
    "md": "0px",
    "lg": "0px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "2px 2px 0 var(--color-border)",
    "md": "4px 4px 0 var(--color-border)",
    "lg": "6px 6px 0 var(--color-border)"
  },
  "font": {
    "sans": "'Futura', 'Century Gothic', sans-serif",
    "display": "'Bebas Neue', 'Futura', sans-serif",
    "mono": "ui-monospace, monospace"
  },
  "text": {
    "xs": "0.75rem",
    "sm": "0.9rem",
    "base": "1rem",
    "lg": "1.2rem",
    "xl": "1.6rem",
    "2xl": "2.2rem",
    "3xl": "3rem",
    "4xl": "4rem",
    "5xl": "5.5rem"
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
    "standard": "linear"
  },
  "extra": {
    "sky-gradient": "linear-gradient(180deg, var(--color-mustard) 0%, var(--color-primary) 55%, var(--color-accent) 100%)",
    "ink-band": "6px solid var(--color-border)",
    "sun-rays": "repeating-conic-gradient(from 0deg, var(--color-mustard) 0deg 4deg, transparent 4deg 20deg)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A flat, banded "sky gradient" — three discrete screen-print color stops, mustard to rust to ink-blue, no soft blending — paired with a thick ink-colored rule (`--ink-band`, 6px solid) that reads as the outer registration line of a limited-color print run. Every raised surface gets a heavy 3px border in the same ink color, because WPA posters were built from a handful of hand-cut screens, not infinite color. Type is set in bold condensed sans (`--font-display: 'Bebas Neue'`), always uppercase, doing the work that illustration would in a real poster.



### Defining traits

- Flat screen-printed color areas
- Bold simplified shapes and shadows
- Limited ink palette, gradient skies
- Optimistic public-service messaging

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- The limited-ink palette can produce mid-contrast pairs (mustard on ink-blue, rust on cream) that look period-correct but fail 4.5:1 — verify every text/fill pair with 当前工程的对应校验 before shipping, not just the primary text color.
- Reserve `--sky-gradient` and `--sun-rays` for decorative bands, never as a background directly under body text — flatten to a single solid ink or cream behind any paragraph.
- `linear` easing on motion can feel mechanical at speed on large elements — keep transitions short (120–150ms) and respect `prefers-reduced-motion` by disabling translate/lift effects.



### Do

- ✅ Limit the palette to the defined ink set — no fifth color sneaking in.
- ✅ Keep gradients banded/stepped, never smoothly blended, to preserve the screenprint illusion.
- ✅ Set all display type in uppercase condensed sans for the optimistic public-service voice.

### Don't

- ❌ Soften the `--ink-band` rule into a thin hairline — it must read as a bold registration mark.
- ❌ Round any corners — WPA posters were cut, printed, and trimmed square.
- ❌ Put body copy directly on the `--sky-gradient` — it's a decorative band, not a text surface.

### Don't confuse this with…

*Commonly confused neighbors:* mid-century-modern, risograph.
