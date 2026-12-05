# Flat Design

Slug：`flat-design`｜分类：扁平与平台系统｜上游年代：2012–2016

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/flat-design.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- No shadows, gradients, or textures — pure flat color
- Simple geometric shapes and iconography
- Bold color blocking and generous whitespace
- Typography and color carry the hierarchy

- 英文别名：flat UI
- 上游所列来源：Microsoft Metro (2010) and Apple iOS 7 (2013) cemented it industry-wide.
- 上游参考例：iOS 7; Windows Phone; early Google/Microsoft rebrands.（识别线索，不表示已实看或获资产授权）
- 易混风格：[material-design](material-design.md)、[minimalism](minimalism.md)、[metro](metro.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#ffffff",
    "surface": "#f4f5f7",
    "surface-2": "#e9ecef",
    "text": "#212529",
    "text-muted": "#6c757d",
    "primary": "#2d8cff",
    "accent": "#ff5a5f",
    "success": "#2ecc71",
    "warning": "#f1c40f",
    "danger": "#e74c3c"
  },
  "radius": {
    "sm": "3px",
    "md": "6px",
    "lg": "8px",
    "pill": "999px"
  },
  "shadow": {
    "none": "none",
    "sm": "0 1px 2px rgba(0,0,0,0.06)",
    "md": "0 2px 4px rgba(0,0,0,0.08)"
  },
  "blur": {},
  "font": {
    "sans": "'Helvetica Neue', Arial, system-ui, sans-serif",
    "display": "'Helvetica Neue', Arial, sans-serif",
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
  "extra": {}
}
```

## 上游风格机制与纠偏

### Signature move(s)

Pure flat color with no shadows, gradients, or texture. Simple geometric shapes; typography and color blocking carry all the hierarchy. Bold, clear, generous whitespace.



### Defining traits

- No shadows, gradients, or textures — pure flat color
- Simple geometric shapes and iconography
- Bold color blocking and generous whitespace
- Typography and color carry the hierarchy

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Flat's biggest risk is invisible affordances — make buttons obviously clickable via color/shape, not subtlety.
- Ensure sufficient contrast between adjacent flat color blocks (borders on same-lightness neighbors).
- Don't rely on color alone for state; add text/icons.



### Do

- ✅ Let whitespace and type scale do the work.
- ✅ Use a small, disciplined palette with clear accent.
- ✅ Keep iconography simple and geometric.

### Don't

- ❌ Make everything the same weight so nothing reads as interactive.
- ❌ Add fake single shadows and call it flat (that's flat 2.0).
- ❌ Use low-contrast pastel-on-pastel blocks.

### Don't confuse this with…

*Commonly confused neighbors:* material-design, minimalism, metro.

vs minimalism: flat is a *surface treatment* (no depth) that can still be colorful and busy; minimalism is a *reduction philosophy* (few elements) that may use depth. vs Material: Material adds systematic elevation/shadow — that's flat 2.0, not pure flat.
