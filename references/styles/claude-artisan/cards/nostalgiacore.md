# Nostalgiacore

Slug：`nostalgiacore`｜分类：亚文化与情绪｜上游年代：2019–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/nostalgiacore.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Faded photos of childhood/00s ephemera
- Warm degraded color, timestamps
- Familiar objects and places
- Wistful, comforting

- 英文别名：memorycore
- 上游所列来源：Broad nostalgia for the recent past.
- 上游参考例：Nostalgiacore compilations.（识别线索，不表示已实看或获资产授权）
- 易混风格：[webcore](webcore.md)、[vhs](vhs.md)、[mallsoft](mallsoft.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#e8dcc8",
    "surface": "#f2e9d8",
    "surface-strong": "#ede0c4",
    "border": "#b8a37e",
    "text": "#4a3d2c",
    "text-muted": "#7a6a52",
    "primary": "#c17a4e",
    "accent": "#8a9a6b",
    "sepia-tint": "rgba(163, 120, 63, 0.18)",
    "timestamp": "#e8622c"
  },
  "radius": {
    "sm": "3px",
    "md": "6px",
    "lg": "10px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 3px rgba(74, 61, 44, 0.22)",
    "md": "0 4px 10px rgba(74, 61, 44, 0.26)",
    "lg": "0 10px 24px rgba(74, 61, 44, 0.3)"
  },
  "font": {
    "sans": "'Century Gothic', 'Trebuchet MS', system-ui, sans-serif",
    "display": "'Courier New', 'Trebuchet MS', monospace",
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
    "grain-overlay": "repeating-radial-gradient(circle at 20% 30%, rgba(74,61,44,0.04) 0px, transparent 2px), repeating-radial-gradient(circle at 70% 80%, rgba(74,61,44,0.03) 0px, transparent 2px)",
    "photo-vignette": "radial-gradient(120% 100% at 50% 40%, transparent 55%, rgba(74,61,44,0.14) 100%)",
    "timestamp-font": "'Courier New', monospace"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A warm sepia `--grain-overlay` film-grain texture and a soft `--photo-vignette` darken every surface's edges, as if each panel were a scanned disposable-camera print. A monospace `--timestamp-font` orange date-stamp (`--color-timestamp`) sits in a corner of photo-bearing surfaces, exactly like an embedded camera timestamp — that stamp is the recurring signature detail that separates this from generic "vintage" styling.



### Defining traits

- Faded photos of childhood/00s ephemera
- Warm degraded color, timestamps
- Familiar objects and places
- Wistful, comforting

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Verify `--color-text` and `--color-text-muted` against the warm beige `--color-bg`/`--color-surface` with 当前工程的对应校验 — sepia palettes drift low-contrast easily and need real checking, not just "looks vintage enough."
- Keep `--grain-overlay` and `--photo-vignette` intensities low (under ~10–14% as shipped) behind any text block; never stack both at full strength on the same surface as body copy.
- The `--timestamp-font` monospace stamp is decorative metadata, not a substitute for a real accessible date/time — pair it with proper semantic markup (`<time>`) for assistive tech.



### Do

- ✅ Stamp a timestamp-styled label on photo-bearing cards for the signature detail.
- ✅ Keep the whole palette warm and slightly desaturated, never cool or crisp.
- ✅ Use grain/vignette consistently across every card so the "photo album" feels continuous.

### Don't

- ❌ Let grain or vignette intensity spike on text-heavy surfaces.
- ❌ Introduce cool blues or high-saturation neons — this palette is strictly warm sepia/olive.
- ❌ Treat the timestamp as purely decorative pixels with no real semantic time value.

### Don't confuse this with…

*Commonly confused neighbors:* webcore, vhs, mallsoft.
