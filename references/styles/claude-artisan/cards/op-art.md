# Op Art

Slug：`op-art`｜分类：历史平面设计｜上游年代：1960s

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/op-art.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Black-and-white (or vibrating color) geometric patterns
- Illusions of motion, depth, and warping
- Precise repetition of lines/shapes
- Perceptual, hypnotic effects

- 英文别名：Optical Art
- 上游所列来源：Bridget Riley, Victor Vasarely.
- 上游参考例：Bridget Riley 'Movement in Squares'; Vasarely.（识别线索，不表示已实看或获资产授权）
- 易混风格：[pop-art](pop-art.md)、[psychedelic](psychedelic.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#ffffff",
    "surface": "#ffffff",
    "surface-strong": "#f0f0f0",
    "border": "#0a0a0a",
    "text": "#0a0a0a",
    "text-muted": "#4a4a4a",
    "primary": "#0a0a0a",
    "accent": "#e10600"
  },
  "radius": {
    "sm": "0px",
    "md": "0px",
    "lg": "0px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 0 0 rgba(0,0,0,0)",
    "md": "0 6px 0 rgba(10,10,10,1)",
    "lg": "0 10px 0 rgba(10,10,10,1)"
  },
  "font": {
    "sans": "'Helvetica Neue', Helvetica, Arial, sans-serif",
    "display": "'Futura', 'Helvetica Neue', sans-serif",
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
    "standard": "steps(6, end)"
  },
  "extra": {
    "stripe-pattern": "repeating-linear-gradient(90deg, #0a0a0a 0px, #0a0a0a 6px, #ffffff 6px, #ffffff 12px)",
    "stripe-pattern-tight": "repeating-linear-gradient(90deg, #0a0a0a 0px, #0a0a0a 3px, #ffffff 3px, #ffffff 6px)",
    "concentric-pattern": "repeating-radial-gradient(circle at 50% 50%, #0a0a0a 0px, #0a0a0a 4px, #ffffff 4px, #ffffff 8px)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A precise, machine-regular repeating black-and-white stripe or concentric-ring pattern (`--stripe-pattern`, `--concentric-pattern`) applied as a border, background fill, or hover state so the eye keeps re-registering false motion where nothing is actually moving. Interaction feedback snaps in discrete frames (`steps(6, end)`) rather than easing smoothly — the interface should feel like it's flickering between fixed optical states, the way Riley's canvases seem to pulse without a single moving pixel.



### Defining traits

- Black-and-white (or vibrating color) geometric patterns
- Illusions of motion, depth, and warping
- Precise repetition of lines/shapes
- Perceptual, hypnotic effects

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- High-frequency black/white stripe and concentric patterns are a documented photosensitive-seizure trigger risk — never animate the patterns themselves (no scrolling, pulsing, or rotating stripe fills), and cap any pattern-swap transition to a single discrete `steps()` frame change, not a rapid repeated flicker.
- Under `prefers-reduced-motion: reduce`, disable the `steps()` transition entirely and fall back to an instant state change — do not substitute a smoothed animation, since smooth motion over a stripe pattern can itself trigger the illusion.
- Keep all patterns off text-bearing surfaces (inputs, tooltips, table body rows, paragraph backgrounds) — reserve them for borders, headers, and non-text chrome only, and verify text contrast with 当前工程的对应校验 on every surface that does carry a pattern edge.
- Provide a `prefers-reduced-motion` and, where feasible, a user-facing "reduce patterns" toggle that swaps stripe fills for flat `--color-surface-strong`.



### Do

- ✅ Keep the palette near-monochrome (black/white plus one accent red) so the optical effect stays sharp.
- ✅ Reserve patterns for borders, headers, and hover states — never under running text.
- ✅ Use `steps()` easing for pattern-related transitions so swaps feel like discrete optical frames, not smooth motion.

### Don't

- ❌ Animate or scroll a stripe/concentric pattern continuously — this is a real seizure-trigger risk.
- ❌ Put body text or form labels directly over a striped background.
- ❌ Soften the style with rounded corners or shadows — Op Art is hard-edged and flat by definition.

### Don't confuse this with…

*Commonly confused neighbors:* pop-art, psychedelic. vs Pop Art: Pop Art (Warhol, Lichtenstein) is about mass-media imagery, bright flat color, and irony; Op Art has no imagery at all — it's pure abstract geometry engineered to trick the eye. vs psychedelic: psychedelic design uses warped type, saturated rainbow color, and organic swirls to evoke altered perception; Op Art achieves a perceptual effect through cold, precise, mathematically repeating black-and-white geometry, not color or organic distortion.
