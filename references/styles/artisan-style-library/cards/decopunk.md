# Decopunk

Slug：`decopunk`｜分类：复古未来主义｜上游年代：2010s–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/decopunk.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Polished Art Deco chrome and glamour
- Brighter palette than gritty dieselpunk
- Streamlined luxury machine age
- Gold, cream, chrome, geometric

- 英文别名：Deco-punk, raygun deco
- 上游所列来源：Sleeker, brighter offshoot of dieselpunk (1920s–40s).
- 上游参考例：BioShock (Rapture); The Great Gatsby (2013).（识别线索，不表示已实看或获资产授权）
- 易混风格：[dieselpunk](dieselpunk.md)、[art-deco](art-deco.md)、[streamline-moderne](streamline-moderne.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#12100a",
    "surface": "#1c1811",
    "surface-strong": "#262019",
    "border": "#caa24b",
    "text": "#f6ecd6",
    "text-muted": "#cbb98f",
    "primary": "#e3b23c",
    "accent": "#6fd3c7",
    "chrome": "#e9e4d8"
  },
  "radius": {
    "sm": "2px",
    "md": "4px",
    "lg": "8px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 4px rgba(0,0,0,0.4)",
    "md": "0 4px 16px rgba(0,0,0,0.5)",
    "lg": "0 12px 32px rgba(0,0,0,0.55)"
  },
  "font": {
    "sans": "'Century Gothic', 'Futura', system-ui, sans-serif",
    "display": "'Poiret One', 'Broadway', 'Futura', serif",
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
    "gold-gradient": "linear-gradient(135deg, #f6d787, #caa24b 45%, #8a6a24 100%)",
    "chevron-bg": "repeating-linear-gradient(115deg, rgba(202,162,75,0.08) 0 6px, transparent 6px 26px)",
    "border-metal": "1px solid transparent"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A dark near-black canvas polished with a metallic gold gradient (`--gold-gradient`) on every emphasis edge, plus a repeating chevron texture (`--chevron-bg`) at low opacity behind hero surfaces — sharp, symmetric, and geometric where dieselpunk would be gritty. Corners stay tight (2–8px), never soft, evoking machined chrome rather than hand-forged metal.



### Defining traits

- Polished Art Deco chrome and glamour
- Brighter palette than gritty dieselpunk
- Streamlined luxury machine age
- Gold, cream, chrome, geometric

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Gold-on-dark text (`--color-primary` on `--color-bg`) reads well, but verify `--color-text-muted` (#cbb98f) on `--color-surface` still clears 4.5:1 for body copy.
- `--gold-gradient` fills need a single reliable text color checked against both gradient stops (light champagne and dark bronze) — don't assume the midpoint passes.
- Keep `--chevron-bg` texture strictly decorative and low-opacity — never let it sit directly behind small text without a solid tint floor.



### Do

- ✅ Use the gold gradient consistently for emphasis edges (buttons, headers, badges) — one gold recipe, reused everywhere.
- ✅ Keep corners tight and geometric (2–8px) to preserve the "machined chrome" feel.
- ✅ Reserve teal `--color-accent` for secondary/informational accents against the gold-dominant palette.

### Don't

- ❌ Soften corners into large rounded radii — decopunk is precise and angular, not friendly.
- ❌ Let the chevron texture become a loud, high-opacity background — it's a whisper of pattern, not wallpaper.
- ❌ Mix in gritty, desaturated tones — decopunk is the *polished*, brighter sibling of dieselpunk.

### Don't confuse this with…

*Commonly confused neighbors:* dieselpunk, art-deco, streamline-moderne.
