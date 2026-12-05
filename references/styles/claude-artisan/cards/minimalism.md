# Minimalism

Slug：`minimalism`｜分类：极简、编辑与有机｜上游年代：1960s art → 2000s digital

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/minimalism.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Extreme restraint: whitespace, few elements
- Limited (often monochrome) palette
- Strong typographic hierarchy carries design
- Every element earns its place

- 英文别名：minimal, less is more
- 上游所列来源：Roots in minimal art (Donald Judd) + Dieter Rams; digital via Apple/Google.
- 上游参考例：Apple product pages; Dieter Rams Braun; Google homepage.（识别线索，不表示已实看或获资产授权）
- 易混风格：[swiss-design](swiss-design.md)、[flat-design](flat-design.md)、`minimalism-japanese`（上游别名，先在目录消歧）

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#ffffff",
    "surface": "#ffffff",
    "surface-2": "#fafafa",
    "text": "#111111",
    "text-muted": "#767676",
    "primary": "#111111",
    "accent": "#111111",
    "border": "#e6e6e6"
  },
  "radius": {
    "sm": "2px",
    "md": "4px",
    "lg": "8px",
    "pill": "999px"
  },
  "shadow": {
    "none": "none",
    "sm": "0 1px 2px rgba(0,0,0,0.04)"
  },
  "blur": {},
  "font": {
    "sans": "'Inter', 'Helvetica Neue', system-ui, sans-serif",
    "display": "'Inter', system-ui, sans-serif",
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
    "16": "128px",
    "24": "192px"
  },
  "ease": {
    "standard": "cubic-bezier(0.4, 0, 0.2, 1)"
  },
  "extra": {
    "hairline": "1px solid #e6e6e6"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Extreme restraint — whitespace, few elements, a limited (often monochrome) palette, and strong typographic hierarchy carrying the design. Every element earns its place.



### Defining traits

- Extreme restraint: whitespace, few elements
- Limited (often monochrome) palette
- Strong typographic hierarchy carries design
- Every element earns its place

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Minimalism often over-reduces contrast (light gray text) — keep body ≥4.5:1; restraint isn't an excuse to go faint.
- Don't hide affordances so much they're undiscoverable; keep focus states clear.
- Ensure touch targets stay ≥44px despite the airy look.



### Do

- ✅ Use a strong type scale and generous whitespace.
- ✅ Limit to one accent color.
- ✅ Remove anything that isn't pulling weight.

### Don't

- ❌ Make whitespace timid (half-minimalism reads unfinished).
- ❌ Drop contrast for the sake of 'subtle'.
- ❌ Hide key actions.

### Don't confuse this with…

*Commonly confused neighbors:* swiss-design, flat-design, minimalism-japanese.

vs Swiss: Swiss is a grid/type *system* (can be dense); minimalism is about *quantity/restraint*. vs flat: flat is a surface treatment; minimalism is a reduction philosophy.
