# Editorial / Magazine

Slug：`editorial-layout`｜分类：极简、编辑与有机｜上游年代：Print heritage → web

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/editorial-layout.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Strong typographic hierarchy, pull quotes
- Multi-column grids, large imagery
- Drop caps, captions, art-directed spreads
- Reading-first rhythm

- 英文别名：editorial design, magazine layout
- 上游所列来源：Magazine/print art direction adapted to screen.
- 上游参考例：The New York Times; Kinfolk; editorial portfolio sites.（识别线索，不表示已实看或获资产授权）
- 易混风格：[swiss-design](swiss-design.md)、[minimalism](minimalism.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#faf7f2",
    "surface": "#ffffff",
    "surface-strong": "#f0ebe1",
    "border": "#d8cfbe",
    "text": "#211d17",
    "text-muted": "#665c4a",
    "primary": "#8a2a1e",
    "accent": "#1e4f4a"
  },
  "radius": {
    "sm": "2px",
    "md": "3px",
    "lg": "4px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 3px rgba(33,29,23,0.08)",
    "md": "0 4px 14px rgba(33,29,23,0.10)",
    "lg": "0 12px 32px rgba(33,29,23,0.14)"
  },
  "font": {
    "sans": "'Helvetica Neue', system-ui, sans-serif",
    "display": "'Playfair Display', 'Georgia', serif",
    "mono": "'Courier New', ui-monospace, monospace"
  },
  "text": {
    "xs": "0.75rem",
    "sm": "0.875rem",
    "base": "1.0625rem",
    "lg": "1.25rem",
    "xl": "1.5rem",
    "2xl": "2rem",
    "3xl": "2.75rem",
    "4xl": "3.75rem",
    "5xl": "5rem"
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
    "dropcap-font": "var(--font-display)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A print-derived vertical rhythm: a serif `--font-display` (Playfair Display) carries oversized headlines (`--text-4xl`/`--text-5xl`, 3.75rem/5rem) and a large drop cap opens the first paragraph of a story, while body copy runs in a restrained sans at a slightly-larger-than-default `--text-base` (1.0625rem) for print-like readability. Layout is a real multi-column grid with images bleeding full-width between text columns and thin `--radius-sm`/`--radius-md` hairline-framed pull quotes breaking the column rhythm — the page reads like a print spread, not a component stack.



### Defining traits

- Strong typographic hierarchy, pull quotes
- Multi-column grids, large imagery
- Drop caps, captions, art-directed spreads
- Reading-first rhythm

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Multi-column text layouts must set explicit `column-gap` and reasonable measure (45–75 characters per line) — reflowing columns at narrow viewports is required, not optional.
- The oversized drop cap must not be read redundantly by screen readers (use `::first-letter` styling, not a separate DOM node) so assistive tech still hears the word intact.
- 本地适配纠偏：#665c4a 与 #faf7f2 这对候选实色的计算对比度约 6.15:1；字号会影响所用阈值，不改变两种实色本身的对比率。使用透明度、图片底或改变颜色后按最终组合复查，小字另检查实际辨识度。



### Do

- ✅ Reserve `--font-display` for headlines and pull quotes only — body text stays in `--font-sans` for readability at length.
- ✅ Let imagery bleed full-bleed between column breaks to create real print-spread drama.
- ✅ Use hairline `--color-border` rules to separate sections instead of shadow or background-color blocks.

### Don't

- ❌ Round corners past `--radius-lg` (4px) — soft corners read as app UI, not print.
- ❌ Center-align long body paragraphs; editorial typography is left-aligned/justified with a real measure.
- ❌ Skip the drop cap or pull quote on long-form pieces — they're load-bearing hierarchy cues, not optional flourishes.

### Don't confuse this with…

*Commonly confused neighbors:* swiss-design, minimalism.
