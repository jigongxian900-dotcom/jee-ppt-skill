# Film Grain / Noise

Slug：`film-grain`｜分类：纹理、材料与渲染｜上游年代：Analog film heritage

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/film-grain.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Subtle photographic grain over flat color
- Analog warmth and texture
- Reduces banding on gradients
- Cinematic, tactile

- 英文别名：grain, noise texture, grainy
- 上游所列来源：Adding grain/noise to fight digital sterility.
- 上游参考例：A24 film sites; premium editorial (grainy gradients).（识别线索，不表示已实看或获资产授权）
- 易混风格：[risograph](risograph.md)、[mesh-gradient](mesh-gradient.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#211d1a",
    "surface": "#2b2622",
    "surface-strong": "#35302a",
    "border": "#4a423a",
    "text": "#f2ece2",
    "text-muted": "#bdb2a3",
    "primary": "#d98c4a",
    "accent": "#7fa08f"
  },
  "radius": {
    "sm": "4px",
    "md": "8px",
    "lg": "14px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 6px rgba(0,0,0,0.35)",
    "md": "0 8px 20px rgba(0,0,0,0.42)",
    "lg": "0 18px 40px rgba(0,0,0,0.5)"
  },
  "font": {
    "sans": "'Suisse Int\\'l', 'Helvetica Neue', Arial, sans-serif",
    "display": "'Canela', 'Georgia', serif",
    "mono": "'IBM Plex Mono', ui-monospace, monospace"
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
    "standard": "cubic-bezier(0.2, 0, 0, 1)",
    "grain-image": "url(\"data:image/svg+xml",
    "grain-opacity": "0.16"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A fine, consistent `--grain-image` noise texture at `--grain-opacity` layered over every flat color surface — cards, backgrounds, buttons alike — so nothing in the interface reads as pure, sterile digital color. Warm amber `--color-primary` and muted sage `--color-accent` sit on deep umber `--color-bg`, with a serif `--font-display` (Canela) giving headlines a cinematic, editorial weight against a clean sans body.



### Defining traits

- Subtle photographic grain over flat color
- Analog warmth and texture
- Reduces banding on gradients
- Cinematic, tactile

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Never apply the grain overlay directly over live text — layer it behind text via z-index/blend-mode on the container, not across the whole viewport indiscriminately.
- `--grain-opacity` above ~0.2 begins to visually degrade contrast; keep it at or below the documented 0.16 default over any content-bearing surface.
- `--color-text-muted` warm gray must still clear 4.5:1 against the dark `--color-bg`/`--color-surface` — verify since warm dark palettes often undershoot.



### Do

- ✅ Apply grain consistently across all large flat-color surfaces so gradients/flats never look sterile.
- ✅ Keep grain opacity low and constant (~0.16) rather than varying it per component.
- ✅ Reserve the serif `--font-display` for headlines to keep the cinematic editorial tone.

### Don't

- ❌ Lay grain directly across live text glyphs.
- ❌ Crank grain opacity up for "more texture" — it degrades contrast fast.
- ❌ Use pure black/white — this style stays warm and slightly desaturated throughout.

### Don't confuse this with…

*Commonly confused neighbors:* risograph, mesh-gradient.
