# Art Nouveau

Slug：`art-nouveau`｜分类：历史平面设计｜上游年代：1890–1910

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/art-nouveau.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Organic, sinuous 'whiplash' curves from nature
- Floral and botanical ornament, flowing hair
- Muted earthy + gold palettes
- Decorative custom lettering

- 英文别名：Jugendstil, Liberty style
- 上游所列来源：Europe (Alphonse Mucha, Hector Guimard, Gustav Klimt).
- 上游参考例：Mucha's theatrical posters; Paris Métro entrances.（识别线索，不表示已实看或获资产授权）
- 易混风格：[art-deco](art-deco.md)、[solarpunk](solarpunk.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f3ead9",
    "surface": "#fbf6ec",
    "surface-strong": "#ede0c4",
    "border": "#8a6d3b",
    "text": "#2e2412",
    "text-muted": "#6b5a3c",
    "primary": "#2f5233",
    "accent": "#b8860b",
    "terracotta": "#a5502c"
  },
  "radius": {
    "sm": "6px",
    "md": "30px 6px 30px 6px",
    "lg": "60px 12px 60px 12px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 6px rgba(46,36,18,0.12)",
    "md": "0 6px 18px rgba(46,36,18,0.16)",
    "lg": "0 14px 32px rgba(46,36,18,0.2)"
  },
  "font": {
    "sans": "'Cormorant Garamond', 'EB Garamond', Georgia, serif",
    "display": "'Cinzel Decorative', 'Playfair Display', Georgia, serif",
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
    "vine-underline": "linear-gradient(90deg, transparent, var(--color-accent) 20%, var(--color-accent) 80%, transparent)",
    "gilt-border": "1px solid var(--color-accent)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

The "whiplash curve": an asymmetric, organic border-radius that bulges wide on two opposite corners and stays tight on the other two, as if the rectangle grew a vine. Pair it with a thin gilt (gold) border and a gold vine-gradient underline, echoing Guimard's cast-iron Métro entrances and Mucha's flowing botanical frames. Repeat the same asymmetric radius shape everywhere so the interface reads as one continuous organic form, not a random assortment of rounded rectangles.



### Defining traits

- Organic, sinuous "whiplash" curves from nature
- Floral and botanical ornament, flowing hair
- Muted earthy + gold palettes
- Decorative custom lettering

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- The decorative display serif (`--font-display`, Cinzel Decorative) is for short headlines only — never set body copy or form labels in it; use `--font-sans` (Cormorant/EB Garamond) at `--text-base` or larger, since light-weight serifs lose legibility below 16px.
- `--color-text-muted` on `--color-bg` (both warm mid-tones) is the pairing most likely to fail contrast — verify with 当前工程的对应校验 before using it for any label or helper text.
- Asymmetric radii can visually shift a click target's center; keep the actual hit area a full rectangle even though the drawn shape is irregular.



### Do

- ✅ Use the same asymmetric whiplash radius (two corners bulge, two stay tight) on every raised surface.
- ✅ Reserve the display serif for headlines; keep body text in a readable serif at 16px+.
- ✅ Let gold (`--color-accent`) do all the ornament work — underlines, borders, dividers — instead of adding busy botanical imagery everywhere.

### Don't

- ❌ Round all four corners evenly — that reads as generic "rounded," not whiplash.
- ❌ Set paragraphs in the decorative display font.
- ❌ Overload every surface with texture; Art Nouveau ornament is precise and sparing, not maximalist noise.

### Don't confuse this with…

*Commonly confused neighbors:* art-deco, solarpunk. vs Art Deco: Art Deco is symmetric, geometric, machine-age (chevrons, sunbursts, hard gold lines); Art Nouveau is asymmetric and organic (vines, curves, hand-drawn botanicals). vs solarpunk: solarpunk borrows nature imagery too but points forward — bright, techno-optimist, plant-covered architecture — where Art Nouveau is a fin-de-siècle decorative language rooted in illustration and ironwork.
