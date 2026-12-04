# Quiet Luxury / Old Money

Slug：`quiet-luxury`｜分类：亚文化与情绪｜上游年代：2022–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/quiet-luxury.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Understated neutral tones: camel, cream, navy
- No visible branding; quality materials
- Serif type, restrained elegance
- Timeless, expensive-looking calm

- 英文别名：old money, stealth wealth
- 上游所列来源：Anti-logo luxury minimalism (post-'Succession').
- 上游参考例：'Succession' costuming; Loro Piana-adjacent.（识别线索，不表示已实看或获资产授权）
- 易混风格：[minimalism](minimalism.md)、[scandinavian](scandinavian.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f6f2e9",
    "surface": "#fffdf8",
    "surface-strong": "#ece3d1",
    "border": "#d9cdad",
    "text": "#2a2620",
    "text-muted": "#6b6153",
    "primary": "#1f2a44",
    "accent": "#a9825c",
    "hairline": "#b8a575"
  },
  "radius": {
    "sm": "2px",
    "md": "4px",
    "lg": "6px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 2px rgba(42, 38, 32, 0.06)",
    "md": "0 4px 12px rgba(42, 38, 32, 0.08)",
    "lg": "0 12px 28px rgba(42, 38, 32, 0.10)"
  },
  "font": {
    "sans": "'Neue Haas Grotesk', 'Helvetica Neue', system-ui, sans-serif",
    "display": "'Canela', 'Times New Roman', Georgia, serif",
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
  "extra": {
    "hairline": "1px solid var(--color-hairline)",
    "letterspace-label": "0.08em"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

The hairline: a single 1px gold-grey rule (`--hairline`) is the only ornament this style permits — under a header, around a card, beneath a nav — standing in for the stitching on a bespoke suit. There is no logo, no loud color, no gradient; wealth is signaled by restraint, generous whitespace, and one serif display face (Canela) used only for the largest headline on a page. Micro-labels get wide letter-spacing (`--letterspace-label: 0.08em`) instead of color or weight to feel considered rather than shouted.



### Defining traits

- Understated neutral tones: camel, cream, navy
- No visible branding; quality materials
- Serif type, restrained elegance
- Timeless, expensive-looking calm

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- The whole system is built on low-contrast hairlines by design — verify every hairline-only divider still gives a 3:1 non-text contrast ratio, and never use a hairline alone to indicate an interactive input's boundary without a focus-state check via 当前工程的对应校验.
- `--color-text-muted` (#6b6153) on `--color-bg`/`--color-surface-strong` must be checked — restrained palettes tempt low-contrast muted text that reads as "elegant" but fails AA.
- Focus indicators must not rely on the hairline alone; add a visible 2px `--color-primary` focus ring so keyboard users get real signal, not just a subtler line.



### Do

- ✅ Let whitespace (`--space-12`, `--space-16`, `--space-24`) do the work that decoration would in louder styles.
- ✅ Reserve `--font-display` for one headline per view; everything else stays in the quiet sans.
- ✅ Use the hairline as the single consistent ornament across every component.

### Don't

- ❌ Add a logo, icon badge, or any branded mark — the whole point is anti-logo restraint.
- ❌ Introduce a second accent color beyond `--color-accent` (camel/tan) — one is plenty.
- ❌ Use heavy shadows or saturated fills — anything louder than `--shadow-md` breaks the calm.

### Don't confuse this with…

*Commonly confused neighbors:* minimalism, scandinavian.
