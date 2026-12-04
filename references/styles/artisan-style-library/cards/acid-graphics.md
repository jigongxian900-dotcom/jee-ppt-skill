# Acid Graphics / Acid Design

Slug：`acid-graphics`｜分类：亚文化与情绪｜上游年代：2019–present (evokes 90s rave)

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/acid-graphics.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Melted chrome type, distorted 3D blobs
- Toxic greens, purples, chrome
- Trippy warped compositions
- Rave/underground energy

- 英文别名：acid design, psybient graphics, Y2K acid
- 上游所列来源：Revival of 90s rave/acid-house flyer graphics.
- 上游参考例：Techno/rave posters; 2020s fashion (Balenciaga-adjacent).（识别线索，不表示已实看或获资产授权）
- 易混风格：[chromecore](chromecore.md)、[psychedelic](psychedelic.md)、[holographic](holographic.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#0a0510",
    "surface": "#1a0f2e",
    "surface-strong": "#2a1a45",
    "border": "#ccff00",
    "text": "#eafff0",
    "text-muted": "rgba(234, 255, 240, 0.68)",
    "primary": "#ccff00",
    "accent": "#ff2ee0",
    "toxic-green": "#7cff2e"
  },
  "radius": {
    "sm": "4px",
    "md": "10px",
    "lg": "18px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 10px rgba(204, 255, 0, 0.18)",
    "md": "0 8px 28px rgba(255, 46, 224, 0.25), 0 0 0 1px rgba(204,255,0,0.15)",
    "lg": "0 18px 48px rgba(124, 255, 46, 0.22), 0 0 0 1px rgba(255,46,224,0.2)"
  },
  "font": {
    "sans": "'Space Grotesk', 'Helvetica Neue', system-ui, sans-serif",
    "display": "'Chrome', 'Arial Black', 'Space Grotesk', sans-serif",
    "mono": "'JetBrains Mono', ui-monospace, monospace"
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
    "standard": "cubic-bezier(0.6, 0, 0.2, 1.4)",
    "entrance": "cubic-bezier(0.2, 1.4, 0.4, 1)",
    "exit": "cubic-bezier(0.6, 0, 1, 1)"
  },
  "extra": {
    "chrome-gradient": "linear-gradient(120deg, #eafff0 0%, #ccff00 22%, #ff2ee0 50%, #7cff2e 74%, #eafff0 100%)",
    "bg-image": "radial-gradient(140% 100% at 10% -10%, #2a1a45 0%, #0a0510 55%, #150826 100%)",
    "warp": "skewY(-1.4deg) rotate(-0.6deg)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A five-stop chrome gradient (`--chrome-gradient`: off-white → toxic lime → hot magenta → acid green → off-white) painted across type and key surfaces to simulate melted liquid-metal lettering, plus a slight skew/rotate warp (`--warp: skewY(-1.4deg) rotate(-0.6deg)`) applied to hero blocks so the whole layout feels like it's mid-melt over a near-black purple void.



### Defining traits

- Melted chrome type, distorted 3D blobs
- Toxic greens, purples, chrome
- Trippy warped compositions
- Rave/underground energy

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- `--color-text-muted` at 68% opacity on `--color-bg` is a near-black background with reduced-opacity light text — re-verify with 当前工程的对应校验; bump opacity or switch to a solid muted tone if it fails.
- `--chrome-gradient` text (background-clip: text) must never carry the only copy of critical information — always keep a solid-color fallback for body/paragraph text, restrict the gradient treatment to short headlines/logotype.
- The `--warp` skew/rotate transform and gradient-sweep loading animation must respect `prefers-reduced-motion: reduce` — disable the warp entrance and swap the sweep for a static state.



### Do

- ✅ Reserve the chrome gradient for display type and one hero CTA — using it everywhere flattens its impact.
- ✅ Keep dense UI (tables, forms, tooltips) flat and legible; save warp/gradient chaos for marketing surfaces.
- ✅ Layer acid lime, magenta, and toxic green together — the clash of all three is what reads as "acid," not any single color alone.

### Don't

- ❌ Warp or skew body text — it becomes illegible fast.
- ❌ Use pastel or muted versions of these colors — the palette must stay maximally saturated/toxic.
- ❌ Animate the chrome sweep or warp transform without a `prefers-reduced-motion` fallback.

### Don't confuse this with…

*Commonly confused neighbors:* chromecore, psychedelic, holographic.
