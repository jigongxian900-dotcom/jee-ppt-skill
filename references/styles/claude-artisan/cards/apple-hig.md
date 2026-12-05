# Apple HIG (pre-Liquid flat)

Slug：`apple-hig`｜分类：扁平与平台系统｜上游年代：2013–2025

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/apple-hig.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Deference: content over chrome
- SF Pro type, generous spacing, subtle depth
- Blur/vibrancy accents, clarity
- Consistent system controls

- 英文别名：Human Interface Guidelines, iOS flat, Cupertino
- 上游所列来源：Apple, iOS 7 through iOS 18.
- 上游参考例：iOS 7–18; macOS pre-Tahoe.（识别线索，不表示已实看或获资产授权）
- 易混风格：[liquid-glass](liquid-glass.md)、[flat-design](flat-design.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f2f2f7",
    "surface": "#ffffff",
    "surface-strong": "#f9f9fb",
    "border": "rgba(60, 60, 67, 0.29)",
    "text": "#1c1c1e",
    "text-muted": "#6e6e73",
    "primary": "#007aff",
    "accent": "#34c759"
  },
  "radius": {
    "sm": "8px",
    "md": "14px",
    "lg": "20px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 3px rgba(0,0,0,0.06)",
    "md": "0 4px 14px rgba(0,0,0,0.08)",
    "lg": "0 12px 32px rgba(0,0,0,0.12)"
  },
  "blur": {
    "backdrop": "20px"
  },
  "font": {
    "sans": "-apple-system, 'SF Pro Text', 'Helvetica Neue', sans-serif",
    "display": "-apple-system, 'SF Pro Display', sans-serif",
    "mono": "'SF Mono', ui-monospace, monospace"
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
    "standard": "cubic-bezier(0.25, 0.1, 0.25, 1)"
  },
  "extra": {
    "vibrancy": "rgba(255,255,255,0.72)",
    "hairline": "0.5px solid var(--color-border)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Content defers to chrome that nearly disappears: hairline `--color-border` dividers (0.5px), generous whitespace (`--space-6`/`--space-8`), soft rounded rectangles (`--radius-sm/md/lg` scale from icon-tile to sheet), and a single confident blue (`--color-primary`) as the only strong-saturation accent — every surface is legible on its own at any brightness before any vibrancy/blur (`--blur-backdrop`, `--extra-vibrancy`) is layered on top.



### Defining traits

- Deference: content over chrome
- SF Pro type, generous spacing, subtle depth
- Blur/vibrancy accents, clarity
- Consistent system controls

### Accessibility corrections (required)

- `--hairline` (0.5px) dividers can vanish entirely on non-Retina displays or with OS-level "Increase Contrast" enabled — respect `prefers-contrast: more` by thickening to a full 1px `--color-border`.
- Vibrancy/blur text must always pass contrast against the busiest content behind it — verify with 当前工程的对应校验 and provide the `@media (prefers-reduced-transparency: reduce)` opaque fallback.
- Don't rely on `--color-accent` green alone for toggle "on" state — pair with knob position, which HIG already does; never remove that positional cue in a redesign.



### Do

- ✅ Use grouped-list hairline dividers instead of individual card shadows wherever content is list-like.
- ✅ Keep exactly one saturated accent (`--color-primary`) as the primary action color per screen.
- ✅ Let large-title headers collapse into compact bars on scroll for the signature deference-to-content motion.

### Don't

- ❌ Add heavy shadows or gradients — depth here is nearly flat by design.
- ❌ Introduce a second bright accent competing with `--color-primary` for attention.
- ❌ Skip the opaque fallback when using `--blur-backdrop`/`--vibrancy`.

### Don't confuse this with…

*Commonly confused neighbors:* liquid-glass, flat-design.
