# Clowncore

Slug：`clowncore`｜分类：亚文化与情绪｜上游年代：2019–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/clowncore.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Primary + rainbow clash, polka dots, stripes
- Ruffles, checkerboard, harlequin
- Playful-creepy circus motifs
- Chaotic, loud, campy

- 英文别名：clown aesthetic
- 上游所列来源：Circus/clown maximal color subculture.
- 上游参考例：Clowncore fashion/edits.（识别线索，不表示已实看或获资产授权）
- 易混风格：[kidcore](kidcore.md)、[memphis-design](memphis-design.md)、[maximalism](maximalism.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#fef7e0",
    "surface": "#ffffff",
    "surface-strong": "#fff2f8",
    "border": "#16161d",
    "text": "#16161d",
    "text-muted": "#514f5c",
    "primary": "#ff2d55",
    "accent": "#ffd400",
    "blue": "#2f6fed",
    "green": "#17b26a"
  },
  "radius": {
    "sm": "8px",
    "md": "20px",
    "lg": "32px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "3px 3px 0 var(--color-border)",
    "md": "5px 5px 0 var(--color-border)",
    "lg": "8px 8px 0 var(--color-border)"
  },
  "font": {
    "sans": "'Baloo 2', 'Comic Neue', system-ui, sans-serif",
    "display": "'Fredoka', 'Baloo 2', system-ui, sans-serif",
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
    "standard": "cubic-bezier(0.34, 1.56, 0.64, 1)"
  },
  "extra": {
    "polka-dots": "radial-gradient(circle, var(--color-primary) 2px, transparent 2.5px)",
    "rainbow-stripe": "linear-gradient(90deg, #ff2d55, #ffd400, #17b26a, #2f6fed, #ff2d55)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A hard black `--color-border` outlines every shape while a full-primary `--rainbow-stripe` gradient and a repeating `--polka-dots` texture get applied across surfaces in clashing combinations — red, yellow, blue, green never blend, they collide. Radii bounce between very round (circus tent scallops) and comic-thick outlines, with a flat hard-offset `--shadow-*` (no blur) that reads as a cardboard cutout, not a soft drop shadow.



### Defining traits

- Primary + rainbow clash, polka dots, stripes
- Ruffles, checkerboard, harlequin
- Playful-creepy circus motifs
- Chaotic, loud, campy

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Clashing primary colors are prone to vibration/afterimage effects for some users — keep `--polka-dots` and `--rainbow-stripe` restricted to borders/accents/backgrounds behind large text, never as a fill directly under body copy.
- Verify every primary color pairing (`--color-primary`/`--color-blue`/`--color-green`/`--color-accent` against `--color-text`) individually with 当前工程的对应校验 — a palette this loud needs every combination checked, not just one.
- The bouncy `--ease-standard` overshoot and rapid multi-color loading cycle should respect `prefers-reduced-motion`, collapsing to a single calm color and a linear ease.



### Do

- ✅ Rotate through all four accent colors (primary/blue/green/accent) for status and state, not just one.
- ✅ Keep the thick black outline on every shape — it's what holds the clashing colors together as one system.
- ✅ Use `--polka-dots`/`--rainbow-stripe` as borders, headers, and background texture, never under long body text.

### Don't

- ❌ Tone down the color clash into a harmonious palette — the discord is the point.
- ❌ Drop the black outline in favor of soft shadows — that reads as a different, softer style entirely.
- ❌ Run the bouncy animations at full intensity for users who've opted into reduced motion.

### Don't confuse this with…

*Commonly confused neighbors:* kidcore, memphis-design, maximalism.
