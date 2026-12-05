# Brutalist Minimalism

Slug：`editorial-brutalist-minimal`｜分类：极简、编辑与有机｜上游年代：2018–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/editorial-brutalist-minimal.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Big type, hairline rules, monospace accents
- Lots of whitespace, few colors
- Exposed structure without decoration
- Cold, confident, editorial

- 英文别名：minimal brutalism
- 上游所列来源：Cross of brutalism's honesty with minimalism's restraint.
- 上游参考例：Fashion/agency portfolios; type-foundry sites.（识别线索，不表示已实看或获资产授权）
- 易混风格：[brutalism](brutalism.md)、[minimalism](minimalism.md)、[swiss-design](swiss-design.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#ffffff",
    "surface": "#ffffff",
    "surface-strong": "#f2f2f0",
    "border": "#111111",
    "text": "#0a0a0a",
    "text-muted": "#6b6b6b",
    "primary": "#0a0a0a",
    "accent": "#ff3b1f"
  },
  "radius": {
    "sm": "0px",
    "md": "0px",
    "lg": "0px",
    "pill": "0px"
  },
  "shadow": {
    "sm": "none",
    "md": "none",
    "lg": "none"
  },
  "font": {
    "sans": "'Helvetica Neue', 'Arial', sans-serif",
    "display": "'Helvetica Neue', 'Arial', sans-serif",
    "mono": "'IBM Plex Mono', ui-monospace, monospace"
  },
  "text": {
    "xs": "0.75rem",
    "sm": "0.875rem",
    "base": "1rem",
    "lg": "1.125rem",
    "xl": "1.5rem",
    "2xl": "2rem",
    "3xl": "2.75rem",
    "4xl": "4rem",
    "5xl": "5.5rem"
  },
  "space": {
    "1": "4px",
    "2": "8px",
    "3": "12px",
    "4": "16px",
    "6": "24px",
    "8": "40px",
    "12": "64px",
    "16": "96px",
    "24": "144px"
  },
  "ease": {
    "standard": "linear"
  },
  "extra": {
    "hairline": "1px solid var(--color-border)",
    "tag-font": "700 var(--text-xs) var(--font-mono)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Oversized type set against total structural silence: massive `--text-4xl`/`--text-5xl` display sizes on zero-radius, zero-shadow surfaces separated only by a `--hairline` rule, with small `--tag-font` monospace labels acting as the only ornament allowed. Nothing floats, nothing glows — hierarchy comes entirely from scale and whitespace.



### Defining traits

- Big type, hairline rules, monospace accents
- Lots of whitespace, few colors
- Exposed structure without decoration
- Cold, confident, editorial

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Oversized display type (`--text-4xl`/`5xl`) at tight `line-height` can clip descenders — verify line-height ≥1.05 minimum and test at real viewport widths.
- Because shadows and radius are entirely absent, focus states depend entirely on the `--hairline`/`--color-accent` border swap — make sure that swap is visually obvious (2px minimum) and never removed.
- `--color-text-muted` gray must clear 4.5:1 against `--color-bg` white — verify explicitly since a "cold, confident" gray often skews too light.



### Do

- ✅ Let type scale alone create hierarchy — resist the urge to add boxes or shadows for emphasis.
- ✅ Use `--tag-font` monospace labels as the only decorative flourish permitted.
- ✅ Keep spacing generous and consistent (`--space-8` and up) between major sections.

### Don't

- ❌ Add any border-radius, shadow, or gradient — the flatness is the entire point.
- ❌ Default to boxed "card" containers when a hairline divider would do.
- ❌ Use ease-out/spring transitions — stick to `linear` for the cold, mechanical feel.

### Don't confuse this with…

*Commonly confused neighbors:* brutalism, minimalism, swiss-design.
