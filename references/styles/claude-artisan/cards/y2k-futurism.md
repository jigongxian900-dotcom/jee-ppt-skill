# Y2K Futurism

Slug：`y2k-futurism`｜分类：复古未来主义｜上游年代：1995–2004

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/y2k-futurism.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Glossy translucent 'blobjects' and chrome
- Metallic silver, icy blues, hot pink accents
- Bubble/inflatable UI, lens flares, starbursts
- Techno-optimism, iMac G3 / bubble tech

- 英文别名：Y2K, millennium bug aesthetic, cyber-y2k
- 上游所列来源：Turn-of-millennium optimistic tech aesthetic.
- 上游参考例：iMac G3; The Matrix marketing; early Windows XP era ads.（识别线索，不表示已实看或获资产授权）
- 易混风格：[frutiger-aero](frutiger-aero.md)、[vaporwave](vaporwave.md)、[chromecore](chromecore.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#dfe9f5",
    "surface": "#ffffff",
    "text": "#1b2a4a",
    "text-muted": "#5a6b8c",
    "primary": "#8ab6ff",
    "accent": "#c0f0ff",
    "silver": "#c7d2df",
    "lilac": "#d6c7ff",
    "hotpink": "#ff8fd6"
  },
  "radius": {
    "sm": "8px",
    "md": "18px",
    "lg": "999px",
    "pill": "999px"
  },
  "shadow": {
    "bubble": "inset 0 2px 6px rgba(255,255,255,0.9), 0 6px 14px rgba(120,160,220,0.4)",
    "chrome": "inset 0 1px 0 #ffffff, inset 0 -3px 6px rgba(0,0,0,0.15)"
  },
  "blur": {},
  "font": {
    "sans": "'Michroma', 'Eurostile', 'Arial', sans-serif",
    "display": "'Michroma', 'Orbitron', sans-serif",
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
    "standard": "cubic-bezier(0.34, 1.56, 0.64, 1)"
  },
  "extra": {
    "aqua-gel": "linear-gradient(180deg, #ffffff 0%, #c0f0ff 45%, #8ab6ff 100%)",
    "chrome-metal": "linear-gradient(180deg, #f4f8ff, #c7d2df 50%, #9fb0c4 51%, #eef3fb)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Turn-of-millennium techno-optimism: glossy translucent 'blobjects' and chrome, metallic silver + icy blue + hot-pink accents, bubble/inflatable UI, lens flares and starbursts.



### Defining traits

- Glossy translucent 'blobjects' and chrome
- Metallic silver, icy blues, hot pink accents
- Bubble/inflatable UI, lens flares, starbursts
- Techno-optimism, iMac G3 / bubble tech

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Glossy highlights can wash out text — keep labels on the matte part and verify contrast.
- Icy-blue-on-white is often too light; darken text.
- Don't rely on shine for state.



### Do

- ✅ Use aqua-gel gloss, chrome, bubble shapes.
- ✅ Silver + icy blue + hot-pink accents.
- ✅ Add tasteful lens flares/starbursts.

### Don't

- ❌ Confuse with Frutiger Aero (nature-tech) — Y2K is chrome/space-tech.
- ❌ Overuse gloss until text disappears.
- ❌ Go matte/flat.

### Don't confuse this with…

*Commonly confused neighbors:* frutiger-aero, vaporwave, chromecore.

vs Frutiger Aero: Y2K (1995–2004) is chrome/space-age/blobjects; Frutiger Aero (2004–2013) adds nature imagery (water, grass, skies) and cleaner glass. vs chromecore: chromecore is the 2020s liquid-chrome revival subset.
