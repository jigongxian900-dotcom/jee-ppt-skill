# Liminal Spaces

Slug：`liminal-spaces`｜分类：亚文化与情绪｜上游年代：2019–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/liminal-spaces.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Empty familiar-yet-wrong places (malls, halls)
- Fluorescent lighting, worn carpet
- Uncanny emptiness and déjà-vu
- Nostalgic unease

- 英文别名：backrooms, liminal
- 上游所列来源：Internet fascination with empty transitional spaces.
- 上游参考例：The Backrooms; empty-mall photos.（识别线索，不表示已实看或获资产授权）
- 易混风格：[weirdcore](weirdcore.md)、[dreamcore](dreamcore.md)、[mallsoft](mallsoft.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#d9cf9a",
    "surface": "#e7ddab",
    "surface-strong": "#cfc188",
    "border": "#b0a267",
    "text": "#24211a",
    "text-muted": "#565034",
    "primary": "#8a6a3d",
    "accent": "#5f6b3f",
    "fluoro": "#eef0a8"
  },
  "radius": {
    "sm": "0px",
    "md": "2px",
    "lg": "2px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 4px rgba(20,18,10,0.30)",
    "md": "0 0 26px rgba(238,240,168,0.35), 0 2px 8px rgba(20,18,10,0.35)",
    "lg": "0 0 40px rgba(238,240,168,0.4), 0 6px 18px rgba(20,18,10,0.4)"
  },
  "font": {
    "sans": "'Arial', 'Helvetica Neue', system-ui, sans-serif",
    "display": "'Arial', system-ui, sans-serif",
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
    "standard": "cubic-bezier(0.4, 0, 0.2, 1)"
  },
  "extra": {
    "vignette": "radial-gradient(120% 90% at 50% 30%, transparent 45%, rgba(10,9,4,0.30) 100%)",
    "hum-line": "repeating-linear-gradient(180deg, rgba(238,240,168,0.05) 0px, transparent 2px, transparent 5px)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A jaundiced fluorescent wash — a sickly yellow-green glow (`--color-fluoro: #eef0a8`) bleeding out of every surface as a soft halo, over near-square corners and a worn beige/khaki palette that reads as old carpet and drop-ceiling tile. A radial `--vignette` darkens the frame edges so every screen feels like a photo taken alone in an empty building.



### Defining traits

- Empty familiar-yet-wrong places (malls, halls)
- Fluorescent lighting, worn carpet
- Uncanny emptiness and déjà-vu
- Nostalgic unease

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- The khaki/beige palette is intentionally low-contrast and desaturated — verify `--color-text` on `--color-bg` still clears 4.5:1 with 当前工程的对应校验; darken `--color-text` further if the mood needs pushing but contrast must not slip.
- Flicker/hum animations must respect `prefers-reduced-motion: reduce` — disable irregular opacity flicker entirely rather than slowing it, since irregular flicker is a known motion-sickness/photosensitivity trigger.
- Keep focus indicators crisp and high-contrast (a solid `--color-accent` outline) — the deliberately washed-out palette means default browser focus rings can vanish entirely.



### Do

- ✅ Keep corners near-square (0–2px) everywhere — soft radii undercut the institutional unease.
- ✅ Let the fluoro glow bleed outward from a single implied light source, not evenly.
- ✅ Use empty negative space liberally — the emptiness is the point, don't fill every gap.

### Don't

- ❌ Add saturated, cheerful accent colors — the palette must stay muted khaki/olive.
- ❌ Round corners or add soft shadows — that reads as friendly SaaS, not abandoned backrooms.
- ❌ Use rapid, jittery flicker animation without a reduced-motion fallback.

### Don't confuse this with…

*Commonly confused neighbors:* weirdcore, dreamcore, mallsoft.
