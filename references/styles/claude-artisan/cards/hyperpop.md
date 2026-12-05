# Hyperpop Visuals

Slug：`hyperpop`｜分类：亚文化与情绪｜上游年代：2019–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/hyperpop.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Oversaturated candy + glitch chaos
- 3D chrome, distorted type, motion blur
- Ironic maximal internet-native energy
- Loud, fast, chaotic

- 英文别名：hyperpop, glitchcore pop
- 上游所列来源：Hyperpop music-scene visual identity.
- 上游参考例：100 gecs; SOPHIE-adjacent visuals.（识别线索，不表示已实看或获资产授权）
- 易混风格：[maximalism](maximalism.md)、[acid-graphics](acid-graphics.md)、[glitch-art](glitch-art.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#0d0018",
    "surface": "#1a0330",
    "surface-strong": "#290548",
    "border": "#ff2fd0",
    "text": "#fbf3ff",
    "text-muted": "#d6a9f0",
    "primary": "#ff2fd0",
    "accent": "#2ff3ff",
    "lime": "#c6ff2f"
  },
  "radius": {
    "sm": "4px",
    "md": "10px",
    "lg": "18px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 0 0 2px var(--color-primary), 0 0 14px rgba(255,47,208,0.5)",
    "md": "-2px 0 0 var(--color-accent), 2px 0 0 var(--color-primary), 0 8px 24px rgba(255,47,208,0.35)",
    "lg": "-3px 0 0 var(--color-accent), 3px 0 0 var(--color-primary), 0 16px 42px rgba(255,47,208,0.4)"
  },
  "font": {
    "sans": "'Space Grotesk', 'Arial', sans-serif",
    "display": "'Rubik', 'Chrome Bold', 'Arial Black', sans-serif",
    "mono": "'JetBrains Mono', ui-monospace, monospace"
  },
  "text": {
    "xs": "0.75rem",
    "sm": "0.875rem",
    "base": "1rem",
    "lg": "1.125rem",
    "xl": "1.4rem",
    "2xl": "1.9rem",
    "3xl": "2.6rem",
    "4xl": "3.6rem",
    "5xl": "5.2rem"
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
    "standard": "cubic-bezier(0.68, -0.55, 0.27, 1.55)",
    "candy-gradient": "linear-gradient(120deg, var(--color-primary), var(--color-accent) 50%, var(--color-lime))",
    "glitch-text-shadow": "-1px 0 var(--color-accent), 1px 0 var(--color-primary)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A chromatic-aberration glitch offset — a `--candy-gradient` fill sliding across every surface plus a doubled `--glitch-text-shadow` (magenta/cyan split) on headline type — layered onto near-black surfaces edged in hot pink. Interactive elements get a bouncy overshoot easing (`--ease-standard: cubic-bezier(0.68, -0.55, 0.27, 1.55)`) so nothing settles calmly; it should feel like the UI is slightly overdriven.



### Defining traits

- Oversaturated candy + glitch chaos
- 3D chrome, distorted type, motion blur
- Ironic maximal internet-native energy
- Loud, fast, chaotic

### Accessibility corrections (required)

- Provide `prefers-reduced-motion` overrides that disable the overshoot easing and glitch-jitter animations — the bouncy, RGB-split motion is exactly the kind that triggers motion sensitivity.
- `--glitch-text-shadow` splits color away from the glyph edge; never apply it to body text or long labels — restrict to short display headlines and verify the base text color still clears contrast on its own.
- Check `--color-text-muted` (#d6a9f0) against `--color-bg` (#0d0018) with 当前工程的对应校验 — light purple on near-black can fail at small sizes despite looking vivid.



### Do

- ✅ Reserve the RGB-split glitch shadow for short display headlines, never body copy.
- ✅ Use the bouncy overshoot easing consistently on interactive feedback (buttons, toggles) so the chaos feels systematic.
- ✅ Keep data-dense surfaces (tables) flat and calm so the glitch energy stays legible where it matters.

### Don't

- ❌ Don't apply glitch shadows or candy gradients to paragraph text.
- ❌ Don't skip `prefers-reduced-motion` handling — this is one of the highest-motion styles in the catalog.
- ❌ Don't tone down the saturation "for taste" — muted hyperpop isn't hyperpop, it's just neon-lite.

### Don't confuse this with…

*Commonly confused neighbors:* maximalism, acid-graphics, glitch-art.
