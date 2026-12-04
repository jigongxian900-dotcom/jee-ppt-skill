# Cassette Futurism

Slug：`cassette-futurism`｜分类：复古未来主义｜上游年代：2010s–present (evokes 1970s–80s)

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/cassette-futurism.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Chunky beige/grey plastic hardware
- CRT monitors, blinking LEDs, physical switches
- Monospace amber/green terminal type
- Lo-fi analog 'future as imagined in 1979'

- 英文别名：cassette punk, analog sci-fi
- 上游所列来源：Fan term for retro-analog sci-fi tech aesthetics.
- 上游参考例：Alien (Nostromo); Severance; Fallout Pip-Boy.（识别线索，不表示已实看或获资产授权）
- 易混风格：[ascii-terminal](ascii-terminal.md)、[crt](crt.md)、[dieselpunk](dieselpunk.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#b8b09a",
    "surface": "#c9c2ad",
    "surface-strong": "#d9d2ba",
    "border": "#8a8367",
    "text": "#2a2820",
    "text-muted": "#5b5641",
    "primary": "#b5651d",
    "accent": "#ffb000",
    "screen": "#1a1c14",
    "led": "#4caf50"
  },
  "radius": {
    "sm": "3px",
    "md": "6px",
    "lg": "10px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "inset 0 1px 0 rgba(255,255,255,0.35), 0 1px 2px rgba(0,0,0,0.3)",
    "md": "inset 0 1px 0 rgba(255,255,255,0.3), 0 3px 8px rgba(0,0,0,0.35)",
    "lg": "inset 0 2px 0 rgba(255,255,255,0.25), 0 6px 16px rgba(0,0,0,0.4)"
  },
  "font": {
    "sans": "'Eurostile', 'Helvetica Neue', system-ui, sans-serif",
    "display": "'Eurostile', 'Bank Gothic', system-ui, sans-serif",
    "mono": "'VT323', 'Courier New', ui-monospace, monospace"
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
    "scanlines": "repeating-linear-gradient(0deg, rgba(0,0,0,0.15) 0px, rgba(0,0,0,0.15) 1px, transparent 1px, transparent 3px)",
    "screen-glow": "0 0 12px rgba(255,176,0,0.35)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A chunky beige/grey plastic console housing a dark CRT `--color-screen` inset: every interactive block is framed like hardware — a molded bezel (`--shadow-md` inset highlight + drop shadow), a recessed `--color-screen` panel with `--scanlines` and `--screen-glow`, and amber/green monospace readout text. The device casing is warm and matte; the screen inside is cold and glowing.



### Defining traits

- Chunky beige/grey plastic hardware
- CRT monitors, blinking LEDs, physical switches
- Monospace amber/green terminal type
- Lo-fi analog 'future as imagined in 1979'

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- `--scanlines` overlaid on text can reduce effective contrast — keep opacity low (as tokened, ~0.15) and never stack it twice on the same text block.
- Amber-on-black (`--color-accent` on `--color-screen`) reads well, but verify green `--color-led` text/background pairs too — green-on-dark can undershoot AA at small sizes.
- `--screen-glow` and any CRT flicker/scanline animation must respect `prefers-reduced-motion` — provide a static, non-animated scanline texture as the fallback.



### Do

- ✅ Always pair a plastic housing surface with a distinct dark screen surface — the contrast between the two materials is the whole style.
- ✅ Use monospace type exclusively inside "screen" surfaces; use the sans/display faces on the plastic chassis labels.
- ✅ Add tactile details — LEDs, switches, bezels — to reinforce hardware, not flat UI.

### Don't

- ❌ Put screen-style amber/green monospace text directly on the beige plastic background — keep it confined to `--color-screen` panels.
- ❌ Smooth out the toggle/switch motion — cassette futurism is mechanical and abrupt, not fluid.
- ❌ Use pure black or pure white — the whole palette is warm, slightly desaturated "old plastic."

### Don't confuse this with…

*Commonly confused neighbors:* ascii-terminal, crt, dieselpunk.

vs ascii-terminal: ascii-terminal is content rendered as text-mode glyphs anywhere on the page; cassette futurism is a physical hardware chassis (plastic bezel + screen) with terminal type only inside the screen area. vs crt: crt is the pure display-effect layer (scanlines/glow) applicable to any style; cassette futurism additionally demands the beige plastic housing and physical switches around it. vs dieselpunk: dieselpunk is riveted steel and WWII-era propaganda color; cassette futurism is molded consumer plastic and late-70s/80s computing.
