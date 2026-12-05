# Dieselpunk

Slug：`dieselpunk`｜分类：复古未来主义｜上游年代：2001–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/dieselpunk.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Interwar/WWII industrial machine age
- Art Deco + military-industrial forms
- Muted metals, propaganda-poster palette
- Streamlined engines, zeppelins, riveted steel

- 英文别名：interwar retrofuturism
- 上游所列来源：Term coined ~2001; aesthetic of 1920s–1940s diesel era.
- 上游参考例：BioShock; Sky Captain and the World of Tomorrow.（识别线索，不表示已实看或获资产授权）
- 易混风格：[atompunk](atompunk.md)、[art-deco](art-deco.md)、[steampunk](steampunk.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#23201a",
    "surface": "#2e2a22",
    "surface-strong": "#3a352b",
    "border": "#6b5f45",
    "text": "#ece3cf",
    "text-muted": "#b8ab8c",
    "primary": "#b5461f",
    "accent": "#8a9a5b",
    "rivet": "#4a4436"
  },
  "radius": {
    "sm": "2px",
    "md": "3px",
    "lg": "4px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 3px rgba(0,0,0,0.5)",
    "md": "0 4px 10px rgba(0,0,0,0.55)",
    "lg": "0 10px 24px rgba(0,0,0,0.6)"
  },
  "font": {
    "sans": "'Oswald', 'Bebas Neue', 'Arial Narrow', sans-serif",
    "display": "'Bebas Neue', 'Oswald', sans-serif",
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
    "standard": "cubic-bezier(0.4, 0, 0.2, 1)"
  },
  "extra": {
    "rivet-dot": "radial-gradient(circle at 10px 10px, var(--color-rivet) 2px, transparent 2.4px)",
    "hazard-stripe": "repeating-linear-gradient(45deg, var(--color-primary) 0 10px, var(--color-accent) 10px 20px)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Riveted steel plating: hard, near-square corners (`--radius-sm`–`--radius-lg` all under 4px), a `--rivet-dot` radial pattern stamped along panel edges, and a propaganda-poster palette of rust-red primary against olive accent. Hazard stripes (`--hazard-stripe`) mark anything urgent or interactive, like stenciled factory signage.



### Defining traits

- Interwar/WWII industrial machine age
- Art Deco + military-industrial forms
- Muted metals, propaganda-poster palette
- Streamlined engines, zeppelins, riveted steel

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Rust-red primary on the dark olive/brown background needs an explicit contrast check — propaganda-poster palettes trend toward muddy mid-tones that fail AA at body-text sizes.
- Condensed display faces (`--font-display`) go illegible below ~18px — restrict them to headings and short labels, use `--font-sans` for anything longer than a phrase.
- Reserve `--hazard-stripe` for genuinely urgent/destructive states — if it's used decoratively everywhere, users can't tell what's actually a warning.



### Do

- ✅ Keep every corner near-square — dieselpunk is angular where steampunk is curved.
- ✅ Use hazard stripes as a functional warning signal, not wallpaper.
- ✅ Stencil/uppercase display type for headers and labels.

### Don't

- ❌ Round the corners or add ornate filigree — that's steampunk's territory, not this one's.
- ❌ Use bright saturated neon — the palette is muted propaganda-poster tones, not electric.
- ❌ Overuse the rivet-dot pattern as a background fill; it belongs on edges/seams.

### Don't confuse this with…

*Commonly confused neighbors:* atompunk, art-deco, steampunk.

vs atompunk: dieselpunk is 1920s–40s riveted-steel military-industrial; atompunk is 1950s–60s Googie-curved atomic optimism with chrome and pastel teal/orange. vs art-deco: art-deco is the decorative style itself (geometric ornament, gold/black luxury); dieselpunk is grittier, propaganda-poster, and utilitarian. vs steampunk: steampunk is brass/copper Victorian clockwork with curves; dieselpunk is grey steel machine-age with hard angles.
