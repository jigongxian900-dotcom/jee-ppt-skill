# McBling

Slug：`mcbling`｜分类：复古未来主义｜上游年代：2003–2008

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/mcbling.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Rhinestones, glitter, hot pink, gold bling
- Flip-phone/tabloid celebrity culture
- Juicy/velour, Y2K glam
- Ostentatious, playful excess

- 英文别名：bling era, 2000s glam
- 上游所列来源：Mid-2000s pop-culture glamour aesthetic.
- 上游参考例：Paris Hilton era; early Myspace glam.（识别线索，不表示已实看或获资产授权）
- 易混风格：[y2k-futurism](y2k-futurism.md)、[barbiecore](barbiecore.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#2a0a1f",
    "surface": "#3d0f2c",
    "surface-strong": "#52123c",
    "border": "rgba(255, 214, 240, 0.35)",
    "text": "#fff2fa",
    "text-muted": "#e8b8d8",
    "primary": "#ff2ea6",
    "accent": "#ffd23f",
    "rhinestone": "#9be8ff",
    "gold": "#ffcf5c"
  },
  "radius": {
    "sm": "8px",
    "md": "16px",
    "lg": "28px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 8px rgba(255,46,166,0.30)",
    "md": "0 6px 20px rgba(255,46,166,0.35)",
    "lg": "0 14px 40px rgba(255,46,166,0.40)",
    "bling": "0 0 0 2px rgba(255,255,255,0.55) inset, 0 0 18px rgba(255,210,63,0.55)"
  },
  "font": {
    "sans": "'Comic Sans MS', 'Chalkboard SE', system-ui, sans-serif",
    "display": "'Curlz MT', 'Brush Script MT', cursive",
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
    "standard": "cubic-bezier(0.34, 1.56, 0.64, 1)",
    "glitter-fill": "linear-gradient(135deg, #ff2ea6 0%, #ff7ac6 35%, #ffd23f 100%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A hot-pink-to-gold glitter fill (`--ease-glitter-fill`) wrapped in a "rhinestone" ring: a bright inset white line plus an outer gold glow (`--shadow-bling`) that reads like a jeweled bezel around every important surface. Every raised element gets its rhinestone bezel treatment, not just the hero card.



### Defining traits

- Rhinestones, glitter, hot pink, gold bling
- Flip-phone/tabloid celebrity culture
- Juicy/velour, Y2K glam
- Ostentatious, playful excess

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- `--font-display` (Curlz MT / Brush Script) is decorative and low-legibility — restrict it to short headlines, never body copy or form labels.
- The dark magenta/plum base (`--color-bg`, `--color-surface`) needs `--color-text`/`--color-text-muted` verified with 当前工程的对应校验, especially `--color-text-muted` on `--color-surface-strong`.
- Reserve `--shadow-bling`'s glow for hover/focus/emphasis states — applied everywhere at once it becomes visual noise and buries the actual focus indicator.
- Ensure a solid, high-contrast focus outline exists independent of the decorative glow, since the glow alone is not a reliable focus signal.



### Do

- ✅ Wrap key interactive surfaces in the rhinestone bezel (`--shadow-bling`).
- ✅ Reserve the glitter-fill gradient for headline surfaces (buttons, card headers), not body backgrounds.
- ✅ Keep the base dark and jewel-toned so pink/gold accents pop like actual bling.

### Don't

- ❌ Set body paragraphs in the display cursive/script font.
- ❌ Overuse the bling glow on every element simultaneously — it should mark emphasis, not saturate the whole screen.
- ❌ Use muted, low-saturation colors — McBling is maximal, loud, and unapologetically shiny.

### Don't confuse this with…

*Commonly confused neighbors:* y2k-futurism, barbiecore.

vs y2k-futurism: y2k-futurism is chrome/metallic/tech-optimist; McBling is glitter/rhinestone/celebrity-glam with no tech motif. vs barbiecore: barbiecore is monochrome hot-pink plastic; McBling mixes pink with gold bling and jewel accents rather than staying single-hue.
