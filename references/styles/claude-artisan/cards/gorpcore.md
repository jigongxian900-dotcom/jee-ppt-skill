# Gorpcore

Slug：`gorpcore`｜分类：亚文化与情绪｜上游年代：2017–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/gorpcore.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Technical outdoor apparel as everyday style
- Earthy + hi-vis accent palette
- Functional, rugged, utilitarian
- Trail/mountain aesthetic

- 英文别名：outdoorsy, techwear-lite
- 上游所列来源：Fashion trend elevating technical outdoor gear ('GORP').
- 上游参考例：Arc'teryx/Salomon-driven fashion.（识别线索，不表示已实看或获资产授权）
- 易混风格：[normcore](normcore.md)、[techwear](techwear.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#e8e4d8",
    "surface": "#f2efe6",
    "surface-strong": "#ddd7c4",
    "border": "#4a4638",
    "text": "#24221b",
    "text-muted": "#565243",
    "primary": "#3c5a3e",
    "accent": "#e8630a",
    "hi-vis": "#d7ff3f"
  },
  "radius": {
    "sm": "2px",
    "md": "4px",
    "lg": "6px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 2px rgba(36,34,27,0.2)",
    "md": "0 4px 12px rgba(36,34,27,0.24)",
    "lg": "0 10px 24px rgba(36,34,27,0.28)"
  },
  "font": {
    "sans": "'Helvetica Neue', 'Inter', Arial, sans-serif",
    "display": "'Bebas Neue', 'Oswald', Arial, sans-serif",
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
    "standard": "cubic-bezier(0.2, 0, 0, 1)",
    "stitch-line": "repeating-linear-gradient(90deg, var(--color-hi-vis) 0 6px, transparent 6px 12px)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

The gear-tag treatment: sharp, barely-rounded rectangles (`--radius-sm: 2px`) in earthy khaki/olive, trimmed with a repeating dashed "stitch line" (`--ease-stitch-line`) that mimics reinforced trail-gear seams, and exactly one hi-vis lime accent (`--color-hi-vis`) reserved for the single most important action — like a rescue-orange zipper pull on an otherwise muted jacket. Condensed all-caps display type stands in for gear-label typography ("WATERPROOF", "3L SHELL").



### Defining traits

- Technical outdoor apparel as everyday style
- Earthy + hi-vis accent palette
- Functional, rugged, utilitarian
- Trail/mountain aesthetic

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- `--color-hi-vis` (#d7ff3f) is near-white in luminance — never use it as body text color; reserve it for fills with dark text, and verify pairings with 当前工程的对应校验.
- Keep hi-vis to a strict single-accent budget per screen; overuse defeats its "emergency signal" legibility function and creates visual noise.
- The stitch-line pattern must stay decorative (`aria-hidden`), never used to convey state on its own — pair with text or icon.



### Do

- ✅ Reserve `--color-hi-vis` for exactly one action or status per view.
- ✅ Keep corners nearly square — the utilitarian read depends on `--radius-sm`.
- ✅ Use condensed uppercase display type for labels like real gear tags.

### Don't

- ❌ Round every corner into pills — that reads as soft lifestyle branding, not technical gear.
- ❌ Mix in more than one bright accent — hi-vis loses meaning if everything glows.
- ❌ Use glossy gradients or glass blur — the material language is matte technical fabric.

### Don't confuse this with…

*Commonly confused neighbors:* normcore, techwear.
