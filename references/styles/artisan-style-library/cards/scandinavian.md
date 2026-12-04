# Scandinavian / Nordic

Slug：`scandinavian`｜分类：极简、编辑与有机｜上游年代：1930s–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/scandinavian.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Warm minimalism: light woods, soft neutrals
- Functional, cozy (hygge), uncluttered
- Natural materials and muted accents
- Human-centered simplicity

- 英文别名：Nordic design, hygge
- 上游所列来源：Nordic modernism (Alvar Aalto, Arne Jacobsen).
- 上游参考例：IKEA; Muuto; HAY.（识别线索，不表示已实看或获资产授权）
- 易混风格：[minimalism](minimalism.md)、[japandi](japandi.md)、[mid-century-modern](mid-century-modern.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f7f4ef",
    "surface": "#ffffff",
    "surface-2": "#efe9e1",
    "text": "#2b2b2b",
    "text-muted": "#6f6a63",
    "primary": "#3a5a40",
    "accent": "#c98a6a",
    "sky": "#a8c5d6",
    "wood": "#d8b8a0"
  },
  "radius": {
    "sm": "6px",
    "md": "12px",
    "lg": "20px",
    "pill": "999px"
  },
  "shadow": {
    "soft": "0 6px 20px rgba(43,43,43,0.06)"
  },
  "blur": {},
  "font": {
    "sans": "'Poppins', 'Work Sans', system-ui, sans-serif",
    "display": "'Fraunces', 'Poppins', serif",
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
    "1": "8px",
    "2": "16px",
    "3": "24px",
    "4": "32px",
    "6": "48px",
    "8": "64px",
    "12": "96px",
    "16": "128px"
  },
  "ease": {
    "standard": "cubic-bezier(0.4, 0, 0.2, 1)"
  },
  "extra": {
    "hairline": "1px solid #e4ddd2"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Warm minimalism: light woods, soft neutrals, functional and cozy (hygge), uncluttered, with muted natural accents. Human-centered simplicity.



### Defining traits

- Warm minimalism: light woods, soft neutrals
- Functional, cozy (hygge), uncluttered
- Natural materials and muted accents
- Human-centered simplicity

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Muted palettes risk low contrast — darken text on warm off-whites and verify.
- Keep the calm aesthetic from making affordances too subtle.
- Maintain adequate touch targets in the airy layout.



### Do

- ✅ Use warm neutrals, light wood tones, soft shadows.
- ✅ Prioritize function and calm.
- ✅ Add a single muted natural accent.

### Don't

- ❌ Go stark/cold (that's plain minimalism).
- ❌ Over-saturate — keep accents muted.
- ❌ Clutter the generous whitespace.

### Don't confuse this with…

*Commonly confused neighbors:* minimalism, japandi, mid-century-modern.

vs Japandi: Japandi adds Japanese wabi-sabi (imperfection, darker woods, more negative space); Scandinavian is lighter and cozier. vs minimalism: Scandinavian is warm/cozy, minimalism can be cold/neutral.
