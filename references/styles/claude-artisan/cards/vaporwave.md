# Vaporwave

Slug：`vaporwave`｜分类：复古未来主义｜上游年代：2010–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/vaporwave.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Roman busts, 80s/90s consumer nostalgia, glitch
- Pink/purple/cyan sunset gradients
- Japanese katakana, marble, palm trees, grids
- Ironic, dreamy, mall-nostalgic

- 英文别名：vapor, aesthetic (A E S T H E T I C)
- 上游所列来源：Internet music/visual microgenre (~2010–2012).
- 上游参考例：Macintosh Plus 'Floral Shoppe'; vaporwave album art.（识别线索，不表示已实看或获资产授权）
- 易混风格：[synthwave](synthwave.md)、[seapunk](seapunk.md)、[mallsoft](mallsoft.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#1a0033",
    "surface": "#2d0a4e",
    "text": "#ffffff",
    "text-muted": "#c9a6ff",
    "primary": "#ff71ce",
    "accent": "#01cdfe",
    "purple": "#b967ff",
    "mint": "#05ffa1",
    "yellow": "#fffb96"
  },
  "radius": {
    "sm": "0px",
    "md": "6px",
    "lg": "12px",
    "pill": "999px"
  },
  "shadow": {
    "glow": "0 0 20px rgba(255,113,206,0.6)",
    "text-chrome": "2px 2px 0 #01cdfe, -2px -2px 0 #ff71ce"
  },
  "blur": {},
  "font": {
    "sans": "'VT323', 'Poppins', system-ui, sans-serif",
    "display": "'Monoton', 'VT323', cursive",
    "mono": "'VT323', monospace"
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
    "standard": "linear"
  },
  "extra": {
    "grid": "linear-gradient(#ff71ce 1px, transparent 1px), linear-gradient(90deg, #ff71ce 1px, transparent 1px)",
    "sunset": "linear-gradient(180deg, #ff71ce, #ff9a5a, #fffb96)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Ironic 80s/90s consumer nostalgia: pink/purple/cyan sunset gradients, Roman busts, palm trees, perspective grids, Japanese katakana, and glitch. Dreamy and kitsch.



### Defining traits

- Roman busts, 80s/90s consumer nostalgia, glitch
- Pink/purple/cyan sunset gradients
- Japanese katakana, marble, palm trees, grids
- Ironic, dreamy, mall-nostalgic

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Gradient text and neon-on-purple often fail — provide a solid-color legible variant for real content.
- Wide letter-spacing hurts readability; use it for display only.
- Offer reduced-motion for glitch/animation.



### Do

- ✅ Use sunset gradients, grids, statues, palms as motifs.
- ✅ Embrace the irony and kitsch.
- ✅ Keep functional text on solid legible surfaces.

### Don't

- ❌ Set body copy in gradient/wide-spaced display type.
- ❌ Confuse it with the harder-edged synthwave.
- ❌ Take it too seriously — it's parody.

### Don't confuse this with…

*Commonly confused neighbors:* synthwave, seapunk, mallsoft.

vs synthwave: vaporwave is ironic/pastel/statues-and-malls; synthwave is earnest 80s action-movie neon. vs seapunk: seapunk is the aquatic teal offshoot.
