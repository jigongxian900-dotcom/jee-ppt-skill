# Synthwave / Outrun

Slug：`synthwave`｜分类：复古未来主义｜上游年代：2009–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/synthwave.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Neon grid horizon and giant gradient sun
- Magenta/cyan on deep blue-purple night
- Chrome 80s type, palm trees, sports cars
- Retro-futuristic, cinematic, VHS glow

- 英文别名：outrun, retrowave, retro-futurism 80s
- 上游所列来源：Music-driven revival of 1980s sci-fi/action visuals.
- 上游参考例：Kavinsky 'Nightcall'; Hotline Miami; Far Cry Blood Dragon.（识别线索，不表示已实看或获资产授权）
- 易混风格：[vaporwave](vaporwave.md)、[cyberpunk](cyberpunk.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#0d0221",
    "surface": "#170a3a",
    "text": "#f6f0ff",
    "text-muted": "#9d8bd6",
    "primary": "#ff2a6d",
    "accent": "#05d9e8",
    "purple": "#d300c5",
    "orange": "#ff8b00",
    "grid": "#ff2a6d"
  },
  "radius": {
    "sm": "0px",
    "md": "4px",
    "lg": "8px",
    "pill": "999px"
  },
  "shadow": {
    "glow-pink": "0 0 8px #ff2a6d, 0 0 24px rgba(255,42,109,0.6)",
    "glow-cyan": "0 0 8px #05d9e8, 0 0 24px rgba(5,217,232,0.6)"
  },
  "blur": {},
  "font": {
    "sans": "'Kanit', 'Rajdhani', system-ui, sans-serif",
    "display": "'Monoton', 'Audiowide', cursive",
    "mono": "'Share Tech Mono', monospace"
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
    "sun": "linear-gradient(180deg, #ff8b00 0%, #ff2a6d 60%, #d300c5 100%)",
    "perspective-grid": "linear-gradient(#05d9e8 1px, transparent 1px)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Earnest 1980s sci-fi/action revival: a neon grid horizon with a giant gradient sun, magenta/cyan on deep blue-purple night, chrome 80s type, VHS glow. Cinematic retro-future.



### Defining traits

- Neon grid horizon and giant gradient sun
- Magenta/cyan on deep blue-purple night
- Chrome 80s type, palm trees, sports cars
- Retro-futuristic, cinematic, VHS glow

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Neon-on-dark body text needs verification; desaturate slightly for reading.
- Grid/sun animation should honor reduced-motion.
- Keep a solid focus indicator beyond glow.



### Do

- ✅ Use the sun+grid horizon as a signature backdrop.
- ✅ Chrome/neon display type; deep purple-blue base.
- ✅ Add subtle VHS grain/glow.

### Don't

- ❌ Make it ironic/kitsch (that's vaporwave).
- ❌ Use bright/light backgrounds.
- ❌ Neglect reduced-motion.

### Don't confuse this with…

*Commonly confused neighbors:* vaporwave, cyberpunk.

vs vaporwave: synthwave = earnest 80s neon; vaporwave = ironic mall nostalgia. vs cyberpunk: cyberpunk is dystopian HUD; synthwave is nostalgic and cinematic.
