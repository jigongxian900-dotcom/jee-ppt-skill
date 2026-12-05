# Cyanotype

Slug：`cyanotype`｜分类：纹理、材料与渲染｜上游年代：1842–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/cyanotype.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Prussian-blue monochrome photographic prints
- White silhouettes on deep blue
- Botanical/photogram subjects
- Antique handmade quality

- 英文别名：sun print, blueprint photo
- 上游所列来源：Sir John Herschel's photographic process.
- 上游参考例：Anna Atkins botanical cyanotypes.（识别线索，不表示已实看或获资产授权）
- 易混风格：[blueprint](blueprint.md)、[duotone](duotone.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#0d2c61",
    "surface": "#123a7a",
    "surface-strong": "#17458f",
    "border": "#6f92d1",
    "text": "#eaf1ff",
    "text-muted": "#b6c9ec",
    "primary": "#ffffff",
    "accent": "#a9c4f5",
    "bleed": "rgba(255, 255, 255, 0.10)"
  },
  "radius": {
    "sm": "2px",
    "md": "4px",
    "lg": "6px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 6px rgba(0, 0, 0, 0.30)",
    "md": "0 6px 16px rgba(0, 0, 0, 0.34)",
    "lg": "0 12px 28px rgba(0, 0, 0, 0.38)"
  },
  "font": {
    "sans": "'Cormorant Garamond', 'EB Garamond', Georgia, serif",
    "display": "'Cormorant Garamond', 'Playfair Display', serif",
    "mono": "'Courier Prime', ui-monospace, monospace"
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
    "emulsion-vignette": "radial-gradient(120% 100% at 50% 0%, transparent 55%, rgba(0,0,0,0.28) 100%)",
    "botanical-border": "1px solid rgba(255,255,255,0.35)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

The entire UI lives inside a single Prussian-blue exposure: near-white content (`--color-primary: #ffffff`, `--color-text`) sits as a bleached "silhouette" against deepening blue surfaces (`--color-bg` → `--color-surface` → `--color-surface-strong`), with a soft `--emulsion-vignette` radial darkening toward the bottom edge to mimic uneven paper exposure, and hairline `--botanical-border` frames standing in for the print's paper edge.



### Defining traits

- Prussian-blue monochrome photographic prints
- White silhouettes on deep blue
- Botanical/photogram subjects
- Antique handmade quality

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Stay strictly monochrome-blue; introducing any other hue (even for "error" states) breaks the single-exposure illusion and should instead be signaled via silhouette shape/icon plus a slightly warmer off-white, verified for contrast.
- The `--emulsion-vignette` darkens the lower/edge regions — never place body text or controls in the vignette's darkest zone without re-checking contrast there specifically.
- Serif `--font-sans` (Cormorant Garamond) is a light, high-contrast-stroke face — avoid it below `--text-base` for body copy; use `--font-mono` or increase weight for small UI text.



### Do

- ✅ Keep the entire palette within Prussian-blue-to-white — no secondary hues.
- ✅ Use `--botanical-border` as the universal frame/edge treatment.
- ✅ Reserve pure `--color-primary` white for the most important silhouette/content, not decoration.

### Don't

- ❌ Introduce red/green/yellow status colors — express state via shape, icon, or opacity instead.
- ❌ Flatten out the `--emulsion-vignette` — losing it makes the surface look like a plain blue app, not a print.
- ❌ Use crisp sans-serif display type — it undercuts the antique photographic mood.

### Don't confuse this with…

*Commonly confused neighbors:* blueprint, duotone.
