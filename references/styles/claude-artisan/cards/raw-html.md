# Raw / Default HTML

Slug：`raw-html`｜分类：粗野主义与反设计｜上游年代：1991–present (revival 2016+)

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/raw-html.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Times New Roman, default blue/purple links
- No CSS or minimal CSS
- Single-column, top-to-bottom flow
- Radical performance and honesty

- 英文别名：unstyled web, default styles, HTML brutalism
- 上游所列来源：The literal default browser stylesheet; revived as an aesthetic statement.
- 上游参考例：motherfuckingwebsite.com; bettermotherfuckingwebsite.com.（识别线索，不表示已实看或获资产授权）
- 易混风格：[brutalism](brutalism.md)、[minimalism](minimalism.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#ffffff",
    "surface": "#ffffff",
    "surface-strong": "#eeeeee",
    "border": "#000000",
    "text": "#000000",
    "text-muted": "#444444",
    "primary": "#0000ee",
    "accent": "#551a8b",
    "visited": "#551a8b"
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
    "sans": "Arial, Helvetica, sans-serif",
    "display": "'Times New Roman', Times, serif",
    "mono": "'Courier New', monospace"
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
    "bevel-outset": "2px outset #c0c0c0",
    "bevel-inset": "2px inset #c0c0c0"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Ship the browser's user-agent stylesheet, on purpose: Times New Roman body copy, unstyled blue/purple links (`--color-primary`/`--color-visited`), no border-radius, no shadow, single-column flow. Any "component" that exists is built from literal form-control bevels (`--extra-bevel-outset/inset`) rather than custom CSS — restraint itself is the signature move.



### Defining traits

- Times New Roman, default blue/purple links
- No CSS or minimal CSS
- Single-column, top-to-bottom flow
- Radical performance and honesty

### Accessibility corrections (required)

- This style is accidentally one of the most accessible by default (native controls, native focus rings, native semantics) — the main risk is a builder "improving" it and breaking that; explicitly forbid removing `outline` or native focus styles.
- Verify default link blue (`--color-primary` #0000ee) on `--color-bg` white still passes contrast in whatever browser/OS default is targeted — most do, but confirm with 当前工程的对应校验 if the palette is ever adjusted.
- Keep line-length reasonable (~70–80 characters) via a max-width wrapper — raw HTML with no CSS at all can stretch to full viewport width on wide screens, hurting readability.



### Do

- ✅ Let native browser defaults do the work — resist adding custom component CSS.
- ✅ Use semantic HTML elements (`<button>`, `<dialog>`, `<table border>`) exactly as designed.
- ✅ Cap body text measure with a simple max-width container for readability.

### Don't

- ❌ Add border-radius, box-shadow, or custom fonts anywhere — that breaks the premise entirely.
- ❌ Restyle native controls (checkboxes, buttons, `<dialog>`) with custom CSS.
- ❌ Remove or override the browser's native focus outline.

### Don't confuse this with…

*Commonly confused neighbors:* brutalism, minimalism.
