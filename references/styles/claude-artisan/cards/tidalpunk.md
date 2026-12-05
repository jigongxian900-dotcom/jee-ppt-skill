# Tidalpunk

Slug：`tidalpunk`｜分类：复古未来主义｜上游年代：2019–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/tidalpunk.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Ocean tech: wave/tidal energy, kelp, coral
- Blues, teals, salvaged materials
- Sustainable seafaring future
- Hopeful, aquatic, resourceful

- 英文别名：oceanpunk
- 上游所列来源：Ocean-focused optimistic offshoot of solarpunk.
- 上游参考例：Tidalpunk art community.（识别线索，不表示已实看或获资产授权）
- 易混风格：[solarpunk](solarpunk.md)、[seapunk](seapunk.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#0a3d3f",
    "surface": "#0f4d4f",
    "surface-strong": "#145e60",
    "border": "#2f8b83",
    "text": "#e8f6f3",
    "text-muted": "#a9d6cf",
    "primary": "#22b8a3",
    "accent": "#d9a441",
    "kelp": "#3f7d4a"
  },
  "radius": {
    "sm": "8px",
    "md": "14px",
    "lg": "22px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 8px rgba(0,0,0,0.25)",
    "md": "0 8px 20px rgba(0,0,0,0.30)",
    "lg": "0 16px 40px rgba(0,0,0,0.35)"
  },
  "font": {
    "sans": "'Space Grotesk', 'Inter', system-ui, sans-serif",
    "display": "'Space Grotesk', 'Poppins', sans-serif",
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
    "wave-crest": "radial-gradient(circle at 10px -6px, transparent 8px, var(--color-primary) 9px) 0 0/20px 12px repeat-x",
    "kelp-fade": "linear-gradient(180deg, var(--color-surface) 0%, var(--color-bg) 100%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A wave-crest scalloped edge (`--wave-crest`, the same radial-gradient scallop technique as a shoreline) topping every card and panel, sitting on a deep-teal ocean gradient (`--kelp-fade`) that darkens toward the page background — as if each surface is a platform emerging from the sea. Gold `--color-accent` marks solar/energy elements against the dominant blues and greens.



### Defining traits

- Ocean tech: wave/tidal energy, kelp, coral
- Blues, teals, salvaged materials
- Sustainable seafaring future
- Hopeful, aquatic, resourceful

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- This is a dark-surface style — verify `--color-text-muted` (#a9d6cf) on `--color-surface`/`--color-bg` clears 4.5:1, especially where `--kelp-fade` darkens toward `--color-bg`.
- `--wave-crest` scallop pseudo-elements must be `aria-hidden` and non-interactive — decoration only, never a content boundary.
- Don't rely on teal-vs-gold alone to distinguish status (info vs. energy/warning) — colorblind users need an icon or label pairing.



### Do

- ✅ Use the wave-crest scallop consistently at card/section boundaries, echoing a shoreline.
- ✅ Let `--kelp-fade` darken surfaces toward the page background for a sense of depth/submersion.
- ✅ Reserve gold `--color-accent` for energy/positive actions against the dominant teal-green palette.

### Don't

- ❌ Apply the wave-crest scallop to small interactive controls like buttons — it's a section/card-level motif.
- ❌ Introduce cold grays or neutrals — this palette stays in the ocean blue-green-gold family throughout.
- ❌ Skip the gradient depth cue (`--kelp-fade`) and use flat single-color surfaces — the sense of submersion is part of the signature.

### Don't confuse this with…

*Commonly confused neighbors:* solarpunk, seapunk.
