# Angelcore

Slug：`angelcore`｜分类：亚文化与情绪｜上游年代：2019–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/angelcore.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Cherubs, clouds, soft gold light
- White/cream/pale gold, halos
- Renaissance-painting references
- Divine, soft, romantic

- 英文别名：ethereal core
- 上游所列来源：Ethereal celestial/religious-art aesthetic.
- 上游参考例：Angelcore moodboards; Renaissance-cherub edits.（识别线索，不表示已实看或获资产授权）
- 易混风格：[fairycore](fairycore.md)、[light-academia](light-academia.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#fdf9f0",
    "surface": "#ffffff",
    "surface-strong": "#fbf1dc",
    "border": "#e8d5a8",
    "text": "#4a3f2a",
    "text-muted": "#7a6849",
    "primary": "#c9a24b",
    "accent": "#f2c98a",
    "halo": "#fff4d6"
  },
  "radius": {
    "sm": "10px",
    "md": "18px",
    "lg": "28px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 12px rgba(201,162,75,0.15)",
    "md": "0 10px 30px rgba(201,162,75,0.2)",
    "lg": "0 24px 60px rgba(201,162,75,0.25)",
    "halo": "0 0 0 8px rgba(242,201,138,0.22), 0 0 40px rgba(242,201,138,0.35)"
  },
  "font": {
    "sans": "'Cormorant Garamond', 'Georgia', serif",
    "display": "'Cormorant Garamond', 'Playfair Display', serif",
    "mono": "ui-monospace, monospace"
  },
  "text": {
    "xs": "0.75rem",
    "sm": "0.9rem",
    "base": "1.05rem",
    "lg": "1.2rem",
    "xl": "1.5rem",
    "2xl": "1.9rem",
    "3xl": "2.5rem",
    "4xl": "3.4rem",
    "5xl": "4.6rem"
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
    "standard": "cubic-bezier(0.16, 1, 0.3, 1)"
  },
  "extra": {
    "bg-image": "radial-gradient(60% 40% at 50% 0%, #fff4d6 0%, transparent 65%), var(--color-bg)",
    "halo-ring": "radial-gradient(circle, rgba(242,201,138,0.5) 0%, rgba(242,201,138,0) 70%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A pale gold halo (`--halo-ring`, `--shadow-halo`) radiating from key surfaces against a cream-and-white field, quoting Renaissance religious painting rather than internet-cute. Typography leans entirely on a classical serif (`Cormorant Garamond`) with generous type scale jumps, and the page background itself carries a soft radial gold wash (`--bg-image`) as if lit from above.



### Defining traits

- Cherubs, clouds, soft gold light
- White/cream/pale gold, halos
- Renaissance-painting references
- Divine, soft, romantic

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- `--color-primary` (muted gold) on `--color-bg` (cream) is a low-contrast pairing by design — verify with 当前工程的对应校验 and use `--color-text` (dark brown) for any text that must be reliably legible, reserving gold for large display type and decorative accents only.
- The serif `--font-sans`/`--font-display` at large x-heights can still read thin at small sizes on low-DPI screens — bump `font-weight` slightly for body text under `--text-base`.
- Halo glow effects must never replace a solid focus outline — always pair `--shadow-halo` with a crisp `--color-text` or `--color-primary` 2px outline for keyboard focus.



### Do

- ✅ Center the gold radial wash (`--bg-image`) as an ambient top-down light source across the whole page.
- ✅ Use serif type consistently for both body and display — mixing in a sans body font breaks the Renaissance reference.
- ✅ Reserve `--shadow-halo` for the single most important surface on a screen (hero card, primary CTA).

### Don't

- ❌ Mix in playful rounded sans fonts — they read as kawaii, not divine/classical.
- ❌ Apply halo glow to every component; it should feel like grace, not decoration.
- ❌ Use cool-toned grays or blues in shadows — every shadow here is warm gold-brown.

### Don't confuse this with…

*Commonly confused neighbors:* fairycore, light-academia.
