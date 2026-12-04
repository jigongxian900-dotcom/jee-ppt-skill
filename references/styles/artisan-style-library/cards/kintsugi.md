# Kintsugi

Slug：`kintsugi`｜分类：历史平面设计｜上游年代：15th century–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/kintsugi.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Dark matte ceramic/glaze surfaces (charcoal, near-black) as the base material
- Luminous gold seam lines marking every join, division, or repair — imperfection as a visible feature
- Warm charcoal-and-gold palette only, with slightly irregular hand-drawn seam paths

- 英文别名：golden joinery, kintsukuroi
- 上游所列来源：Japanese art of repairing broken ceramics with gold-dusted lacquer (urushi), rooted in wabi-sabi philosophy — the break and its repair become part of the object's history.
- 上游参考例：Muromachi-period repaired tea bowls (chawan) in the Freer Gallery and Tokyo National Museum collections.（识别线索，不表示已实看或获资产授权）
- 易混风格：[zen-wabisabi](zen-wabisabi.md)、[ukiyo-e](ukiyo-e.md)、[dark-academia](dark-academia.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#1c1a18",
    "surface": "#262320",
    "surface-2": "#322d28",
    "text": "#f0e6d2",
    "text-muted": "#b8ab94",
    "primary": "#d4a53d",
    "accent": "#8a6a3a",
    "seam": "#f0c04d",
    "lacquer": "#100e0c"
  },
  "radius": {
    "sm": "3px",
    "md": "10px",
    "lg": "18px",
    "pill": "999px"
  },
  "shadow": {
    "seam-glow": "0 0 10px rgba(240,192,77,0.45)",
    "vessel": "0 10px 26px rgba(0,0,0,0.5)"
  },
  "blur": {
    "soft": "6px"
  },
  "font": {
    "sans": "Noto Serif JP, Shippori Mincho, Georgia, serif",
    "display": "Shippori Mincho, Noto Serif JP, serif",
    "mono": "ui-monospace, monospace"
  },
  "text": {
    "xs": ".75rem",
    "sm": ".875rem",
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
    "standard": "cubic-bezier(.4,0,.2,1)"
  },
  "extra": {
    "seam-gradient": "linear-gradient(90deg, transparent, #f0c04d 15%, #d4a53d 50%, #f0c04d 85%, transparent)",
    "glaze-sheen": "radial-gradient(circle at 25% 0%, rgba(240,230,210,0.06), transparent 55%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Dark, matte ceramic-like surfaces (charcoal, near-black glaze tones) crossed by luminous gold "seams" — every place two components join, meet, or divide gets a visible gold line instead of a hidden gap or plain rule, as if the interface itself were a repaired vessel. The seam is never perfectly straight; it wanders slightly, like a real fracture line, and glows faintly warmer than a flat gold fill.



### Defining traits

- Dark matte ceramic/glaze surfaces (charcoal, near-black) as the base material
- Luminous gold seam lines marking every join, division, or repair — imperfection as a visible feature
- Warm charcoal-and-gold palette only, no cool colors
- Slightly irregular, hand-drawn seam paths rather than perfectly straight rules

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Body text `--color-text` (#f0e6d2) on `--color-bg` (#1c1a18): approximate contrast is roughly 14:1 — passes WCAG AA and AAA comfortably.
- Gold seam lines are decorative wayfinding, not text — never rely on a seam alone to convey state (e.g. "error"); pair it with a text label or icon.
- `--color-primary` gold (#d4a53d) as text on `--color-bg` clears ~7.8:1, safe for body text; but gold text on `--color-surface-2` (#322d28) drops to ~6.9:1 — still AA-safe, verify with the contrast script per real usage.
- Keep focus rings a solid, opaque gold (`--color-seam`) at 2px+ with offset — the glow shadow alone is too soft to serve as the focus indicator.



### Do

- ✅ Let seams wander slightly off perfectly straight — a hand-drawn crack, not a ruler line.
- ✅ Treat every structural join (card edge, divider, focus state) as an opportunity for a seam, not just decoration.
- ✅ Keep the base surfaces genuinely dark and matte — the gold only reads as luminous against real darkness.

### Don't

- ❌ Add cool colors (blue, teal, violet) anywhere — kintsugi's palette is warm charcoal and gold only.
- ❌ Make every edge a seam — reserve gold for meaningful joins/dividers, or the metaphor collapses into generic gold trim.
- ❌ Round every corner into a soft pill — ceramic vessels have some hard edges; keep `--radius-sm` sharp where two flat planes meet.

### Don't confuse this with…

*Commonly confused neighbors:* zen-wabisabi, ukiyo-e, dark-academia.
