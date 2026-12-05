# Daguerreotype

Slug：`daguerreotype`｜分类：历史平面设计｜上游年代：1839–1860s

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/daguerreotype.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Silvery monochrome tonal range with warm sepia-silver undertone
- Soft vignette falloff darkening toward the edges
- Oval or gilt-edge framing motifs around portraits and cards
- Quiet, formal stillness — no grain, scratches, or VHS/CRT artifacts

- 英文别名：daguerrean portrait style, early photographic plate, tintype-adjacent
- 上游所列来源：Earliest commercially viable photographic process, invented by Louis Daguerre; formal studio portraiture in silver-plated copper.
- 上游参考例：Southworth & Hawes studio portraits; early 1840s American daguerreotype cases.（识别线索，不表示已实看或获资产授权）
- 易混风格：`vhs-glitch`（上游别名，先在目录消歧）、`vintage-print`（上游别名，先在目录消歧）、[grunge](grunge.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#d9d2c4",
    "surface": "#eae5da",
    "surface-2": "#c9c0ac",
    "text": "#2b2621",
    "text-muted": "#5c5347",
    "primary": "#4a4238",
    "accent": "#8a6d3a",
    "silver": "#b8b2a0",
    "sepia": "#6b5a3f"
  },
  "radius": {
    "sm": "4px",
    "md": "10px",
    "lg": "40px",
    "pill": "999px"
  },
  "shadow": {
    "shadow-vignette": "inset 0 0 60px rgba(20,16,10,0.45)",
    "shadow-plate": "0 6px 20px rgba(20,16,10,0.30)"
  },
  "blur": {
    "soft-focus": "6px"
  },
  "font": {
    "sans": "'Cormorant', 'EB Garamond', serif",
    "display": "'Playfair Display', 'Cormorant', serif",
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
    "standard": "cubic-bezier(0.4, 0.0, 0.2, 1)"
  },
  "extra": {
    "vignette-gradient": "radial-gradient(ellipse at center, transparent 40%, rgba(20,16,10,0.55) 100%)",
    "gilt-edge": "0 0 0 3px #8a6d3a, 0 0 0 5px #d9d2c4"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A silvery, warm-neutral tonal range — never pure black-and-white, always leaning slightly sepia-silver — sits inside a soft radial vignette that darkens gently toward the edges, as if lit by a single studio window. Portraits and cards are held inside an oval or gilt-edge frame motif, and every surface stays formally still: no motion blur, no scratches, no film grain — this is composed stillness, the opposite of a distressed VHS or CRT texture.



### Defining traits

- Silvery monochrome tonal range with warm sepia-silver undertone
- Soft vignette falloff darkening toward the edges
- Oval or gilt-edge framing motifs around portraits and cards
- Quiet, formal stillness — no grain, scratches, or VHS/CRT artifacts

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- `--color-text` (#2b2621, near-black warm umber) on `--color-bg` (#d9d2c4, warm silver) — verify with 当前工程的对应校验; passes AA cleanly (well above 7:1).
- The vignette gradient must never sit directly under body text at full strength — reserve it for card/frame edges and image-like surfaces, not text containers.
- `--blur-soft-focus` is for decorative edge treatment only (e.g. a photo-plate corner); never apply it to interactive controls or text.
- Keep focus rings a solid, visible accent (gilt or dark umber) with real offset — the low-contrast, quiet palette makes a crisp focus ring especially necessary.



### Do

- ✅ Keep the palette a narrow silver-to-sepia range — no saturated hues at all.
- ✅ Use the vignette and gilt-edge frame together to suggest a studio portrait plate, especially on cards and modals.
- ✅ Let transitions stay slow, quiet, and still — this style is composed calm, not kinetic energy.

### Don't

- ❌ Add scratches, dust, static, or scanline texture — that's VHS-glitch/grunge territory, not this formal studio look.
- ❌ Use saturated color accents — daguerreotype is a monochrome-plus-gilt palette only.
- ❌ Animate with bounce, glow pulses, or fast easing — stillness is the point.

### Don't confuse this with…

*Commonly confused neighbors:* vhs-glitch, vintage-print, grunge.
