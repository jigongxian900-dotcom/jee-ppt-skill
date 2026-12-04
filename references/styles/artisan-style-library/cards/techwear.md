# Techwear

Slug：`techwear`｜分类：亚文化与情绪｜上游年代：2014–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/techwear.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- All-black technical fabrics, straps, buckles
- Cyberpunk-utility silhouette
- Matte, tactical, waterproof
- Urban-ninja futurism

- 英文别名：cyber-utility, dark ninja
- 上游所列来源：Functional futuristic urban apparel subculture.
- 上游参考例：Acronym; techwear communities.（识别线索，不表示已实看或获资产授权）
- 易混风格：[cyberpunk](cyberpunk.md)、[gorpcore](gorpcore.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#0b0c0d",
    "surface": "#17181a",
    "surface-strong": "#212325",
    "border": "#35383b",
    "text": "#eceeef",
    "text-muted": "#9aa0a4",
    "primary": "#c8ff3d",
    "accent": "#ff5b2e",
    "strap": "#55595c"
  },
  "radius": {
    "sm": "2px",
    "md": "4px",
    "lg": "8px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 3px rgba(0,0,0,0.5)",
    "md": "0 4px 10px rgba(0,0,0,0.55)",
    "lg": "0 12px 28px rgba(0,0,0,0.6)"
  },
  "font": {
    "sans": "'Neue Haas Grotesk', 'Inter', system-ui, sans-serif",
    "display": "'Eurostile', 'Oswald', 'Inter', sans-serif",
    "mono": "'JetBrains Mono', ui-monospace, monospace"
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
    "standard": "cubic-bezier(0.3, 0, 0.15, 1)"
  },
  "extra": {
    "stitch-line": "repeating-linear-gradient(90deg, var(--color-strap) 0 6px, transparent 6px 11px)",
    "buckle-notch": "linear-gradient(135deg, transparent 8px, var(--color-border) 8px)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

The strap-and-buckle notch: surfaces are near-black matte panels (`--color-bg`/`--color-surface`) with a diagonally clipped corner (`--buckle-notch`) as if a webbing strap were cinched across it, edged with a dashed `--stitch-line` in `--color-strap` grey. A single acid-lime (`--color-primary`) glows sparingly as a functional status LED — never decorative — with a hot-orange (`--color-accent`) reserved for alerts. Everything else stays matte, tight-radius, and utilitarian.



### Defining traits

- All-black technical fabrics, straps, buckles
- Cyberpunk-utility silhouette
- Matte, tactical, waterproof
- Urban-ninja futurism

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- `--color-text-muted` (#9aa0a4) on `--color-bg` (#0b0c0d) must be checked with 当前工程的对应校验 — dark-on-dark utilitarian palettes drift below AA easily.
- The acid-lime `--color-primary` glow is a strong photosensitivity trigger if animated as a pulse — keep any "LED pulse" motion subtle and gate it behind `prefers-reduced-motion`.
- Don't rely on the clipped `--buckle-notch` corner alone to convey interactivity or state — it's a material cue, not a semantic one; pair with color/icon.



### Do

- ✅ Keep the palette almost entirely black/grey and spend the lime accent only on the truly active/primary element.
- ✅ Use the clipped-corner + stitch-line combo consistently so panels read as one garment system.
- ✅ Keep type condensed and uppercase for labels, regular case for body copy.

### Don't

- ❌ Round corners generously — softness kills the tactical read; stay at `--radius-sm`/`--radius-md`.
- ❌ Use more than two accent colors at once (lime + orange max, and rarely both).
- ❌ Add glossy highlights or glass blur — the material is matte technical fabric, not glass.

### Don't confuse this with…

*Commonly confused neighbors:* cyberpunk, gorpcore.
