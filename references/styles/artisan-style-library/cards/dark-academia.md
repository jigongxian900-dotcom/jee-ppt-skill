# Dark Academia

Slug：`dark-academia`｜分类：亚文化与情绪｜上游年代：2015–present (peak 2020)

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/dark-academia.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Moody browns, oxblood, forest green, cream
- Serif type, old books, candlelight, tweed
- Gothic/Ivy-League architecture motifs
- Scholarly, nostalgic, melancholic

- 英文别名：dark academic
- 上游所列来源：Tumblr/TikTok subculture romanticizing classic scholarship.
- 上游参考例：'Dead Poets Society' / 'The Secret History' moodboards.（识别线索，不表示已实看或获资产授权）
- 易混风格：[light-academia](light-academia.md)、[victorian](victorian.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#1c1712",
    "surface": "#26201a",
    "surface-2": "#332a20",
    "text": "#e8ddc7",
    "text-muted": "#a99a7f",
    "primary": "#8b5e34",
    "accent": "#5a6b4f",
    "oxblood": "#6e2b2b",
    "gold": "#b89b5e"
  },
  "radius": {
    "sm": "2px",
    "md": "4px",
    "lg": "6px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 8px rgba(0,0,0,0.5)"
  },
  "blur": {},
  "font": {
    "sans": "'EB Garamond', Georgia, serif",
    "display": "'Cormorant Garamond', 'EB Garamond', serif",
    "mono": "'Courier Prime', monospace"
  },
  "text": {
    "xs": "0.8rem",
    "sm": "0.9rem",
    "base": "1.05rem",
    "lg": "1.3rem",
    "xl": "1.7rem",
    "2xl": "2.3rem",
    "3xl": "3.1rem",
    "4xl": "4.2rem",
    "5xl": "5.6rem"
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
    "paper": "#e8ddc7",
    "rule": "1px solid #4a3f30"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Moody scholarly romance: browns/oxblood/forest-green/cream, serif type, old books and candlelight, Gothic/Ivy architecture motifs. Nostalgic and melancholic. (Mood layer over a real editorial/minimal system.)



### Defining traits

- Moody browns, oxblood, forest green, cream
- Serif type, old books, candlelight, tweed
- Gothic/Ivy-League architecture motifs
- Scholarly, nostalgic, melancholic

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Dark warm palettes can go low-contrast — use cream/`--color-text` on dark, verify serif body text at readable sizes.
- Serif body must stay ≥16px and well-spaced for legibility.
- Any candlelight flicker must honor reduced-motion.



### Do

- ✅ Use serif type, warm dark palette, scholarly motifs.
- ✅ Layer the mood over a solid editorial/minimal structure.
- ✅ Keep imagery (books, architecture) atmospheric.

### Don't

- ❌ Treat it as a full component system on its own — it's a mood layer.
- ❌ Go so dark/low-contrast that text suffers.
- ❌ Use bright/modern accents that break the period feel.

### Don't confuse this with…

*Commonly confused neighbors:* light-academia, victorian.

vs light academia: same scholarly world, opposite value key (creams/sunlight vs browns/candlelight). vs goth: goth is darker/ecclesiastical/dramatic; dark academia is bookish/tweed/collegiate.
