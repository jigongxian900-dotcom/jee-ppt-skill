# Chromecore

Slug：`chromecore`｜分类：复古未来主义｜上游年代：2020s (evokes Y2K)

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/chromecore.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Liquid/reflective chrome surfaces and type
- Silver, mercury, iridescent reflections
- Blobby metallic 3D forms
- Futuristic, sleek, cold

- 英文别名：liquid chrome, metal type
- 上游所列来源：Revived Y2K metallic aesthetic.
- 上游参考例：2020s album covers; fashion (Balenciaga, Rui).（识别线索，不表示已实看或获资产授权）
- 易混风格：[y2k-futurism](y2k-futurism.md)、[holographic](holographic.md)、[chrome-metal](chrome-metal.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#e8eaf0",
    "surface": "#f4f5f9",
    "surface-strong": "#ffffff",
    "border": "#c3c8d6",
    "text": "#1c1b2e",
    "text-muted": "#4a4866",
    "primary": "#a78bfa",
    "accent": "#f472b6",
    "mint": "#5eead4"
  },
  "radius": {
    "sm": "16px",
    "md": "28px",
    "lg": "44px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 8px rgba(28,27,46,0.1)",
    "md": "0 10px 26px rgba(167,139,250,0.22)",
    "lg": "0 20px 48px rgba(244,114,182,0.24)"
  },
  "font": {
    "sans": "'Segoe UI', 'Helvetica Neue', system-ui, sans-serif",
    "display": "'Segoe UI', 'Trebuchet MS', system-ui, sans-serif",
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
    "standard": "cubic-bezier(0.34, 1.56, 0.64, 1)"
  },
  "extra": {
    "iridescent": "linear-gradient(120deg, #a78bfa 0%, #f472b6 33%, #5eead4 66%, #a78bfa 100%)",
    "mercury-sheen": "linear-gradient(160deg, rgba(255,255,255,0.9) 0%, rgba(255,255,255,0.2) 35%, rgba(255,255,255,0.7) 60%, rgba(255,255,255,0.1) 100%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A blobby, oversized-radius surface (`--radius-lg: 44px`) coated in a mercury sheen: a diagonal streak of near-white highlight (`--mercury-sheen`) crossing a cool-neutral fill, with an iridescent lavender→pink→mint sweep (`--iridescent`) reserved for the surfaces that should look "wet" chrome. Everything is smooth, blobby, and reflective — no hard edges, no matte flats.



### Defining traits

- Liquid/reflective chrome surfaces and type
- Silver, mercury, iridescent reflections
- Blobby metallic 3D forms
- Futuristic, sleek, cold

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- `--color-primary` (lavender) and `--color-accent` (pink) are both mid-value pastels — verify against `--color-surface`/`--color-surface-strong` with 当前工程的对应校验 before using them for text, not just fills.
- Never let the `--mercury-sheen` or `--iridescent` gradients run behind body text; keep copy on flat `--color-surface`/`--color-text`.
- The glossy, low-contrast aesthetic makes focus states easy to lose — pair focus-visible with a solid dark ring, not just a brighter sheen.



### Do

- ✅ Keep every raised shape blobby with generous, oversized radii.
- ✅ Rake a mercury highlight across every glossy surface at a consistent angle.
- ✅ Reserve the iridescent sweep for accents and active states, not full backgrounds.

### Don't

- ❌ Use sharp corners or flat matte fills — that breaks the liquid-metal illusion.
- ❌ Warm up the palette — chromecore stays cool, silver, and slightly clinical.
- ❌ Place text directly on the mercury sheen without a flat text-safe zone.

### Don't confuse this with…

*Commonly confused neighbors:* y2k-futurism, holographic, chrome-metal.

vs y2k-futurism: y2k-futurism is broader (bubble UI, translucent plastics); chromecore is specifically liquid, blobby, reflective metal. vs holographic: holographic shifts hue across a rainbow spectrum on flat surfaces; chromecore stays silver/mercury with iridescence as a restrained accent, always on 3D-blobby forms.
