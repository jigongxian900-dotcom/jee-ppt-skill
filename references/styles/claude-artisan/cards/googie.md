# Googie

Slug：`googie`｜分类：复古未来主义｜上游年代：1945–1969

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/googie.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Upswept roofs, boomerangs, starbursts, atoms
- Bold neon signage, cantilevers
- Space-age optimism
- Amoeba/kidney-bean shapes

- 英文别名：populuxe, doo-wop architecture
- 上游所列来源：Southern California car-culture architecture.
- 上游参考例：LAX Theme Building; retro motel/diner signs.（识别线索，不表示已实看或获资产授权）
- 易混风格：[atompunk](atompunk.md)、[streamline-moderne](streamline-moderne.md)、[space-age](space-age.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f5ede0",
    "surface": "#ffffff",
    "surface-strong": "#fff2df",
    "border": "#1f2a44",
    "text": "#1f2a44",
    "text-muted": "#4c5878",
    "primary": "#ff6b3d",
    "accent": "#1fb6b0",
    "gold": "#f0b429"
  },
  "radius": {
    "sm": "4px",
    "md": "4px 24px 4px 24px",
    "lg": "8px 48px 8px 48px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "3px 3px 0 var(--color-border)",
    "md": "5px 5px 0 var(--color-border)",
    "lg": "8px 8px 0 var(--color-border)"
  },
  "font": {
    "sans": "'Century Gothic', 'Avant Garde', 'Futura', sans-serif",
    "display": "'Broadway', 'Cooper Black', 'Futura', sans-serif",
    "mono": "ui-monospace, monospace"
  },
  "text": {
    "xs": "0.75rem",
    "sm": "0.875rem",
    "base": "1rem",
    "lg": "1.125rem",
    "xl": "1.5rem",
    "2xl": "2rem",
    "3xl": "2.75rem",
    "4xl": "3.75rem",
    "5xl": "5rem"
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
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Hard offset shadows and asymmetric radii that mimic upswept roofs and boomerang forms: every raised surface gets a flat, unblurred `--shadow-sm/md/lg` (a solid color offset, not a blur), and the corner radius itself is asymmetric (`4px 24px 4px 24px`) rather than uniform — echoing the cantilevered, kidney-bean geometry of Googie architecture. Gold, orange, and teal pop hard against a warm cream base.



### Defining traits

- Upswept roofs, boomerangs, starbursts, atoms
- Bold neon signage, cantilevers
- Space-age optimism
- Amoeba/kidney-bean shapes

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Hard offset shadows can visually merge with adjacent dark elements — keep at least `--space-3` gap around shadowed elements so the offset stays legible.
- Asymmetric radii on small tap targets (badges, buttons) can make hit-testing feel imprecise — keep the actual clickable/tappable box rectangular even when the visual radius is asymmetric.
- Verify `--color-primary` orange and `--color-gold` on `--color-bg` cream both clear 4.5:1 for body text use; reserve them for large text/UI chrome if not.



### Do

- ✅ Keep the asymmetric radius consistent in direction (top-left/bottom-right sweep) across all components.
- ✅ Use hard, unblurred offset shadows everywhere — no soft blurred shadows in this style.
- ✅ Let gold/teal pop against the cream base for accents and small UI, not large text blocks.

### Don't

- ❌ Blur the shadows — Googie shadows are flat, hard-edged offsets, not soft drop shadows.
- ❌ Use a uniform border-radius; symmetry undercuts the "boomerang" signature.
- ❌ Overcrowd a single view with too many starburst/atom motifs — reserve for hero moments.

### Don't confuse this with…

*Commonly confused neighbors:* atompunk, streamline-moderne, space-age.
