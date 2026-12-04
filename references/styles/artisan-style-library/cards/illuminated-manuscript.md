# Illuminated Manuscript

Slug：`illuminated-manuscript`｜分类：历史平面设计｜上游年代：500–1500 CE

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/illuminated-manuscript.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Ornate drop caps and gold-leaf illumination
- Decorative borders, vines, marginalia
- Blackletter script
- Rich reds, blues, gold on vellum

- 英文别名：medieval manuscript, illumination
- 上游所列来源：Medieval European monastic scriptoria.
- 上游参考例：Book of Kells; Très Riches Heures.（识别线索，不表示已实看或获资产授权）
- 易混风格：[blackletter](blackletter.md)、[goth](goth.md)、[victorian](victorian.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f3e6c4",
    "surface": "#f8edd0",
    "surface-strong": "#efdbaa",
    "border": "#7a5a1e",
    "text": "#2a1a10",
    "text-muted": "#5a4632",
    "primary": "#7a1f2b",
    "accent": "#b8860b",
    "blue": "#1e3a6e",
    "gold": "#c9971f",
    "sm": "2px",
    "md": "2px",
    "lg": "2px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 3px rgba(42,26,16,0.25)",
    "md": "0 4px 10px rgba(42,26,16,0.3)",
    "lg": "0 10px 22px rgba(42,26,16,0.35)"
  },
  "font": {
    "sans": "'EB Garamond', 'Palatino', Georgia, serif",
    "display": "'UnifrakturMaguntia', 'Blackletter', 'Cinzel', serif",
    "mono": "ui-monospace, monospace"
  },
  "text": {
    "xs": "0.75rem",
    "sm": "0.875rem",
    "base": "1rem",
    "lg": "1.125rem",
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
    "standard": "cubic-bezier(0.4, 0, 0.2, 1)",
    "gilt-border": "3px solid var(--color-gold)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A gilded border rule (`--vine-rule`) — a repeating gold-then-crimson dash pattern standing in for hand-painted vine-and-leaf marginalia — frames every surface like a page margin, joined by gold corner flourishes (`--illum-corner`, four small radial dots) at each card's edges. The rule isn't reserved for headings: it runs along the nav's base and wraps cards and inputs, so gold trim reads as the page's structural grid, the way a scriptorium ruled every folio before a single letter was inked. Display type leans on a Fraktur-adjacent face (`--font-display: 'UnifrakturMaguntia'`) reserved for large drop-caps and short headlines only.



### Defining traits

- Ornate drop caps and gold-leaf illumination
- Decorative borders, vines, marginalia
- Blackletter script
- Rich reds, blues, gold on vellum

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Never set body copy in the Fraktur-flavored `--font-display` — reserve it for drop caps and short headlines; long-form text must stay in `--font-sans` (EB Garamond) at full size, since blackletter-adjacent faces fail readability past a few words.
- Gold-on-parchment (`--color-gold` on `--color-bg`) is a decorative accent, not a text color — verify any gold text against its background with 当前工程的对应校验, and default body text to `--color-text` on `--color-surface`.
- Keep the `--vine-rule` and `--illum-corner` ornament confined to borders/corners — never let it run behind body paragraphs, where its alternating gold/crimson dashes will fight reading.
- Deep jewel tones (`--color-primary` crimson, `--color-blue`) as text need a light `--color-surface` background to clear 4.5:1; don't pair them with `--color-surface-strong` without checking.



### Do

- ✅ Repeat the gilt border/corner-roundel pair on every card-like surface so gold reads as structure.
- ✅ Reserve the Fraktur-flavored display face for drop caps and short headline words only.
- ✅ Keep shadows soft and low (`--shadow-sm/md/lg`), evoking candlelight rather than hard daylight.

### Don't

- ❌ Set paragraph text in the blackletter-flavored display font.
- ❌ Run `--vine-rule` or `--illum-corner` ornament directly behind body text.
- ❌ Use pure white or stark black — every surface should sit in the warm parchment/vellum range.

### Don't confuse this with…

*Commonly confused neighbors:* blackletter, goth, victorian.
