# Papercut / Paper Collage

Slug：`papercut`｜分类：纹理、材料与渲染｜上游年代：2016–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/papercut.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Layered paper with soft realistic shadows
- Torn/cut edges, fold lines
- Warm matte pastel stock
- Craft, tactile, storybook

- 英文别名：paper craft, layered paper, kirigami
- 上游所列来源：Digital simulation of layered cut paper.
- 上游参考例：Google paper-craft doodles; kids'-brand sites.（识别线索，不表示已实看或获资产授权）
- 易混风格：[hand-drawn](hand-drawn.md)、[claymorphism](claymorphism.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#fbf3e7",
    "surface": "#fff9f0",
    "surface-strong": "#ffe8cc",
    "border": "#e3c9a3",
    "text": "#3b2c22",
    "text-muted": "#6b5847",
    "primary": "#e8623d",
    "accent": "#4f9c8e",
    "torn-shadow": "rgba(59, 44, 34, 0.18)"
  },
  "radius": {
    "sm": "4px",
    "md": "8px",
    "lg": "14px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "2px 3px 0 rgba(59, 44, 34, 0.12), 0 2px 6px rgba(59,44,34,0.1)",
    "md": "4px 6px 0 rgba(59, 44, 34, 0.14), 0 6px 14px rgba(59,44,34,0.12)",
    "lg": "6px 10px 0 rgba(59, 44, 34, 0.16), 0 12px 28px rgba(59,44,34,0.14)"
  },
  "font": {
    "sans": "'Quicksand', 'Comic Neue', system-ui, sans-serif",
    "display": "'Caveat', 'Comic Neue', cursive",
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
    "torn-edge-clip": "polygon(0% 2%, 3% 0%, 8% 3%, 14% 0%, 20% 2%, 27% 0%, 34% 3%, 41% 0%, 48% 2%, 55% 0%, 62% 3%, 69% 0%, 76% 2%, 83% 0%, 90% 3%, 97% 0%, 100% 2%, 100% 98%, 96% 100%, 90% 98%, 83% 100%, 76% 98%, 69% 100%, 62% 98%, 55% 100%, 48% 98%, 41% 100%, 34% 98%, 27% 100%, 20% 98%, 14% 100%, 8% 98%, 3% 100%, 0% 98%)",
    "fold-line": "linear-gradient(90deg, transparent 0%, rgba(59,44,34,0.08) 50%, transparent 100%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Every surface is a piece of cut card stock stacked slightly above the one beneath it: a torn/scalloped edge (`--torn-edge-clip` polygon), a warm matte fill, and a soft directional shadow with a small hard offset (`4px 6px 0 rgba(...,0.14), 0 6px 14px rgba(...,0.12)`) that reads as physical thickness, not a UI elevation token.



### Defining traits

- Layered paper with soft realistic shadows
- Torn/cut edges, fold lines
- Warm matte pastel stock
- Craft, tactile, storybook

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- The warm, low-contrast matte palette (`--color-text-muted` on `--color-bg`) needs explicit contrast verification — pastel-on-pastel stock is the biggest risk here.
- `clip-path` torn edges can crop focus rings; render focus indicators as an outer `box-shadow` ring drawn *before* the clip-path is applied (on a wrapper element), not relying on native `outline` which gets clipped.
- Keep the script `--font-display` for short headline moments only; body copy and controls stay on `--font-sans`.



### Do

- ✅ Vary the rotation (±1–2deg) and shadow depth per card to simulate a hand-arranged stack.
- ✅ Reserve `--torn-edge-clip` for larger surfaces (cards, modals) where the scalloped detail is visible.
- ✅ Use warm matte pastels consistently — cool or saturated colors break the "craft paper" material read.

### Don't

- ❌ Apply the torn-edge clip-path to tiny elements like badges or icons — it turns to visual noise.
- ❌ Mix glossy/saturated gradients into the palette — papercut reads as matte, not shiny.
- ❌ Stack more than 2–3 layers of "paper" depth on one screen; it starts looking cluttered instead of crafted.

### Don't confuse this with…

*Commonly confused neighbors:* hand-drawn, claymorphism.
