# Blackletter / Gothic Type

Slug：`blackletter`｜分类：历史平面设计｜上游年代：1150–1500 (revived)

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/blackletter.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Dense angular condensed letterforms
- Ornate capitals, heavy vertical strokes
- Newspaper mastheads, tattoo, metal-band use
- Solemn, historic, dramatic

- 英文别名：Fraktur, Old English, gothic script
- 上游所列来源：Medieval European calligraphy; Gutenberg's type.
- 上游参考例：The New York Times masthead; metal-band logos.（识别线索，不表示已实看或获资产授权）
- 易混风格：[goth](goth.md)、[illuminated-manuscript](illuminated-manuscript.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#14110d",
    "surface": "#1e1a13",
    "surface-strong": "#29231a",
    "border": "#6b5b3a",
    "text": "#ece4d0",
    "text-muted": "#b9ac8a",
    "primary": "#a8232f",
    "accent": "#c9a227"
  },
  "radius": {
    "sm": "0px",
    "md": "0px",
    "lg": "0px",
    "pill": "0px"
  },
  "shadow": {
    "sm": "0 1px 0 rgba(0,0,0,0.6)",
    "md": "0 4px 12px rgba(0,0,0,0.55)",
    "lg": "0 10px 28px rgba(0,0,0,0.6)"
  },
  "font": {
    "sans": "'Century Old Style', Georgia, 'Iowan Old Style', serif",
    "display": "'UnifrakturMaguntia', 'Old English Text MT', 'Cloister Black', serif",
    "mono": "'Courier Prime', ui-monospace, monospace"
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
    "standard": "cubic-bezier(0.2, 0, 0, 1)"
  },
  "extra": {
    "rule-double": "3px double var(--color-accent)",
    "masthead-rule": "linear-gradient(180deg, var(--color-accent) 0%, var(--color-border) 100%)",
    "texture-vellum": "radial-gradient(120% 90% at 50% -10%, rgba(201,162,39,0.08), transparent 60%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A heavy double-rule border (`--rule-double: 3px double var(--color-accent)`) — an illuminated-manuscript-style frame reduced to type-only ink — wraps the nav, every card, and the primary button, so the page reads as one masthead rather than a set of unrelated panels. Display text sits in a Fraktur-flavored face (`--font-display: 'UnifrakturMaguntia'`) reserved strictly for short headline words, while everything else — body copy, buttons, labels — stays in a readable serif (`--font-sans: 'Century Old Style'`) so the dense, angular, condensed blackletter mood never compromises actual reading. A faint radial `--texture-vellum` wash sits behind the whole page like aged paper catching low light.



### Defining traits

- Dense angular condensed letterforms
- Ornate capitals, heavy vertical strokes
- Newspaper mastheads, tattoo, metal-band use
- Solemn, historic, dramatic

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Never set body copy, form labels, input text, or anything below `--text-2xl` in the Fraktur-flavored `--font-display` — genuine blackletter fails legibility at small sizes and for anyone unfamiliar with the script; restrict it to standalone headline words of a few characters.
- The dark palette (`--color-bg` near-black) with muted gold accents can drop below 4.5:1 for body text — always pair `--color-text` (not `--color-text-muted`) with `--color-bg`/`--color-surface`, and verify with 当前工程的对应校验.
- The `--texture-vellum` radial wash must stay subtle (under ~10% opacity) and never sit directly behind small text — check contrast with the texture composited in, not just the flat background color.
- Provide a non-color state indicator alongside the crimson/gold distinction (icon, text, or pattern) for colorblind users, since the palette leans on a single warm hue family.



### Do

- ✅ Reserve `--font-display` for short masthead words and card headings only.
- ✅ Repeat `--rule-double` on nav, primary button, card, and modal so it reads as one system.
- ✅ Keep corners perfectly square (`radius: 0`) everywhere — it's core to the condensed, angular mood.

### Don't

- ❌ Set body copy, inputs, or table data in the Fraktur-flavored display face.
- ❌ Round any corner — a single soft radius breaks the woodcut/type-metal illusion.
- ❌ Let `--texture-vellum` or dark-on-dark combinations sit behind text without a contrast check.

### Don't confuse this with…

*Commonly confused neighbors:* goth, illuminated-manuscript.
