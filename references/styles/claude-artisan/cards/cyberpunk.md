# Cyberpunk

Slug：`cyberpunk`｜分类：复古未来主义｜上游年代：1982–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/cyberpunk.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Neon glow (cyan/magenta) on near-black
- Dense HUD/glitch overlays, mono type, scanlines
- Rain-slick megacity noir, holograms
- High-contrast, dystopian, tech-saturated

- 英文别名：cyber, high tech low life, neon noir
- 上游所列来源：Literary roots (Gibson 'Neuromancer' 1984); visual codex from Blade Runner (1982); revived by Cyberpunk 2077.
- 上游参考例：Blade Runner; Cyberpunk 2077 UI; Ghost in the Shell.（识别线索，不表示已实看或获资产授权）
- 易混风格：[synthwave](synthwave.md)、[vaporwave](vaporwave.md)、[glitch-art](glitch-art.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#05010d",
    "surface": "#0d0221",
    "surface-2": "#160a2b",
    "text": "#e8f9ff",
    "text-muted": "#7a8fa6",
    "primary": "#00fff5",
    "accent": "#ff003c",
    "magenta": "#ff00e6",
    "yellow": "#faff00",
    "border": "#00fff5"
  },
  "radius": {
    "sm": "0px",
    "md": "2px",
    "lg": "4px",
    "pill": "999px"
  },
  "shadow": {
    "glow-cyan": "0 0 6px #00fff5, 0 0 18px rgba(0,255,245,0.6)",
    "glow-magenta": "0 0 6px #ff00e6, 0 0 18px rgba(255,0,230,0.6)"
  },
  "blur": {},
  "font": {
    "sans": "'Rajdhani', 'Chakra Petch', system-ui, sans-serif",
    "display": "'Orbitron', 'Rajdhani', sans-serif",
    "mono": "'Share Tech Mono', ui-monospace, monospace"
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
    "standard": "steps(3, end)",
    "glitch": "steps(2, jump-none)"
  },
  "extra": {
    "scanline": "repeating-linear-gradient(0deg, rgba(0,255,245,0.05) 0 1px, transparent 1px 3px)",
    "neon-border": "1px solid #00fff5"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Neon glow (cyan/magenta) on near-black, dense HUD/mono type, hard clipped corners, and scanline overlays. Glow the borders and edges, not the fills. High-tech dystopian.



### Defining traits

- Neon glow (cyan/magenta) on near-black
- Dense HUD/glitch overlays, mono type, scanlines
- Rain-slick megacity noir, holograms
- High-contrast, dystopian, tech-saturated

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Saturated neon on black can shimmer at small sizes — verify body text and prefer slightly desaturated neon for reading.
- Scanlines/glitch must respect `prefers-reduced-motion` (disable the overlay).
- Keep a non-glow focus indicator too (border-color change).



### Do

- ✅ Glow edges/borders, keep fills dark.
- ✅ Use monospace/techy display type and HUD framing.
- ✅ Add restrained scanlines/glitch as atmosphere.

### Don't

- ❌ Glow everything — it becomes an unreadable blur.
- ❌ Use light backgrounds.
- ❌ Animate constantly with no reduced-motion path.

### Don't confuse this with…

*Commonly confused neighbors:* synthwave, vaporwave, glitch-art.

vs synthwave: cyberpunk is dystopian HUD/neon-noir (function-heavy); synthwave is nostalgic 80s sunset-grid (mood-heavy). vs vaporwave: vaporwave is ironic/pastel consumer nostalgia, not techno-dystopia.
