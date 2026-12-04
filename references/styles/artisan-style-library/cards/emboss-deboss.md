# Emboss / Deboss

Slug：`emboss-deboss`｜分类：拟物与触感｜上游年代：2000s–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/emboss-deboss.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Type looks stamped into or raised from the surface
- Subtle 1px light/dark text-shadow pair
- Works on textured/tinted backgrounds
- Tactile, premium feel

- 英文别名：letterpress UI, pressed type
- 上游所列来源：Print letterpress heritage adapted to screen (text-shadow technique).
- 上游参考例：Letterpress text effects on textured web headers (~2010).（识别线索，不表示已实看或获资产授权）
- 易混风格：[neumorphism](neumorphism.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#dbd6cb",
    "surface": "#d3cebf",
    "surface-strong": "#c8c2b0",
    "border": "#b8b1a0",
    "text": "#4a4538",
    "text-muted": "#6e6857",
    "primary": "#7a5a3a",
    "accent": "#a8763f",
    "shadow-lo": "rgba(60, 55, 40, 0.45)",
    "shadow-hi": "rgba(255, 255, 250, 0.65)"
  },
  "radius": {
    "sm": "4px",
    "md": "8px",
    "lg": "14px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "1px 1px 2px var(--color-shadow-lo), -1px -1px 1px var(--color-shadow-hi)",
    "md": "inset 2px 2px 3px var(--color-shadow-lo), inset -2px -2px 3px var(--color-shadow-hi)",
    "lg": "inset 3px 3px 6px var(--color-shadow-lo), inset -3px -3px 6px var(--color-shadow-hi)"
  },
  "font": {
    "sans": "'Georgia', 'Iowan Old Style', serif",
    "display": "'Caslon', 'Georgia', serif",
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
    "standard": "cubic-bezier(0.2, 0, 0, 1)"
  },
  "extra": {
    "emboss-text": "1px 1px 0 var(--color-shadow-hi), -1px -1px 1px var(--color-shadow-lo)",
    "deboss-text": "-1px -1px 0 var(--color-shadow-hi), 1px 1px 1px var(--color-shadow-lo)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A paired 1px `text-shadow` on type only: a light shadow on one diagonal and a dark shadow on the opposite diagonal (`--emboss-text` / `--deboss-text`), read against a muted, slightly textured mid-tone surface. Embossed type looks raised off the page; deboss looks stamped in. The effect lives entirely in the text layer — the surrounding card geometry stays flat.



### Defining traits

- Type looks stamped into or raised from the surface
- Subtle 1px light/dark text-shadow pair
- Works on textured/tinted backgrounds
- Tactile, premium feel

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- The whole premise is *low* text-to-background contrast by design (light/dark shadow pair on a mid-tone surface) — verify actual contrast ratio of the text fill color itself, not the shadow, against the surface with 当前工程的对应校验.
- Never emboss/deboss body paragraphs or anything read at length; reserve the effect for headings, labels, and short UI text.
- Provide a `prefers-contrast: more` fallback that drops the dual-shadow and switches to a solid, high-contrast text color.
- Keep interactive text (links, button labels) at sufficient size — 1px shadows disappear at small font sizes on high-DPI displays, so don't use this technique below ~14px.



### Do

- ✅ Reserve emboss/deboss for headings, labels, and short UI copy.
- ✅ Keep the surrounding surface flat and muted so the text effect is the star.
- ✅ Match shadow direction to a single implied light source across the whole page.

### Don't

- ❌ Apply the shadow pair to long-form body text — it becomes an eye strain.
- ❌ Use it on saturated or busy backgrounds; it only reads on calm, low-contrast, textured surfaces.
- ❌ Combine emboss and deboss on the same word or line — pick one direction per element.

### Don't confuse this with…

*Commonly confused neighbors:* neumorphism.

vs neumorphism: neumorphism sculpts the entire *container* — a flat monochrome background where cards/buttons have soft dual-directional box-shadows pushing the whole shape in or out. Emboss/Deboss sculpts *type only*, via `text-shadow`, on a textured/tinted (not flat gray) surface — the card geometry itself stays flat.
