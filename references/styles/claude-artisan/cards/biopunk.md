# Biopunk

Slug：`biopunk`｜分类：复古未来主义｜上游年代：1990s–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/biopunk.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Wet organic textures, flesh and fungus
- Bio-luminescence, veins, membranes
- Genetic/lab motifs
- Body-horror-adjacent futurism

- 英文别名：organic sci-fi, biotech
- 上游所列来源：Offshoot of cyberpunk focused on biotechnology.
- 上游参考例：The Thing; Scorn; Annihilation.（识别线索，不表示已实看或获资产授权）
- 易混风格：[cyberpunk](cyberpunk.md)、[organic-design](organic-design.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#0a1410",
    "surface": "#10201a",
    "surface-strong": "#16291f",
    "border": "#2f6b4c",
    "text": "#e6f5ea",
    "text-muted": "#9fc9ac",
    "primary": "#39ff8c",
    "accent": "#d63bff",
    "membrane": "#1f3d2c"
  },
  "radius": {
    "sm": "40% 60% 55% 45% / 45% 40% 60% 55%",
    "md": "60% 40% 55% 45% / 50% 55% 45% 50%",
    "lg": "55% 45% 60% 40% / 45% 55% 40% 60%",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 0 10px rgba(57,255,140,0.25)",
    "md": "0 0 22px rgba(57,255,140,0.3)",
    "lg": "0 0 40px rgba(57,255,140,0.35)"
  },
  "font": {
    "sans": "'Space Grotesk', 'IBM Plex Sans', system-ui, sans-serif",
    "display": "'Space Grotesk', 'IBM Plex Mono', sans-serif",
    "mono": "'IBM Plex Mono', ui-monospace, monospace"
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
    "glow-border": "1px solid rgba(57,255,140,0.5)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Fluid, asymmetric organic-blob radii (`--radius-sm`/`md`/`lg` are all multi-value elliptical shapes, never a plain circle) on every container, as if each surface were grown rather than drawn. Surfaces pulse with a soft `--color-primary` bio-luminescent glow instead of a drop shadow, and a `--color-membrane` tone lines interior edges like tissue.



### Defining traits

- Wet organic textures, flesh and fungus
- Bio-luminescence, veins, membranes
- Genetic/lab motifs
- Body-horror-adjacent futurism

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- The near-black `--color-bg` with glowing green/magenta accents needs explicit contrast verification for body text — glow shadows don't add to actual contrast ratio, only `--color-text` vs background does.
- Pulsing/breathing glow animation on cards and loaders must respect `prefers-reduced-motion` — freeze at mid-glow intensity instead of stopping abruptly.
- Asymmetric organic radii can make focus outlines look clipped — use `outline` with generous `outline-offset` rather than trying to match the blob curvature exactly.



### Do

- ✅ Give every container an asymmetric organic radius — no two blobs should look identical.
- ✅ Use glow (`box-shadow`, not `border`) as the primary depth cue instead of hard drop shadows.
- ✅ Reserve `--color-accent` (magenta) for anomaly/mutation/alert states to keep it meaningful.

### Don't

- ❌ Apply the blob radius to dense data tables or grids — it destroys scannability.
- ❌ Use crisp hard-edged shadows — everything should feel soft, wet, and glowing.
- ❌ Let the glow animation run indefinitely without a reduced-motion fallback.

### Don't confuse this with…

*Commonly confused neighbors:* cyberpunk, organic-design.

vs cyberpunk: cyberpunk is hard-edged neon HUD on black with clipped rectangular corners; biopunk is soft organic blobs with a wet bio-luminescent glow and no hard geometry. vs organic-design: organic-design uses natural curves in a calm, often light, wellness-brand context; biopunk pushes the same curvature into a dark, body-horror-adjacent sci-fi register.
