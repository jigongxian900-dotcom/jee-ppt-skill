# Lo-fi Wireframe

Slug：`wireframe-lofi`｜分类：纹理、材料与渲染｜上游年代：2015–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/wireframe-lofi.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Grey boxes, placeholder lines, X'd images
- Hand-drawn or Balsamiq sketch strokes
- Deliberately unfinished honesty
- Neutral, structural, playful

- 英文别名：wireframe aesthetic, sketch UI, lo-fi mockup
- 上游所列来源：Wireframe/mockup look used as a finished style.
- 上游参考例：Balsamiq mockups; 'in progress' brand sites.（识别线索，不表示已实看或获资产授权）
- 易混风格：[hand-drawn](hand-drawn.md)、[blueprint](blueprint.md)、[brutalism](brutalism.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#fafafa",
    "surface": "#ffffff",
    "surface-strong": "#f0f0f0",
    "border": "#9a9a9a",
    "text": "#333333",
    "text-muted": "#7a7a7a",
    "primary": "#6b6b6b",
    "accent": "#ff5a36",
    "placeholder": "#cfcfcf"
  },
  "radius": {
    "sm": "2px",
    "md": "3px",
    "lg": "4px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "none",
    "md": "none",
    "lg": "none"
  },
  "font": {
    "sans": "'Helvetica Neue', Arial, sans-serif",
    "display": "'Helvetica Neue', Arial, sans-serif",
    "mono": "'Courier New', ui-monospace, monospace"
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
    "standard": "ease"
  },
  "extra": {
    "dashed-outline": "1.5px dashed var(--color-border)",
    "sketch-jitter": "rotate(-0.2deg)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Every surface is a dashed-outline (`--dashed-outline: 1.5px dashed var(--color-border)`) grey box with zero shadow, and image/media slots render as literal `--color-placeholder` X'd rectangles. A slight sketch jitter (`--sketch-jitter: rotate(-0.2deg)`) on alternating elements keeps it from looking like a broken production site — it must look deliberately, charmingly unfinished.



### Defining traits

- Grey boxes, placeholder lines, X'd images
- Hand-drawn or Balsamiq sketch strokes
- Deliberately unfinished honesty
- Neutral, structural, playful

### Accessibility corrections (required)

- Dashed borders alone are a weak focus signal — add a solid `--color-accent` outline plus background shift on `:focus-visible` so keyboard nav is unambiguous.
- `--color-text-muted` (#7a7a7a) on `--color-bg` (#fafafa) is borderline for small text; check with 当前工程的对应校验 and darken if needed for body copy.
- The "unfinished" aesthetic must not be used as an excuse to skip real alt text or ARIA labels on placeholder/X'd image blocks — label them as if they were finished.



### Do

- ✅ Use literal text labels for placeholder content ("[image]", "Row 1") — the honesty is the joke.
- ✅ Keep the palette to greys plus one `--color-accent` flag color for calls-to-action or annotations.
- ✅ Apply `--sketch-jitter` sparingly, only on a few elements, to suggest hand-sketching without looking broken.

### Don't

- ❌ Don't add real shadows or gradients — `--shadow-*` tokens are intentionally `none`.
- ❌ Don't over-polish icons or imagery; anything that looks "finished" breaks the wireframe conceit.
- ❌ Don't apply the sketch jitter to every element — it should read as occasional hand-drawn imperfection, not a shaky page.

### Don't confuse this with…

*Commonly confused neighbors:* hand-drawn, blueprint, brutalism.
