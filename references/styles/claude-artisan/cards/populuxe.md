# Populuxe

Slug：`populuxe`｜分类：历史平面设计｜上游年代：1950s–early 1960s

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/populuxe.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Two-tone pastel blocking (turquoise/pink/coral/mint) on warm cream, trimmed in chrome silver
- Atomic starburst and boomerang accent shapes used sparingly as optimistic punctuation
- Bold italic wedge-shaped display type evoking tailfins and forward motion

- 英文别名：atomic populuxe, jet-age consumer style, boomerang modern
- 上游所列来源：Postwar American consumer design — the optimistic mass-market graphic language of appliance ads, diner menus, and car showrooms during the atomic-age boom (term coined by Thomas Hine).
- 上游参考例：1950s Frigidaire and Chevrolet print ads; Googie coffee-shop signage; boomerang-pattern Formica.（识别线索，不表示已实看或获资产授权）
- 易混风格：[googie](googie.md)、[streamline-moderne](streamline-moderne.md)、[mid-century-modern](mid-century-modern.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f4ede0",
    "surface": "#fffaf3",
    "surface-2": "#ffe3ec",
    "text": "#2b2320",
    "text-muted": "#6b5f56",
    "primary": "#ff6f61",
    "accent": "#1fb5a3",
    "chrome": "#c8ccd0",
    "gold": "#d4af37"
  },
  "radius": {
    "sm": "4px",
    "md": "10px",
    "lg": "20px",
    "pill": "999px"
  },
  "shadow": {
    "chrome": "0 0 0 1px #ffffff, 0 0 0 2px #c8ccd0, 0 8px 20px rgba(43,35,32,0.18)",
    "starburst": "0 10px 24px rgba(255,111,97,0.25)"
  },
  "blur": {
    "none": "0px"
  },
  "font": {
    "sans": "Futura, Century Gothic, Trebuchet MS, sans-serif",
    "display": "Futura, Century Gothic, sans-serif",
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
    "standard": "cubic-bezier(.34,1.56,.64,1)"
  },
  "extra": {
    "starburst": "conic-gradient(from 0deg, #ff6f61 0 6deg, transparent 6deg 30deg, #1fb5a3 30deg 36deg, transparent 36deg 60deg, #d4af37 60deg 66deg, transparent 66deg 90deg)",
    "boomerang-sweep": "linear-gradient(100deg, #ffe3ec 0 38%, transparent 38% 62%, rgba(31,181,163,0.16) 62% 100%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Two-tone pastel color blocking (turquoise + pink, or coral + mint) set against warm cream, trimmed in bright chrome-silver linework, with atomic starburst and boomerang shapes scattered as optimistic punctuation — never as a dense pattern, always as a handful of confident accents pointing toward "the future is now." Display type is bold, italicized, and slightly wedge-shaped, like a car's tailfin caught mid-motion.



### Defining traits

- Two-tone pastel blocking (turquoise/pink/coral/mint) on warm cream, trimmed in chrome silver
- Atomic starburst and boomerang accent shapes, used sparingly as optimistic punctuation
- Bold italic wedge-shaped display type evoking tailfins and forward motion
- Gold accent for "premium" consumer-goods moments (appliance badges, price tags)

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Body text `--color-text` (#2b2320) on `--color-bg` (#f4ede0): approximate contrast is roughly 11:1 — passes WCAG AA and AAA comfortably.
- Pastel-on-pastel is the real risk: never set body text directly on `--color-surface-2` (pink) without checking — prefer `--color-text` there too, which still clears ~9:1 against #ffe3ec.
- Chrome trim and starburst accents are decorative; buttons and links must carry contrast from fill/label color, not from the chrome ring alone.
- Coral `--color-primary` (#ff6f61) as a text color on cream fails AA for small text (~2.8:1) — reserve coral for large display headlines (≥24px bold) or fills with dark/white label text, never for small body copy.



### Do

- ✅ Keep starburst/boomerang motifs sparse — 1–2 per composition reads as confident, more than that reads as pattern noise.
- ✅ Use chrome trim as a thin double-line accent, not a heavy 3D bevel — populuxe chrome is a bright line, not a skeuomorphic knob.
- ✅ Let cream carry most of the background; pastels are accent blocks, not the whole canvas.

### Don't

- ❌ Confuse this with Googie's architectural angularity or streamline-moderne's aerodynamic curves — populuxe is graphic/product-ad styling, softer and more pastel.
- ❌ Use coral or turquoise as small body-text color on light backgrounds — check contrast first.
- ❌ Over-skeuomorph the chrome into heavy 3D bevels; keep it a flat bright trim line.

### Don't confuse this with…

*Commonly confused neighbors:* googie, streamline-moderne, mid-century-modern.
