# Victorian

Slug：`victorian`｜分类：历史平面设计｜上游年代：1837–1901

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/victorian.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Dense ornamentation, filigree, flourishes
- Multiple decorative typefaces per page
- Gold, deep jewel tones, engravings
- Circus/advertising exuberance

- 英文别名：ornate Victorian, 1800s ornament
- 上游所列来源：Victorian-era Britain and US.
- 上游参考例：Victorian trade cards; circus posters.（识别线索，不表示已实看或获资产授权）
- 易混风格：[arts-and-crafts](arts-and-crafts.md)、[steampunk](steampunk.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#241713",
    "surface": "#2f1f19",
    "surface-strong": "#3a2620",
    "border": "#b8862f",
    "text": "#f2e6d0",
    "text-muted": "#cbb896",
    "primary": "#8a1f2b",
    "accent": "#b8862f",
    "emerald": "#1f4d38"
  },
  "radius": {
    "sm": "3px",
    "md": "6px",
    "lg": "10px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 3px rgba(0,0,0,0.4)",
    "md": "0 4px 14px rgba(0,0,0,0.5)",
    "lg": "0 10px 28px rgba(0,0,0,0.55)",
    "inset-gilt": "inset 0 0 0 1px rgba(184,134,47,0.5)"
  },
  "font": {
    "sans": "'Playfair Display', 'Georgia', serif",
    "display": "'UnifrakturCook', 'Playfair Display', 'Georgia', serif",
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
    "filigree-border": "2px double var(--color-accent)",
    "gilt-corner": "conic-gradient(from 45deg, var(--color-accent), #f2d98a, var(--color-accent))",
    "damask-tint": "radial-gradient(circle at 50% 50%, rgba(184,134,47,0.06) 0, transparent 65%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A gilded double-line border (`--filigree-border`, 2px double gold) framing every raised surface, with a second inset hairline (`.card::before`) 6px in to suggest an engraved plate mark — the layered-frame effect of a hand-engraved trade card or circus bill. Deep jewel-tone surfaces (`--color-surface`, near-black `--color-bg`) let the gilt border read as gold leaf against dark wood or velvet, and a faint radial `--damask-tint` behind everything hints at wallpaper texture without competing with content.



### Defining traits

- Dense ornamentation, filigree, flourishes
- Multiple decorative typefaces per page
- Gold, deep jewel tones, engravings
- Circus/advertising exuberance

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Never run body text in `--font-display` (a blackletter/UnifrakturCook face) — reserve it for large decorative headlines only; body and form text must use `--font-sans` (Playfair Display) at `--text-base` or larger, since blackletter at small sizes is close to unreadable.
- The style intentionally mixes multiple decorative typefaces per "page" — cap it at two (one display, one text) inside any single UI view so it doesn't collapse into noise; verify body copy against `--color-bg`/`--color-surface` with 当前工程的对应校验, since dark jewel tones plus muted gold text can sit close to the contrast floor.
- Keep the `--damask-tint` background glow subtle and never place it directly behind small text — verify with 当前工程的对应校验 on the actual composited color.
- Use a solid, saturated focus outline (not the muted `--color-accent` gilt line) so keyboard focus is distinguishable from decorative gold borders everywhere else on the page.



### Do

- ✅ Frame every raised surface with the same `--filigree-border` double gold line.
- ✅ Keep the jewel-tone palette (crimson, emerald, gold) to a small, deliberate set of roles.
- ✅ Reserve blackletter/display type for short, large headlines only.

### Don't

- ❌ Set body copy or form labels in the blackletter display font.
- ❌ Let ornamental borders and damask tints run behind dense data (tables, long text).
- ❌ Flatten the frame to a single solid line — the double-line "double" is the whole point.

### Don't confuse this with…

*Commonly confused neighbors:* arts-and-crafts, steampunk.

vs arts-and-crafts: Arts & Crafts is a deliberate, restrained anti-industrial reaction using one earthy palette and one repeat motif; Victorian is the maximalist commercial exuberance it was reacting against, with gilt, jewel tones, and multiple competing typefaces per page. vs steampunk: steampunk borrows Victorian ornament but bolts on visible brass machinery, rivets, and gauges as a speculative-fiction layer; plain Victorian stays period-accurate engraving and typography without the mechanical fantasy elements.
