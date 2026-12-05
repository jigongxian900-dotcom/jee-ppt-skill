# Corporate Memphis

Slug：`corporate-memphis`｜分类：极简、编辑与有机｜上游年代：2017–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/corporate-memphis.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Flat vector people with tiny heads, long bendy limbs
- Simple geometric bodies, bold flat colors
- Friendly, inclusive, generic illustration
- Soft rounded UI around it

- 英文别名：Alegria, big tech illustration, flat humano
- 上游所列来源：Named after Facebook's 'Alegria' illustration style; ubiquitous big-tech look.
- 上游参考例：Facebook 'Alegria'; Google/Slack/startup illustrations.（识别线索，不表示已实看或获资产授权）
- 易混风格：[claymorphism](claymorphism.md)、[flat-design](flat-design.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#ffffff",
    "surface": "#f7f5ff",
    "surface-2": "#eef0ff",
    "text": "#1f2233",
    "text-muted": "#5b607a",
    "primary": "#6c5ce7",
    "accent": "#ff7a8a",
    "secondary": "#00b894",
    "yellow": "#ffd166"
  },
  "radius": {
    "sm": "8px",
    "md": "16px",
    "lg": "24px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 4px 12px rgba(108,92,231,0.10)",
    "md": "0 10px 30px rgba(108,92,231,0.14)"
  },
  "blur": {},
  "font": {
    "sans": "'Poppins', 'Circular', system-ui, sans-serif",
    "display": "'Poppins', system-ui, sans-serif",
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
    "blob": "radial-gradient(circle at 30% 30%, #ff7a8a, #6c5ce7)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Flat vector illustrations of people with tiny heads and long bendy limbs in bold flat colors ('Alegria'), wrapped in friendly rounded UI. Ubiquitous big-tech look.



### Defining traits

- Flat vector people with tiny heads, long bendy limbs
- Simple geometric bodies, bold flat colors
- Friendly, inclusive, generic illustration
- Soft rounded UI around it

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- The friendly flat colors are often mid-saturation — verify text contrast, especially white-on-accent.
- Illustrations are decorative: give them empty alt text so screen readers skip them.
- Don't let the illustration style replace clear, high-contrast UI affordances.



### Do

- ✅ Pair flat human illustrations with clean rounded components.
- ✅ Keep a small friendly palette with one strong accent.
- ✅ Use generous whitespace and rounded geometry.

### Don't

- ❌ Overuse the trope until it feels generic/soulless (it already reads dated).
- ❌ Rely on illustration for meaning without text.
- ❌ Mix wildly different illustration styles.

### Don't confuse this with…

*Commonly confused neighbors:* claymorphism, flat-design.

vs claymorphism: corporate memphis is FLAT vector illustration; claymorphism is 3D-puffy UI surfaces. They often co-occur but are different layers.
