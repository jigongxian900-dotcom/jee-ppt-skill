# Comic / Manga

Slug：`comic`｜分类：纹理、材料与渲染｜上游年代：20th c. → present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/comic.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Bold ink outlines, cel shading
- Speech bubbles, action lines, SFX lettering
- Halftone/screentone shading
- Dynamic paneling

- 英文别名：comic book, manga style
- 上游所列来源：Comic-book and manga illustration conventions.
- 上游参考例：Comic-styled marketing; webtoon UIs.（识别线索，不表示已实看或获资产授权）
- 易混风格：[pop-art](pop-art.md)、[halftone](halftone.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#fef9e7",
    "surface": "#ffffff",
    "surface-strong": "#fff6cc",
    "border": "#101010",
    "text": "#101010",
    "text-muted": "#43423f",
    "primary": "#e8272c",
    "accent": "#ffd400",
    "blue": "#1c4fd6",
    "halftone": "rgba(16, 16, 16, 0.14)"
  },
  "radius": {
    "sm": "4px",
    "md": "8px",
    "lg": "14px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "3px 3px 0 var(--color-border)",
    "md": "5px 5px 0 var(--color-border)",
    "lg": "8px 8px 0 var(--color-border)"
  },
  "font": {
    "sans": "'Anton', 'Bangers', 'Arial Black', system-ui, sans-serif",
    "display": "'Bangers', 'Anton', 'Impact', sans-serif",
    "mono": "'Comic Mono', ui-monospace, monospace"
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
    "standard": "cubic-bezier(0.34, 1.56, 0.64, 1)",
    "entrance": "cubic-bezier(0, 0, 0, 1)",
    "exit": "cubic-bezier(0.3, 0, 1, 1)"
  },
  "extra": {
    "ink-outline": "3px solid var(--color-border)",
    "halftone-bg": "radial-gradient(var(--color-halftone) 1.2px, transparent 1.2px)",
    "halftone-size": "7px 7px"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Every surface gets a thick black ink outline plus a hard offset drop-shadow rendered as a flat duplicate shape (`box-shadow: 3px 3px 0 var(--color-border)`, not a blur) so panels read like inked comic frames, and any large flat-color area gets a halftone dot overlay (`radial-gradient` dots at `--halftone-size`) standing in for screentone shading instead of a smooth gradient.



### Defining traits

- Bold ink outlines, cel shading
- Speech bubbles, action lines, SFX lettering
- Halftone/screentone shading
- Dynamic paneling

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Halftone overlays behind text can degrade contrast — keep the dot pattern confined to backgrounds/borders, never directly under body copy, and verify with 当前工程的对应校验.
- Display fonts like Bangers/Anton read poorly at small sizes — reserve them for headings/SFX and use `--font-sans` for body and UI copy.
- The bouncy `--ease-standard` overshoot easing should respect `prefers-reduced-motion: reduce` by falling back to a linear, non-overshooting transition.



### Do

- ✅ Use flat, hard-edged offset shadows — never blurred drop-shadows.
- ✅ Reserve halftone texture for backgrounds and shading, not text.
- ✅ Keep outlines thick and consistent (`--ink-outline`) on every bordered surface.

### Don't

- ❌ Soften the ink outline with anti-aliased blur or gradients.
- ❌ Mix in soft neumorphic/glass shadows — it breaks the flat-ink illusion.
- ❌ Use script/display fonts for dense body text.

### Don't confuse this with…

*Commonly confused neighbors:* pop-art, halftone.
