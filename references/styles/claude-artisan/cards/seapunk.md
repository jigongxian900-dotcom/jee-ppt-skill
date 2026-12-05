# Seapunk

Slug：`seapunk`｜分类：复古未来主义｜上游年代：2011–2013

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/seapunk.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Aquatic teal/cyan, dolphins, waves
- 90s CGI/Web 1.0 nostalgia
- Yin-yang, glitch, holographic
- Watery, kitschy, ironic

- 英文别名：aquatic vaporwave
- 上游所列来源：Tumblr-born internet microgenre.
- 上游参考例：Seapunk Tumblr; Rihanna 2012 SNL visuals.（识别线索，不表示已实看或获资产授权）
- 易混风格：[vaporwave](vaporwave.md)、[vectordelia](vectordelia.md)、[y2k-futurism](y2k-futurism.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#062c31",
    "surface": "#0d4750",
    "surface-strong": "#135b66",
    "border": "#00e5ff",
    "text": "#eafffc",
    "text-muted": "#9fd9d4",
    "primary": "#00e5ff",
    "accent": "#ff6ec7",
    "lime": "#a6ff3d"
  },
  "radius": {
    "sm": "4px",
    "md": "12px",
    "lg": "24px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 8px rgba(0,229,255,0.25)",
    "md": "0 8px 20px rgba(0,229,255,0.28)",
    "lg": "0 18px 40px rgba(0,229,255,0.32)"
  },
  "font": {
    "sans": "'Verdana', 'Geneva', sans-serif",
    "display": "'Papyrus', 'Herculanum', 'Verdana', sans-serif",
    "mono": "'Courier New', monospace"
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
    "standard": "cubic-bezier(0.4, 0, 0.2, 1)"
  },
  "extra": {
    "holo-gradient": "linear-gradient(120deg, #00e5ff, #ff6ec7, #a6ff3d, #00e5ff)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Cyan-teal aquatic glow over deep ocean-dark surfaces: a saturated `--color-primary` (`#00e5ff`) cyan border/glow ring on every interactive element paired with a shifting `--holo-gradient` (cyan → pink → lime → cyan) used sparingly on hero accents, evoking dolphin/Y2K-CGI nostalgia. Low-fi Web 1.0 fonts (Verdana body, Papyrus/Herculanum display) undercut the digital gloss with deliberate irony.



### Defining traits

- Aquatic teal/cyan, dolphins, waves
- 90s CGI/Web 1.0 nostalgia
- Yin-yang, glitch, holographic
- Watery, kitschy, ironic

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Cyan-on-dark-teal (`--color-primary` on `--color-surface`) is visually loud but check it still clears 4.5:1 for body text; if not, restrict cyan to large text, borders, and glows only.
- The `--holo-gradient` must never sit behind body text — reserve it for buttons, underlines, and knobs where text is either absent or high-contrast white/black.
- Verdana at small sizes on a dark, glowing background can blur under the shadow glow — keep `--shadow-sm`/`md` glows off text containers, applied only to card/button edges.



### Do

- ✅ Keep the cyan glow (`--shadow-*`) on borders and edges, never bleeding into text.
- ✅ Use `--holo-gradient` as a rare, celebratory accent — one per view, not everywhere.
- ✅ Lean into the deliberate Web 1.0 font irony (Verdana/Papyrus) rather than "fixing" it with a modern sans.

### Don't

- ❌ Overuse the holographic gradient until it becomes visual noise.
- ❌ Place text directly on the holographic gradient without a solid contrasting layer.
- ❌ Swap in a clean modern typeface — it kills the ironic Tumblr-era reference.

### Don't confuse this with…

*Commonly confused neighbors:* vaporwave, vectordelia, y2k-futurism.
