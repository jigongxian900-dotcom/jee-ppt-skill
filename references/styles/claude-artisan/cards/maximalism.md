# Maximalism

Slug：`maximalism`｜分类：极简、编辑与有机｜上游年代：2018–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/maximalism.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Dense layering, clashing color and pattern
- Big expressive type, many focal points
- Ornament, texture, collage, saturation
- Bold, joyful visual overload

- 英文别名：more is more, maximal
- 上游所列来源：Reaction against flat minimalism; 'more is more'.
- 上游参考例：Gucci editorial; many 2020s portfolio/agency sites.（识别线索，不表示已实看或获资产授权）
- 易混风格：[memphis-design](memphis-design.md)、[neubrutalism](neubrutalism.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#14002e",
    "surface": "#2a0a52",
    "text": "#fff6d5",
    "text-muted": "#f2c9ff",
    "primary": "#ff007a",
    "accent": "#ffd400",
    "lime": "#aaff00",
    "cyan": "#00e5ff",
    "orange": "#ff6a00"
  },
  "radius": {
    "sm": "6px",
    "md": "16px",
    "lg": "28px",
    "pill": "999px"
  },
  "shadow": {
    "pop": "8px 8px 0 #ffd400, 16px 16px 0 #ff007a",
    "glow": "0 0 24px rgba(255,0,122,0.6)"
  },
  "blur": {},
  "font": {
    "sans": "'Fraunces', 'Poppins', system-ui, sans-serif",
    "display": "'Rubik Mono One', 'Fraunces', serif",
    "mono": "'Space Mono', monospace"
  },
  "text": {
    "xs": "0.8rem",
    "sm": "1rem",
    "base": "1.15rem",
    "lg": "1.5rem",
    "xl": "2.1rem",
    "2xl": "3rem",
    "3xl": "4.2rem",
    "4xl": "6rem",
    "5xl": "8.5rem"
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
    "clash": "linear-gradient(135deg, #ff007a, #ffd400, #00e5ff)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

'More is more': dense layering, clashing color and pattern, big expressive type, many focal points, ornament and texture. Bold, joyful visual overload — but anchored.



### Defining traits

- Dense layering, clashing color and pattern
- Big expressive type, many focal points
- Ornament, texture, collage, saturation
- Bold, joyful visual overload

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Anchor chaos with a clear focal hierarchy so it's navigable, not overwhelming.
- Keep text on solid, high-contrast zones amid the busyness; verify.
- Provide calm/reduced-motion zones for sensitive users.



### Do

- ✅ Layer color, pattern, and big type intentionally.
- ✅ Establish one clear focal point per view.
- ✅ Keep reading zones clean within the maximal frame.

### Don't

- ❌ Let it become unstructured noise.
- ❌ Put body text over busy patterns.
- ❌ Clash without any unifying element.

### Don't confuse this with…

*Commonly confused neighbors:* memphis-design, neubrutalism.

vs Memphis: Memphis is a specific 80s pattern language; maximalism is a broad 'more-is-more' approach that may include Memphis, Pop, ornament, etc.
