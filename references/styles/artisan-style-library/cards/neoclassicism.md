# Neoclassicism

Slug：`neoclassicism`｜分类：历史平面设计｜上游年代：1760s–1830s

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/neoclassicism.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Strict symmetric composition, centered layouts
- Column/pediment motifs used as structural framing, not decoration
- Cream/marble-white surfaces with muted gold and deep ink accents; serif type evoking carved stone

- 英文别名：neoclassical design, Greco-Roman revival
- 上游所列来源：18th-century European revival of Greco-Roman art and architecture, prompted by the excavations of Pompeii and Herculaneum — a reaction against Baroque/Rococo excess.
- 上游参考例：The Panthéon, Paris; Jacques-Louis David's history paintings; Wedgwood's Jasperware relief medallions.（识别线索，不表示已实看或获资产授权）
- 易混风格：[baroque-rococo](baroque-rococo.md)、`egyptian-ancient-revival`（上游别名，先在目录消歧）、[victorian](victorian.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f2ede0",
    "surface": "#faf7ef",
    "surface-2": "#e3dbc7",
    "text": "#1f2733",
    "text-muted": "#5a5850",
    "primary": "#8a6d3b",
    "accent": "#2f3b52",
    "marble-vein": "#c9c0a8",
    "ink": "#14181f"
  },
  "radius": {
    "sm": "0px",
    "md": "2px",
    "lg": "4px",
    "pill": "999px"
  },
  "shadow": {
    "plinth": "0 1px 0 #ffffff inset, 0 10px 22px rgba(31,39,51,0.14)",
    "relief": "0 1px 2px rgba(31,39,51,0.22)"
  },
  "blur": {
    "none": "0px"
  },
  "font": {
    "sans": "Trajan Pro, Cinzel, Georgia, serif",
    "display": "Cinzel, Trajan Pro, serif",
    "mono": "ui-monospace, monospace"
  },
  "text": {
    "xs": ".75rem",
    "sm": ".875rem",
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
    "standard": "cubic-bezier(.4,0,.2,1)"
  },
  "extra": {
    "pediment-cap": "linear-gradient(180deg, #e3dbc7 0 3px, transparent 3px)",
    "fluted-divider": "repeating-linear-gradient(90deg, #c9c0a8 0 1px, transparent 1px 10px)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Strict bilateral symmetry framed by pared-down architectural motifs — a pediment-shaped header cap, thin fluted-column dividers between sections — rendered in cream marble and muted gold against deep ink, with carved-inscription serif type standing in for a stone lintel. Ornament is used the way classical architecture uses it: at the frame and the base, never scattered across the field.



### Defining traits

- Strict symmetric composition, centered layouts
- Column/pediment motifs used as structural framing, not decoration
- Cream/marble-white surfaces with muted gold and deep ink accents
- Serif type evoking carved stone inscriptions; restrained ornament

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Body text `--color-text` (#1f2733) on `--color-bg` (#f2ede0): approximate contrast is roughly 12.5:1 — passes WCAG AA and AAA comfortably.
- Muted gold `--color-primary` (#8a6d3b) as text on cream clears ~4.7:1 — right at the AA threshold for normal text; reserve it for large/bold headings or pair with the darker `--color-accent` for small body copy to stay safely above 4.5:1.
- Hairline gold rules and fluted dividers are structural ornament, not text — never encode meaning in a rule's presence alone.
- Keep focus rings in `--color-accent` (deep ink-blue) at 2px+ with offset against the cream surfaces; gold alone is too close to the mid-tone background to be reliably visible for low-vision users.



### Do

- ✅ Center compositions and mirror left/right groupings — symmetry is the organizing principle, not an occasional flourish.
- ✅ Use column/pediment motifs as structural framing (header caps, dividers), never as scattered decoration.
- ✅ Keep ornament restrained — a single hairline gold rule communicates more here than a heavy border would.

### Don't

- ❌ Pile on ornate scrollwork, gilt frames, or asymmetric flourishes — that's baroque-rococo's territory, the style neoclassicism was reacting against.
- ❌ Use gold as a small-text color without checking contrast against the specific surface behind it.
- ❌ Break symmetry casually — an off-center layout undercuts the entire signature move.

### Don't confuse this with…

*Commonly confused neighbors:* baroque-rococo, egyptian-ancient-revival, victorian.
