# Frutiger Aero

Slug：`frutiger-aero`｜分类：复古未来主义｜上游年代：2004–2013

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/frutiger-aero.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Glossy skeuomorphic bubbles and glass
- Nature imagery: water, bubbles, grass, blue skies
- Aqua gradients, lens flares, clean tech
- Humanist Frutiger/Myriad type, auto-glow

- 英文别名：Web 2.0 gloss, Aero, cleancore
- 上游所列来源：Retroactively named (after Frutiger typeface + Windows Aero); nature-meets-tech optimism.
- 上游参考例：Windows Vista/7; Wii/iOS-era wallpapers; Windows XP 'Bliss'.（识别线索，不表示已实看或获资产授权）
- 易混风格：[glassmorphism](glassmorphism.md)、[y2k-futurism](y2k-futurism.md)、[solarpunk](solarpunk.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#eaf6ff",
    "surface": "rgba(255,255,255,0.55)",
    "text": "#0b3d2e",
    "text-muted": "#2f6b57",
    "primary": "#38b6ff",
    "accent": "#7ed957",
    "sky": "#8fd3ff",
    "green": "#5bd06a",
    "aqua": "#00c2c7"
  },
  "radius": {
    "sm": "8px",
    "md": "16px",
    "lg": "24px",
    "pill": "999px"
  },
  "shadow": {
    "gloss": "inset 0 1px 0 rgba(255,255,255,0.9), 0 8px 20px rgba(56,182,255,0.25)",
    "sm": "0 4px 12px rgba(56,182,255,0.2)"
  },
  "blur": {
    "backdrop": "10px"
  },
  "font": {
    "sans": "'Frutiger', 'Myriad Pro', 'Segoe UI', system-ui, sans-serif",
    "display": "'Myriad Pro', 'Segoe UI', sans-serif",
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
    "standard": "cubic-bezier(0.4, 0, 0.2, 1)"
  },
  "extra": {
    "glossy": "linear-gradient(180deg, rgba(255,255,255,0.85) 0%, rgba(255,255,255,0.25) 50%, rgba(255,255,255,0.4) 51%, rgba(255,255,255,0.65) 100%)",
    "sky-bg": "linear-gradient(180deg, #eaf6ff 0%, #bfe8ff 55%, #d9f7d0 100%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Nature-meets-tech optimism: glossy skeuomorphic bubbles and glass, water/bubbles/grass/blue-sky imagery, aqua gradients, lens flares, auto-glow, humanist Frutiger/Myriad type.



### Defining traits

- Glossy skeuomorphic bubbles and glass
- Nature imagery: water, bubbles, grass, blue skies
- Aqua gradients, lens flares, clean tech
- Humanist Frutiger/Myriad type, auto-glow

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Bright glossy backgrounds reduce contrast — put text on the solid/darker part of the gloss and verify.
- Auto-glow can blur edges of controls; keep a defined border.
- Provide reduced-transparency fallback for the glass.



### Do

- ✅ Combine glass/gloss with nature imagery (water, grass, sky).
- ✅ Use aqua/sky/green palette with humanist sans.
- ✅ Add gentle bloom/glow and lens flare.

### Don't

- ❌ Make it cold/chrome (that's Y2K).
- ❌ Skip the nature motifs — they define the style.
- ❌ Let gloss wash out text.

### Don't confuse this with…

*Commonly confused neighbors:* glassmorphism, y2k-futurism, solarpunk.

vs glassmorphism: Frutiger Aero is glossy *skeuomorphic* 2000s optimism with nature imagery; glassmorphism is the flat 2020s `backdrop-filter` trend. vs Y2K: Aero adds nature and cleaner glass, less chrome.
