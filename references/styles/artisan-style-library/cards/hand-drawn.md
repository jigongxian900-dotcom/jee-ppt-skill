# Hand-Drawn / Sketch

Slug：`hand-drawn`｜分类：纹理、材料与渲染｜上游年代：2016–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/hand-drawn.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Rough, wobbly hand-drawn strokes
- Sketch-style borders and arrows
- Marker/pencil textures
- Friendly, approachable, human

- 英文别名：doodle, sketchy, hand-illustrated
- 上游所列来源：Humanizing counter to sterile flat UI.
- 上游参考例：Excalidraw; Basecaseinvest-style doodle sites; tldraw.（识别线索，不表示已实看或获资产授权）
- 易混风格：[papercut](papercut.md)、[blueprint](blueprint.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#fffdf7",
    "surface": "#ffffff",
    "surface-strong": "#fff5e0",
    "border": "#2b2b2b",
    "text": "#2b2b2b",
    "text-muted": "#5c5c54",
    "primary": "#ff6b4a",
    "accent": "#3b7dd8",
    "marker": "#ffd93b"
  },
  "radius": {
    "sm": "6px 9px 7px 10px",
    "md": "12px 16px 13px 18px",
    "lg": "22px 28px 24px 30px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "2px 3px 0 rgba(43,43,43,0.5)",
    "md": "3px 5px 0 rgba(43,43,43,0.4)",
    "lg": "5px 8px 0 rgba(43,43,43,0.3)"
  },
  "font": {
    "sans": "'Patrick Hand', 'Comic Neue', 'Segoe Print', sans-serif",
    "display": "'Caveat', 'Kalam', 'Patrick Hand', cursive",
    "mono": "'Courier New', ui-monospace, monospace"
  },
  "text": {
    "xs": "0.8rem",
    "sm": "0.95rem",
    "base": "1.05rem",
    "lg": "1.2rem",
    "xl": "1.5rem",
    "2xl": "1.9rem",
    "3xl": "2.5rem",
    "4xl": "3.4rem",
    "5xl": "4.6rem"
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
    "standard": "cubic-bezier(0.34, 1.56, 0.64, 1)",
    "sketch-border": "2px solid var(--color-border)",
    "sketch-wobble": "2px 2px 0 -1px var(--color-bg), 2px 2px 0 0 var(--color-border)",
    "marker-swipe": "linear-gradient(180deg, transparent 55%, var(--color-marker) 55%, var(--color-marker) 85%, transparent 85%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Every rectangle lies to you: asymmetric multi-value border-radius (`6px 9px 7px 10px`) and a hard offset "sketch" shadow with no blur (`2px 3px 0 rgba(43,43,43,0.5)`) instead of a soft drop shadow, so surfaces read as if drawn in one imperfect pen stroke rather than rendered by a computer. A yellow marker-swipe gradient stands in for highlighter ink under emphasized words.



### Defining traits

- Rough, wobbly hand-drawn strokes
- Sketch-style borders and arrows
- Marker/pencil textures
- Friendly, approachable, human

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Script/cursive `--font-display` must never carry body copy or form labels — restrict it to headlines; body text stays on `--font-sans` at `--text-base` or larger for legibility.
- The 2px hand-drawn border is the only affordance many components have (no fill change) — verify it still meets 3:1 non-text contrast against `--color-bg` with 当前工程的对应校验.
- Wobble/overshoot easing (`--ease-standard`) should respect `prefers-reduced-motion: reduce` by dropping to a simple linear fade — the bounce is charming, not essential.



### Do

- ✅ Vary corner radii per-corner so nothing looks like a perfect CSS rectangle.
- ✅ Use hard offset shadows (no blur) consistently — mixing soft and hard shadows breaks the pen-and-paper illusion.
- ✅ Reserve the marker-swipe highlight for one emphasized phrase per view, not every heading.

### Don't

- ❌ Use a real SVG-filter "roughen" effect on every element — it's expensive and unnecessary once the radius/shadow trick sells the look.
- ❌ Put cursive `--font-display` in dense UI copy like table cells or nav labels.
- ❌ Round every corner identically — that reads as normal rounded-corner flat design, not hand-drawn.

### Don't confuse this with…

*Commonly confused neighbors:* papercut, blueprint.
