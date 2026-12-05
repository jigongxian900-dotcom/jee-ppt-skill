# Cyberprep

Slug：`cyberprep`｜分类：复古未来主义｜上游年代：1990s–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/cyberprep.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Clean, bright, safe high-tech future
- White/aqua/green, glossy surfaces
- Seamless friendly tech integration
- Utopian consumer sci-fi

- 英文别名：optimistic cyberpunk
- 上游所列来源：Optimistic counterpart to dystopian cyberpunk (Frutiger-adjacent).
- 上游参考例：Mirror's Edge; early 2000s tech ads.（识别线索，不表示已实看或获资产授权）
- 易混风格：[frutiger-aero](frutiger-aero.md)、[cyberpunk](cyberpunk.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#eef9fb",
    "surface": "#ffffff",
    "surface-strong": "#dcf3f6",
    "border": "#b7e6ec",
    "text": "#0c3a3f",
    "text-muted": "#3f6c70",
    "primary": "#0fb5c4",
    "accent": "#3ddc84",
    "glossy-hi": "rgba(255, 255, 255, 0.85)"
  },
  "radius": {
    "sm": "8px",
    "md": "16px",
    "lg": "28px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 8px rgba(15, 181, 196, 0.18)",
    "md": "0 8px 20px rgba(15, 181, 196, 0.20)",
    "lg": "0 16px 36px rgba(15, 181, 196, 0.22)",
    "inset-hi": "inset 0 1px 0 rgba(255,255,255,0.9)"
  },
  "font": {
    "sans": "'Segoe UI', 'Frutiger', system-ui, sans-serif",
    "display": "'Eurostile', 'Segoe UI', sans-serif",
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
    "standard": "cubic-bezier(0.2, 0, 0, 1)",
    "entrance": "cubic-bezier(0, 0, 0, 1)",
    "exit": "cubic-bezier(0.3, 0, 1, 1)"
  },
  "extra": {
    "glossy-fill": "linear-gradient(180deg, var(--color-glossy-hi) 0%, var(--color-surface) 45%, var(--color-surface-strong) 100%)",
    "aqua-gradient": "linear-gradient(135deg, var(--color-primary), var(--color-accent))"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Everything is glossy and lit from above: a `--glossy-fill` vertical gradient (bright highlight fading to base surface) on every raised element, generous `--radius-lg` rounding, and an `--aqua-gradient` (cyan-to-mint) reserved for primary actions and hero accents. The palette stays almost entirely light — this is cyberpunk's utopian twin, tech that feels safe, clean, and friendly.



### Defining traits

- Clean, bright, safe high-tech future
- White/aqua/green, glossy surfaces
- Seamless friendly tech integration
- Utopian consumer sci-fi

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- The palette is almost entirely light-on-light (white/aqua/mint) — verify `--color-text-muted` against `--color-surface-strong` specifically, since secondary text is the most likely failure point.
- `--aqua-gradient` text-on-fill (e.g., button labels) must use white text, never `--color-text`, and should be checked at both gradient endpoints for contrast.
- Glossy inset highlights can visually mimic a focus state — keep a distinct, higher-contrast focus ring (solid `--color-primary` outline) so real focus is never mistaken for ambient sheen.



### Do

- ✅ Keep the palette bright and light — cyberprep is defined by feeling safe, not by darkness.
- ✅ Reserve `--aqua-gradient` for primary/hero actions so it stays a meaningful signal.
- ✅ Add a glossy top highlight to every raised surface for consistency.

### Don't

- ❌ Darken the background to "make it feel more techy" — that turns it into plain cyberpunk.
- ❌ Use hard, sharp corners — cyberprep rounds generously and softly.
- ❌ Add neon glow or scanline textures — those belong to the dystopian cyberpunk family, not this one.

### Don't confuse this with…

*Commonly confused neighbors:* frutiger-aero, cyberpunk.

vs frutiger-aero: frutiger-aero leans further into nature imagery (water droplets, leaves, blue skies) and Web 2.0-era skeuomorphism; cyberprep is more restrained and product/UI-focused, aqua-and-white rather than illustrative. vs cyberpunk: cyberpunk is dark, neon, dystopian, and HUD-dense; cyberprep is its direct optimistic inversion — light, glossy, and reassuring.
