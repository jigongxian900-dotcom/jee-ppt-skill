# Swiss Punk / New Wave

Slug：`swiss-punk`｜分类：粗野主义与反设计｜上游年代：1978–1990

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/swiss-punk.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Deconstructed Swiss grid; tilted, layered type
- Wide letter-spacing, stepped baselines, rules
- Photographic collage, gradients (Greiman's digital work)
- Rebellion against rigid International Style

- 英文别名：new wave typography, punk typography
- 上游所列来源：Wolfgang Weingart (Basel), spread by April Greiman and Dan Friedman in the US.
- 上游参考例：April Greiman 'Does It Make Sense?' (1986); Weingart Typographische Monatsblätter.（识别线索，不表示已实看或获资产授权）
- 易混风格：[swiss-design](swiss-design.md)、[deconstructivism](deconstructivism.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f1f0ea",
    "surface": "#ffffff",
    "surface-strong": "#e7e5db",
    "border": "#16161a",
    "text": "#16161a",
    "text-muted": "#4c4c50",
    "primary": "#ff2e63",
    "accent": "#08b2e3",
    "yellow": "#ffd400"
  },
  "radius": {
    "sm": "0px",
    "md": "0px",
    "lg": "0px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "3px 3px 0 var(--color-border)",
    "md": "5px 5px 0 var(--color-border)",
    "lg": "9px 9px 0 var(--color-border)"
  },
  "font": {
    "sans": "'Helvetica Neue', 'Univers', Arial, sans-serif",
    "display": "'Helvetica Neue', 'Univers', Arial, sans-serif",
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
    "standard": "cubic-bezier(0.6, 0, 0.4, 1)"
  },
  "extra": {
    "tilt-deg": "-2.5deg",
    "rule-line": "3px solid var(--color-border)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Take the rigid Swiss/International-Style grid and deliberately break it: type set at `--extra-tilt-deg`, thick rule lines (`--extra-rule-line`) layered at odd angles, and hard offset shadows (`--shadow-sm/md/lg`) standing in for the depth Swiss Design never used. Helvetica/Univers stays as the type backbone — the punk move is composition, not typeface choice.



### Defining traits

- Deconstructed Swiss grid; tilted, layered type
- Wide letter-spacing, stepped baselines, rules
- Photographic collage, gradients (Greiman's digital work)
- Rebellion against rigid International Style

### Accessibility corrections (required)

- Tilted (`--tilt-deg`) headline type must stay decorative-only — never rotate body paragraphs or form labels past a few degrees, and never tilt the text a screen reader needs verbatim.
- Wide letter-spacing plus small `--text-xs`/`--text-sm` sizes can hurt legibility — keep body copy at `--text-base` or larger and verify contrast of `--color-text-muted` on `--color-bg` with 当前工程的对应校验.
- Offset hard shadows (`--shadow-*`) are decorative, not focus indicators — always add a separate visible focus outline for keyboard navigation.



### Do

- ✅ Keep Helvetica/Univers as the disciplined typographic backbone even while composition breaks the grid.
- ✅ Use rule lines (`--rule-line`) as a recurring graphic device tying sections together.
- ✅ Reserve tilt for a small number of accent elements per view — one or two, not everything.

### Don't

- ❌ Use a script or display font other than the Swiss sans stack — the tension comes from disciplined type in a broken layout, not decorative lettering.
- ❌ Round any corners — zero radius is structural to this style.
- ❌ Tilt more than a couple of elements per screen; over-tilting reads as sloppy, not intentional.

### Don't confuse this with…

*Commonly confused neighbors:* swiss-design, deconstructivism.
