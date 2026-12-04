# Linear Style

Slug：`linear-dark`｜分类：扁平与平台系统｜上游年代：2020–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/linear-dark.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Dark UI with subtle purple/blue gradients
- Crisp small type, hairline borders
- Glow accents, fast micro-interactions
- Refined, fast, premium SaaS

- 英文别名：Linear app style, product dark gradient
- 上游所列来源：Linear (issue tracker) product aesthetic.
- 上游参考例：Linear.app; many 2020s dev-tool sites.（识别线索，不表示已实看或获资产授权）
- 易混风格：[dark-mode](dark-mode.md)、[bento-grid](bento-grid.md)、[geist](geist.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#08090a",
    "surface": "#101113",
    "surface-strong": "#17181b",
    "border": "rgba(255,255,255,0.09)",
    "text": "#f7f8f8",
    "text-muted": "#8a8f98",
    "primary": "#5e6ad2",
    "accent": "#4ea7fc",
    "glow": "rgba(94,106,210,0.5)"
  },
  "radius": {
    "sm": "6px",
    "md": "8px",
    "lg": "12px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 2px rgba(0,0,0,0.4)",
    "md": "0 4px 16px rgba(0,0,0,0.5)",
    "lg": "0 16px 40px rgba(0,0,0,0.6)"
  },
  "font": {
    "sans": "'Inter', system-ui, -apple-system, sans-serif",
    "display": "'Inter', system-ui, sans-serif",
    "mono": "'Berkeley Mono', ui-monospace, monospace"
  },
  "text": {
    "xs": "0.75rem",
    "sm": "0.8125rem",
    "base": "0.9375rem",
    "lg": "1.0625rem",
    "xl": "1.25rem",
    "2xl": "1.625rem",
    "3xl": "2.125rem",
    "4xl": "2.75rem",
    "5xl": "3.75rem"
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
    "standard": "cubic-bezier(0.2, 0, 0, 1)"
  },
  "extra": {
    "bg-image": "radial-gradient(60% 45% at 50% -5%, rgba(94,106,210,0.18) 0%, transparent 60%), var(--color-bg)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A near-black canvas with a single soft radial glow bleeding down from the top (`--bg-image`: `radial-gradient(60% 45% at 50% -5%, rgba(94,106,210,0.18) 0%, transparent 60%)`), hairline borders at 9% white opacity, and an indigo `--color-primary` that reappears as a diffuse `--color-glow` behind focused/active elements. The glow is always top-anchored and always the same indigo — it's the one splash of color in an otherwise monochrome system.



### Defining traits

- Dark UI with subtle purple/blue gradients
- Crisp small type, hairline borders
- Glow accents, fast micro-interactions
- Refined, fast, premium SaaS

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- `--color-text-muted` (#8a8f98) on `--color-bg`/`--color-surface` is close to the AA threshold for small UI text — verify with 当前工程的对应校验, especially for `--text-xs` labels.
- The condensed type scale (`--text-base: 0.9375rem`) trims default sizes below 16px — ensure body copy never drops smaller than `--text-sm` and respect user zoom/font-size overrides.
- Glow effects (`--color-glow`, `--bg-image`) must never be the only signal for focus or active state — always pair with a visible border or fill change for users with reduced contrast sensitivity or `prefers-reduced-motion`.



### Do

- ✅ Keep the ambient radial glow singular and top-anchored — one glow source per screen, not scattered accents.
- ✅ Use hairline borders (`rgba(255,255,255,0.09)`) as the primary structural device between the three tone steps.
- ✅ Reserve indigo/blue saturation for interactive and focus states only.

### Don't

- ❌ Add multiple competing glow sources or colors — Linear's restraint depends on a single indigo accent.
- ❌ Increase border opacity/weight beyond a hairline — heavier borders read as a different, boxier style.
- ❌ Drop below the condensed but still-accessible type scale — smaller than `--text-xs` breaks legibility.

### Don't confuse this with…

*Commonly confused neighbors:* dark-mode, bento-grid, geist.
