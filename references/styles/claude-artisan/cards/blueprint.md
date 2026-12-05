# Blueprint / Technical Drawing

Slug：`blueprint`｜分类：纹理、材料与渲染｜上游年代：Drafting heritage

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/blueprint.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- White line-work on cyan/blue ground
- Grid paper, dimension lines, callouts
- Monospace annotations
- Precise, technical, honest

- 英文别名：schematic, wireframe aesthetic, draft
- 上游所列来源：Architectural/engineering cyanotype drawings.
- 上游参考例：Product 'how it works' sections; engineering brand sites.（识别线索，不表示已实看或获资产授权）
- 易混风格：[ascii-terminal](ascii-terminal.md)、[isometric](isometric.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#0d3b66",
    "surface": "#0f4a7d",
    "surface-strong": "#135a96",
    "border": "#bcd9f0",
    "text": "#eaf4ff",
    "text-muted": "#9fc4e6",
    "primary": "#ffffff",
    "accent": "#ffb703"
  },
  "radius": {
    "sm": "0px",
    "md": "0px",
    "lg": "0px",
    "pill": "2px"
  },
  "shadow": {
    "sm": "0 1px 0 rgba(255,255,255,0.15)",
    "md": "0 2px 8px rgba(0,0,0,0.35)",
    "lg": "0 6px 18px rgba(0,0,0,0.4)"
  },
  "font": {
    "sans": "'Archivo', 'Helvetica Neue', system-ui, sans-serif",
    "display": "'Archivo', system-ui, sans-serif",
    "mono": "'IBM Plex Mono', 'Courier New', ui-monospace, monospace"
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
    "standard": "linear"
  },
  "extra": {
    "grid-line": "rgba(234,244,255,0.14)",
    "dim-line": "1px dashed var(--color-text-muted)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

White line-work on a cyanotype-blue ground: everything is drawn, not filled — 1px `--color-primary` (white) strokes for borders, a faint `--grid-line` graph-paper grid behind all content, and `--dim-line` dashed dimension lines with monospace callout labels annotating key measurements, exactly like an engineering drawing.



### Defining traits

- White line-work on cyan/blue ground
- Grid paper, dimension lines, callouts
- Monospace annotations
- Precise, technical, honest

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- White-on-blue line-work relies on thin 1px strokes — verify those strokes still meet the 3:1 non-text contrast minimum against `--color-bg`, especially at smaller component sizes.
- `--grid-line` graph paper must stay very low opacity (≤0.15) behind text-bearing regions or it will visually compete with `--font-mono` annotation labels.
- `--color-text-muted` on `--color-bg` blue needs verification — muted blues-on-blue is an easy contrast failure in this palette.



### Do

- ✅ Draw everything with line-work (borders/strokes) rather than filled shapes wherever possible.
- ✅ Use `--font-mono` consistently for numeric, technical, or annotation text to sell the drafting-callout feel.
- ✅ Keep the grid visible but subordinate — it's a texture cue, not a focal element.

### Don't

- ❌ Fill surfaces with solid color blocks — this style is about outline, not fill.
- ❌ Round any corners — blueprints are drawn with rulers, not compasses (except the pill toggle knob).
- ❌ Let the dashed dimension-line pattern get so dense it competes with real content.

### Don't confuse this with…

*Commonly confused neighbors:* ascii-terminal, isometric.
