# Atompunk

Slug：`atompunk`｜分类：复古未来主义｜上游年代：1998–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/atompunk.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Googie curves, boomerangs, starbursts
- Space-race optimism, atoms and rockets
- Teal, orange, chrome, formica
- Populuxe consumer futurism

- 英文别名：atomic age, raygun gothic-adjacent
- 上游所列来源：Retrofuturism of the atomic age (1945–1965).
- 上游参考例：Fallout series UI; The Jetsons; mid-century ads.（识别线索，不表示已实看或获资产授权）
- 易混风格：[googie](googie.md)、[raygun-gothic](raygun-gothic.md)、[space-age](space-age.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f7ecd2",
    "surface": "#ffffff",
    "surface-strong": "#fdd9a5",
    "border": "#1c3f4a",
    "text": "#14262b",
    "text-muted": "#3d5a61",
    "primary": "#e0692b",
    "accent": "#1c8c8c",
    "chrome": "#9fb4b8"
  },
  "radius": {
    "sm": "4px",
    "md": "40px 4px 40px 4px",
    "lg": "60px 8px 60px 8px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 6px rgba(20,38,43,0.2)",
    "md": "0 6px 16px rgba(20,38,43,0.24)",
    "lg": "0 14px 30px rgba(20,38,43,0.28)"
  },
  "font": {
    "sans": "'Century Gothic', 'Futura', 'Poppins', sans-serif",
    "display": "'Trend Sans', 'Bank Gothic', 'Century Gothic', sans-serif",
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
    "standard": "cubic-bezier(0.34, 1.4, 0.64, 1)"
  },
  "extra": {
    "chrome-stripe": "linear-gradient(180deg, #ffffff 0%, var(--color-chrome) 50%, #ffffff 100%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Boomerang-cornered forms: the `--radius-md`/`--radius-lg` values are asymmetric compound radii (`40px 4px 40px 4px`, `60px 8px 60px 8px`) that read as a Googie boomerang, not a plain rounded rect. Pair that shape with a warm cream background, teal/orange contrast pairing, and a `--chrome-stripe` gradient band standing in for polished chrome trim on any "hero" surface.



### Defining traits

- Googie curves, boomerangs, starbursts
- Space-race optimism, atoms and rockets
- Teal, orange, chrome, formica
- Populuxe consumer futurism

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Verify `--color-primary` (orange) and `--color-accent` (teal) text/background pairs individually — mid-saturation atomic-age colors can sit right at the AA boundary on the cream `--color-bg`.
- The asymmetric boomerang radius can clip focus-ring corners oddly — use `outline` with `outline-offset` rather than relying on `border-radius` to contain the ring.
- The bouncy `--ease-standard` overshoot must respect `prefers-reduced-motion` — swap to a linear, no-overshoot transition when set.



### Do

- ✅ Use the boomerang compound radius on hero surfaces (cards, buttons, hero panels).
- ✅ Keep the base palette cream/white with teal+orange as the only saturated accents.
- ✅ Let interactive elements overshoot slightly on entrance — it reads as "populuxe" bounce.

### Don't

- ❌ Round every corner uniformly — the asymmetric boomerang shape is the signature, not a generic rounded rect.
- ❌ Introduce neon or dystopian dark palettes — atompunk is bright, optimistic, consumer-facing.
- ❌ Skip the chrome-stripe accent — flat color fields read as generic mid-century, not Googie/atomic.

### Don't confuse this with…

*Commonly confused neighbors:* googie, raygun-gothic, space-age.

vs googie: googie is the architectural source style (upswept roofs, neon signage) atompunk borrows from; atompunk is broader pop-consumer atomic-age media styling. vs raygun-gothic: raygun-gothic skews toward pulp sci-fi rocket/raygun imagery on dark space-blue; atompunk stays light, cream, and domestic/consumer. vs space-age: space-age (1957–72) is later, whiter, more minimal/pod-like; atompunk is earlier, warmer, and more Googie-curved.
