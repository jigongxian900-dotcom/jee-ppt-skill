# Soft 3D Illustration

Slug：`soft-3d`｜分类：拟物与触感｜上游年代：2020–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/soft-3d.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Rounded, soft-lit 3D rendered objects
- Matte pastel materials, ambient occlusion
- Floating isometric-ish scenes
- Paired with flat UI chrome

- 英文别名：3D render UI, Spline 3D, claymation UI
- 上游所列来源：Rise of Spline, Blender, and Dribbble 3D illustration trend.
- 上游参考例：Spline showcase sites; Stripe/Vercel 3D hero scenes.（识别线索，不表示已实看或获资产授权）
- 易混风格：[claymorphism](claymorphism.md)、[isometric](isometric.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#eef1fb",
    "surface": "#ffffff",
    "surface-strong": "#f6f4ff",
    "text": "#2d2a45",
    "text-muted": "#6b6690",
    "primary": "#6d5ae6",
    "accent": "#ff9e7d",
    "mint": "#7be0c4"
  },
  "radius": {
    "sm": "16px",
    "md": "24px",
    "lg": "32px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "6px 6px 14px rgba(151, 143, 199, 0.28), -4px -4px 12px rgba(255, 255, 255, 0.85)",
    "md": "10px 10px 24px rgba(151, 143, 199, 0.32), -6px -6px 18px rgba(255, 255, 255, 0.9)",
    "lg": "16px 16px 40px rgba(151, 143, 199, 0.36), -10px -10px 26px rgba(255, 255, 255, 0.95)",
    "inset-hi": "inset 2px 2px 4px rgba(255, 255, 255, 0.9), inset -2px -2px 6px rgba(151, 143, 199, 0.25)"
  },
  "font": {
    "sans": "'Inter', 'Quicksand', system-ui, -apple-system, sans-serif",
    "display": "'Quicksand', 'Poppins', sans-serif",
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
    "standard": "cubic-bezier(0.2, 0, 0, 1)",
    "entrance": "cubic-bezier(0, 0, 0, 1)",
    "exit": "cubic-bezier(0.3, 0, 1, 1)",
    "clay-gradient": "linear-gradient(160deg, #ffffff 0%, #f3f1ff 60%, #e9e5ff 100%)",
    "relief-highlight": "rgba(255, 255, 255, 0.9)",
    "relief-shadow": "rgba(151, 143, 199, 0.32)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Matte, pastel, soft-lit forms with dual-direction shadow (`--shadow-sm/md/lg` pair a warm ambient-occlusion shadow with a cool rim highlight) simulating a single soft studio light — applied not just to hero illustrations but bled into flat UI chrome as an "inset relief" so buttons and cards feel gently extruded from the same material.



### Defining traits

- Rounded, soft-lit 3D rendered objects
- Matte pastel materials, ambient occlusion
- Floating isometric-ish scenes
- Paired with flat UI chrome

### Accessibility corrections (required)

- Dual-tone soft shadows have low contrast by design — never rely on the shadow alone to mark a control as interactive; pair with a visible fill/border change on hover/focus.
- `--color-text-muted` on `--color-bg` is close in luminance for a pastel palette — verify with 当前工程的对应校验 and darken muted text if it fails.
- The pressed/inset state (`--shadow-inset-hi`) can look identical to a disabled state at a glance — add a clear opacity or cursor change for actually-disabled controls.



### Do

- ✅ Keep the light source direction consistent across every shadow pair in the UI (top-left highlight, bottom-right shadow).
- ✅ Use `--radius-lg`/`--radius-pill` liberally — sharp corners break the "molded" illusion.
- ✅ Reserve full 3D relief for buttons, cards, and toggles; keep dense data flat.

### Don't

- ❌ Mix inset and outset shadows on the same element without a state reason (pressed vs resting).
- ❌ Use saturated, dark colors — the style depends on pastel matte materials.
- ❌ Apply the clay shadow pair to body text or fine UI chrome — it gets muddy at small sizes.

### Don't confuse this with…

*Commonly confused neighbors:* claymorphism, isometric.
