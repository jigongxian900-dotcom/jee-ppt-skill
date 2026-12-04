# Deconstructivism (Graphic)

Slug：`deconstructivism`｜分类：粗野主义与反设计｜上游年代：1980s–1990s

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/deconstructivism.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Fragmented, layered, exploded typography
- Rejection of the grid; ambiguous reading paths
- Overlap, rotation, and collision of elements
- Theory-driven, questions legibility

- 英文别名：deconstruction, fragmented type
- 上游所列来源：Cranbrook Academy; influenced by Derrida; Katherine McCoy, Edward Fella.
- 上游参考例：Cranbrook design work; Emigre magazine.（识别线索，不表示已实看或获资产授权）
- 易混风格：[swiss-punk](swiss-punk.md)、[grunge](grunge.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f0efe9",
    "surface": "#ffffff",
    "surface-strong": "#e6e3d8",
    "border": "#16151a",
    "text": "#16151a",
    "text-muted": "#4a4854",
    "primary": "#ff2d1f",
    "accent": "#1c3fff"
  },
  "radius": {
    "sm": "0px",
    "md": "0px",
    "lg": "0px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "3px 3px 0 var(--color-border)",
    "md": "6px 6px 0 var(--color-border)",
    "lg": "10px 10px 0 var(--color-border)"
  },
  "font": {
    "sans": "'Franklin Gothic', 'Helvetica Neue', system-ui, sans-serif",
    "display": "'Univers', 'Franklin Gothic', system-ui, sans-serif",
    "mono": "'OCR A Std', ui-monospace, monospace"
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
    "tilt-a": "-1.4deg",
    "tilt-b": "1.1deg",
    "collide-offset": "-8px"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Fragment type and layout across multiple overlapping, independently-rotated layers (`--extra-tilt-a/b`, `--extra-collide-offset`) so the reading path becomes ambiguous by design; hard offset shadows (`--shadow-sm/md/lg`) give each fragment a distinct depth plane, implying elements were exploded apart from a single original grid.



### Defining traits

- Fragmented, layered, exploded typography
- Rejection of the grid; ambiguous reading paths
- Overlap, rotation, and collision of elements
- Theory-driven, questions legibility

### Accessibility corrections (required)

- Fragmentation and rotation must never touch the actual DOM reading order — keep markup semantic and linear even when the visual layer is exploded, so assistive tech gets a normal document.
- Overlapping/rotated text fragments risk illegibility — reserve them for display headlines only; body copy, labels, and error messages must render fully upright and unbroken.
- Ghost/duplicate offset copies of text (`--collide-offset`) must be `aria-hidden` decorative duplicates, never the only copy of real content.



### Do

- ✅ Keep the underlying document structure and reading order fully linear and accessible.
- ✅ Vary tilt/offset per element so the "exploded from one grid" illusion feels intentional, not random.
- ✅ Use ghost/ ­duplicate type sparingly, and mark it `aria-hidden`.

### Don't

- ❌ Fragment or rotate the only copy of essential content (labels, errors, CTAs).
- ❌ Let overlapping fragments cover interactive hit targets — clickable regions must stay usable.
- ❌ Apply this style to data-dense screens where reading order actually matters moment to moment.

### Don't confuse this with…

*Commonly confused neighbors:* swiss-punk, grunge.
