# Laserwave / Darksynth

Slug：`laserwave`｜分类：复古未来主义｜上游年代：2013–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/laserwave.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Aggressive neon on black, horror tones
- Red/purple/cyan, chrome skulls
- Cinematic, ominous
- VHS grain and glow

- 英文别名：darksynth, dreamwave
- 上游所列来源：Darker, harder subgenre of synthwave.
- 上游参考例：Perturbator; Carpenter Brut visuals.（识别线索，不表示已实看或获资产授权）
- 易混风格：[synthwave](synthwave.md)、[cyberpunk](cyberpunk.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#0a0014",
    "surface": "#170a2e",
    "surface-strong": "#23103f",
    "border": "rgba(255,43,109,0.35)",
    "text": "#f5e9ff",
    "text-muted": "#b48ecf",
    "primary": "#ff2b53",
    "accent": "#9b30ff",
    "glow-2": "#ff2b6d"
  },
  "radius": {
    "sm": "2px",
    "md": "4px",
    "lg": "8px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 0 8px rgba(255,43,83,0.45)",
    "md": "0 0 20px rgba(255,43,83,0.5), 0 0 40px rgba(155,48,255,0.25)",
    "lg": "0 0 32px rgba(255,43,83,0.6), 0 0 64px rgba(155,48,255,0.35)"
  },
  "font": {
    "sans": "'Rajdhani', 'Barlow Condensed', system-ui, sans-serif",
    "display": "'Orbitron', 'Rajdhani', system-ui, sans-serif",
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
    "standard": "cubic-bezier(0.2, 0, 0, 1)"
  },
  "extra": {
    "scanlines": "repeating-linear-gradient(0deg, rgba(255,255,255,0.03) 0px, rgba(255,255,255,0.03) 1px, transparent 1px, transparent 3px)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A near-black void (`--color-bg: #0a0014`) pierced by a double-red-and-purple laser glow — `--shadow-md`/`--shadow-lg` layer a tight crimson bloom under a wider violet bloom, with a faint `--scanlines` texture laid over everything like a VHS horror tape. Corners stay tight (`--radius-sm`/`--radius-md`, 2–4px) — nothing here is soft or friendly.



### Defining traits

- Aggressive neon on black, horror tones
- Red/purple/cyan, chrome skulls
- Cinematic, ominous
- VHS grain and glow

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- `--color-text-muted` (muted violet) on `--color-bg`/`--color-surface` is low-contrast by design for mood — verify actual body text uses `--color-text` and check with 当前工程的对应校验; reserve `--color-text-muted` for secondary/decorative labels only.
- The `--scanlines` texture and glow blooms must respect `prefers-reduced-motion` if animated (pulsing/flicker) — provide a static fallback.
- Glow alone is not a visible focus indicator on a near-black background — pair focus-visible with a solid, slightly-desaturated outline so it doesn't disappear into the ambient red/purple bloom.



### Do

- ✅ Keep corners tight and geometric — no soft, friendly rounding.
- ✅ Layer red and purple glows together (`--shadow-md`) rather than using a single neon color.
- ✅ Add the scanline texture as a subtle overlay, not a dominant pattern.

### Don't

- ❌ Soften the palette toward pastel neon — laserwave stays saturated and ominous.
- ❌ Round corners generously — that drifts toward friendly synthwave/vaporwave, not darksynth.
- ❌ Let flicker/pulse animation run without a reduced-motion fallback.

### Don't confuse this with…

*Commonly confused neighbors:* synthwave, cyberpunk.

vs synthwave: synthwave is earnest, cinematic, sun-and-grid nostalgia in magenta/cyan; laserwave is darker, harder, horror-tinged in red/purple with tighter corners and no gradient sun. vs cyberpunk: cyberpunk is dystopian HUD/data-density; laserwave is sparse, moody, and glow-driven with almost no on-screen data chrome.
