# Grunge Design

Slug：`grunge`｜分类：粗野主义与反设计｜上游年代：1990s

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/grunge.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Distressed textures, dirt, splatter, torn edges
- Chaotic overlapping type, broken legibility
- Photocopied, degraded, layered collage
- Anti-grid experimental layout

- 英文别名：dirty design, distressed design
- 上游所列来源：David Carson (Ray Gun magazine); reaction to clean corporate design.
- 上游参考例：David Carson, Ray Gun magazine (1990s).（识别线索，不表示已实看或获资产授权）
- 易混风格：[swiss-punk](swiss-punk.md)、[glitch-art](glitch-art.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#1a1815",
    "surface": "#24211c",
    "surface-strong": "#2e2a23",
    "border": "#55503f",
    "text": "#ece6d8",
    "text-muted": "#a89f8a",
    "primary": "#c1391f",
    "accent": "#d9b23c",
    "ink": "#0c0b09"
  },
  "radius": {
    "sm": "0px",
    "md": "2px",
    "lg": "0px",
    "pill": "2px"
  },
  "shadow": {
    "sm": "2px 2px 0 var(--color-ink)",
    "md": "4px 4px 0 var(--color-ink)",
    "lg": "6px 6px 0 var(--color-ink)"
  },
  "font": {
    "sans": "'Courier New', 'Special Elite', monospace",
    "display": "'Oswald', 'Impact', 'Arial Narrow', sans-serif",
    "mono": "'Courier New', ui-monospace, monospace"
  },
  "text": {
    "xs": "0.75rem",
    "sm": "0.875rem",
    "base": "1rem",
    "lg": "1.125rem",
    "xl": "1.375rem",
    "2xl": "1.9rem",
    "3xl": "2.6rem",
    "4xl": "3.6rem",
    "5xl": "5rem"
  },
  "space": {
    "1": "4px",
    "2": "7px",
    "3": "11px",
    "4": "15px",
    "6": "22px",
    "8": "30px",
    "12": "44px",
    "16": "60px",
    "24": "90px"
  },
  "ease": {
    "standard": "steps(4, end)",
    "grain-svg": "url(\"data:image/svg+xml",
    "torn-clip": "polygon(0% 2%, 3% 0%, 8% 3%, 15% 0%, 22% 2%, 30% 0%, 40% 3%, 50% 0%, 60% 2%, 70% 0%, 80% 3%, 90% 0%, 100% 2%, 100% 98%, 92% 100%, 85% 97%, 75% 100%, 65% 98%, 55% 100%, 45% 97%, 35% 100%, 25% 98%, 15% 100%, 8% 97%, 0% 100%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Layer degraded, torn-edge surfaces (`--extra-torn-clip` polygon clip-path) over a dark ink palette, with hard black offset shadows (`--shadow-sm/md/lg`) and a grain texture (`--extra-grain-svg`) baked into every panel; typography sets in a typewriter/condensed-display pairing and is allowed to overlap and partially break legibility as a texture, not a bug.



### Defining traits

- Distressed textures, dirt, splatter, torn edges
- Chaotic overlapping type, broken legibility
- Photocopied, degraded, layered collage
- Anti-grid experimental layout

### Accessibility corrections (required)

- Grain/noise overlays must stay at low opacity (≤10–15%) directly behind body text, or be excluded from text-bearing zones entirely — verify with 当前工程的对应校验 against the composited (grain + surface) color, not the flat token.
- `steps()` transitions and flicker/static effects can trigger discomfort for vestibular-sensitive users — gate them fully behind `prefers-reduced-motion: reduce`, falling back to instant state changes.
- "Broken legibility" type overlap is a deliberate texture on headlines only — never let critical body copy, form labels, or error text actually overlap or clip.



### Do

- ✅ Keep the grain (`--grain-svg`) subtle and consistent in density across all surfaces.
- ✅ Use torn/ragged edges (`--torn-clip`) as a recurring signature on card and panel boundaries.
- ✅ Let display type get expressive and overlapping — that's where the "broken" texture belongs.

### Don't

- ❌ Let torn edges or grain obscure body copy, form fields, or anything the user must read precisely.
- ❌ Smooth out the stepped transitions — a fluid ease undoes the mechanical/degraded feel.
- ❌ Overuse pure black/white contrast everywhere — the ink/paper palette should stay warm and slightly muddy, not stark.

### Don't confuse this with…

*Commonly confused neighbors:* swiss-punk, glitch-art.
