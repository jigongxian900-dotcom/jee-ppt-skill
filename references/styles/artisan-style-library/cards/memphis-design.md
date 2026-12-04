# Memphis Design

Slug：`memphis-design`｜分类：历史平面设计｜上游年代：1981–1987

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/memphis-design.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Playful clashing colors and bold geometric shapes
- Squiggles, zigzags, confetti, polka dots
- Black-and-white grids and patterns
- Anti-'good taste' postmodern exuberance

- 英文别名：Memphis Group, Memphis Milano
- 上游所列来源：Memphis Group, Milan (Ettore Sottsass).
- 上游参考例：Sottsass Carlton bookcase; 1980s MTV graphics.（识别线索，不表示已实看或获资产授权）
- 易混风格：[neubrutalism](neubrutalism.md)、[postmodernism](postmodernism.md)、[pop-art](pop-art.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#fdf6e3",
    "surface": "#ffffff",
    "text": "#1a1a2e",
    "text-muted": "#575780",
    "primary": "#ff2e63",
    "accent": "#08d9d6",
    "yellow": "#ffde22",
    "purple": "#8a4fff",
    "black": "#252a34"
  },
  "radius": {
    "sm": "0px",
    "md": "8px",
    "lg": "20px",
    "pill": "999px"
  },
  "shadow": {
    "hard": "6px 6px 0 #252a34"
  },
  "blur": {},
  "font": {
    "sans": "'Poppins', 'Futura', system-ui, sans-serif",
    "display": "'Righteous', 'Poppins', sans-serif",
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
    "squiggle": "#ff2e63",
    "confetti": "#08d9d6 #ffde22 #8a4fff"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Playful clashing colors + bold geometric shapes with squiggles, zigzags, confetti, polka dots, and black-and-white grids. Anti-'good-taste' 1980s postmodern exuberance.



### Defining traits

- Playful clashing colors and bold geometric shapes
- Squiggles, zigzags, confetti, polka dots
- Black-and-white grids and patterns
- Anti-'good taste' postmodern exuberance

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Busy patterns behind text destroy contrast — keep text on a solid patch and verify.
- Lots of motion/pattern can overwhelm; provide calm zones and reduced-motion.
- Don't encode meaning in the decorative shapes.



### Do

- ✅ Commit to clashing color and geometric motifs.
- ✅ Use black-and-white grid/dot patterns as counterpoint.
- ✅ Keep text areas clean amid the chaos.

### Don't

- ❌ Confuse Memphis (patterns/motifs) with neubrutalism (borders/shadows).
- ❌ Put body text directly over busy patterns.
- ❌ Use muted/tasteful palettes — Memphis is loud.

### Don't confuse this with…

*Commonly confused neighbors:* neubrutalism, postmodernism, pop-art.

vs pop-art: Pop Art references mass-media imagery (Ben-Day dots, comics); Memphis is abstract geometric pattern-play. vs neubrutalism: Memphis = 80s decorative patterns; neubrutalism = modern border/shadow UI.
