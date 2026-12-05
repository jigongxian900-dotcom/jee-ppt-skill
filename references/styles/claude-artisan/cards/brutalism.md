# Brutalist Web Design

Slug：`brutalism`｜分类：粗野主义与反设计｜上游年代：2014–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/brutalism.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Raw, unstyled or near-default HTML aesthetics
- System fonts, default blue links, visible structure
- High contrast, monospace, hard edges, no rounding
- Deliberately 'undesigned', utilitarian honesty

- 英文别名：web brutalism, raw web
- 上游所列来源：Named after architectural Brutalism (béton brut); web movement popularized via brutalistwebsites.com (Pascal Deville).
- 上游参考例：brutalistwebsites.com; Bloomberg Businessweek features; Craigslist ethos.（识别线索，不表示已实看或获资产授权）
- 易混风格：[neubrutalism](neubrutalism.md)、[minimalism](minimalism.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#ffffff",
    "surface": "#ffffff",
    "surface-2": "#f0f0f0",
    "text": "#000000",
    "text-muted": "#333333",
    "primary": "#0000ff",
    "accent": "#ff0000",
    "visited": "#800080"
  },
  "radius": {
    "sm": "0px",
    "md": "0px",
    "lg": "0px",
    "pill": "0px"
  },
  "shadow": {
    "none": "none",
    "hard": "4px 4px 0 #000000"
  },
  "blur": {},
  "font": {
    "sans": "'Times New Roman', Times, serif",
    "display": "'Courier New', 'Times New Roman', serif",
    "mono": "'Courier New', monospace"
  },
  "text": {
    "xs": "0.75rem",
    "sm": "0.9rem",
    "base": "1rem",
    "lg": "1.25rem",
    "xl": "1.6rem",
    "2xl": "2.2rem",
    "3xl": "3rem",
    "4xl": "4.5rem",
    "5xl": "6rem"
  },
  "space": {
    "1": "4px",
    "2": "8px",
    "3": "12px",
    "4": "16px",
    "6": "24px",
    "8": "32px",
    "12": "48px",
    "16": "64px"
  },
  "ease": {
    "standard": "linear"
  },
  "extra": {
    "link-decoration": "underline",
    "border": "2px solid #000000"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Raw, near-default HTML honesty: system/serif or monospace fonts, hard 2px black borders, zero rounding, default-blue underlined links, visible structure. Utilitarian, high-contrast, undesigned-looking.



### Defining traits

- Raw, unstyled or near-default HTML aesthetics
- System fonts, default blue links, visible structure
- High contrast, monospace, hard edges, no rounding
- Deliberately 'undesigned', utilitarian honesty

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Brutalism is naturally high-contrast (black on white → AAA) — preserve that; don't switch to trendy low-contrast grays.
- Keep link underlines and default focus outlines; do not strip them for 'cleanliness'.
- Ensure the raw layout still has logical heading order and landmarks.



### Do

- ✅ Embrace system fonts and default link colors.
- ✅ Use a real content-first single-column structure.
- ✅ Pick one border weight and stick to it.

### Don't

- ❌ Confuse ugliness for brutalism — it still needs internal consistency.
- ❌ Add rounded corners, soft shadows, or gradients.
- ❌ Remove focus/hover affordances.

### Don't confuse this with…

*Commonly confused neighbors:* neubrutalism, minimalism.

vs neubrutalism: web brutalism is austere/monochrome/raw; neubrutalism is a polished, colorful *product* style with thick borders and hard OFFSET drop-shadows and loud fills.
