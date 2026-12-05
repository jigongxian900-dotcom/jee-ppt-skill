# ASCII / Terminal / TUI

Slug：`ascii-terminal`｜分类：纹理、材料与渲染｜上游年代：1970s–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/ascii-terminal.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Monospace text-only layouts, box-drawing chars
- Green/amber phosphor on black
- Blinking cursor, ASCII art, command-line framing
- Utilitarian, hacker, nostalgic

- 英文别名：terminal UI, TUI, ANSI art, green screen
- 上游所列来源：Text-only terminals; revived as retro/hacker aesthetic.
- 上游参考例：Old DOS/Unix terminals; modern TUIs; hacker movie UIs.（识别线索，不表示已实看或获资产授权）
- 易混风格：[crt](crt.md)、[cassette-futurism](cassette-futurism.md)、[cyberpunk](cyberpunk.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#0a0e0a",
    "surface": "#0f150f",
    "text": "#33ff66",
    "text-muted": "#1f9940",
    "primary": "#33ff66",
    "accent": "#ffb000",
    "amber": "#ffb000",
    "cursor": "#33ff66",
    "dim": "#0a3d1a"
  },
  "radius": {
    "sm": "0px",
    "md": "0px",
    "lg": "0px",
    "pill": "0px"
  },
  "shadow": {
    "glow": "0 0 4px rgba(51,255,102,0.7)"
  },
  "blur": {},
  "font": {
    "sans": "'IBM Plex Mono', 'Courier New', monospace",
    "display": "'IBM Plex Mono', monospace",
    "mono": "'IBM Plex Mono', 'Courier New', monospace"
  },
  "text": {
    "xs": "0.75rem",
    "sm": "0.875rem",
    "base": "1rem",
    "lg": "1.125rem",
    "xl": "1.25rem",
    "2xl": "1.5rem",
    "3xl": "2rem",
    "4xl": "2.5rem",
    "5xl": "3rem"
  },
  "space": {
    "1": "0.5ch",
    "2": "1ch",
    "3": "1.5ch",
    "4": "2ch",
    "6": "3ch",
    "8": "4ch",
    "12": "6ch",
    "16": "8ch"
  },
  "ease": {
    "standard": "steps(1, end)"
  },
  "extra": {
    "scanline": "repeating-linear-gradient(0deg, rgba(51,255,102,0.08) 0 1px, transparent 1px 2px)",
    "border": "1px solid #33ff66"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Text-only monospace layouts with box-drawing characters, phosphor green/amber on black, a blinking cursor, and ASCII art. Utilitarian hacker nostalgia; measure spacing in `ch`.



### Defining traits

- Monospace text-only layouts, box-drawing chars
- Green/amber phosphor on black
- Blinking cursor, ASCII art, command-line framing
- Utilitarian, hacker, nostalgic

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Phosphor green on black passes, but keep font size ≥16px equivalent and avoid pure #00FF00 (use ~#33ff66).
- Blinking cursor is fine; avoid broader blinking that violates seizure/motion guidance — honor reduced-motion.
- Ensure it's real semantic HTML underneath, not ASCII images of controls.



### Do

- ✅ Use box-drawing characters and monospace alignment.
- ✅ Measure spacing in `ch`; keep a strict grid.
- ✅ Amber/green phosphor with subtle glow and scanlines.

### Don't

- ❌ Fake it with images of text (breaks a11y and selection).
- ❌ Use proportional fonts.
- ❌ Add rounded corners or shadows.

### Don't confuse this with…

*Commonly confused neighbors:* crt, cassette-futurism, cyberpunk.

vs cassette futurism: cassette-futurism is the broader *physical* retro-analog hardware aesthetic; ASCII/terminal is specifically the text-screen. vs CRT: CRT is the display artifact (scanlines/curvature) layerable on any style.
