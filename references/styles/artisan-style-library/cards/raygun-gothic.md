# Raygun Gothic

Slug：`raygun-gothic`｜分类：复古未来主义｜上游年代：1930s–1960s (revived)

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/raygun-gothic.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Sleek rockets, ray guns, chrome fins
- Streamlined optimistic space age
- Bold geometric sans + starbursts
- 1950s 'World of Tomorrow' futurism

- 英文别名：retro sci-fi, googie sci-fi
- 上游所列来源：Term popularized by William Gibson; pulp sci-fi + Googie.
- 上游参考例：The Jetsons; Forbidden Planet; Tomorrowland.（识别线索，不表示已实看或获资产授权）
- 易混风格：[atompunk](atompunk.md)、[googie](googie.md)、[space-age](space-age.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#0b1e3d",
    "surface": "#12315e",
    "surface-strong": "#1a4180",
    "border": "#8fb4e6",
    "text": "#f2f6ff",
    "text-muted": "#aac2e8",
    "primary": "#ff5a36",
    "accent": "#2ee6d0",
    "chrome": "#c9d6e8"
  },
  "radius": {
    "sm": "4px",
    "md": "12px",
    "lg": "999px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 6px rgba(0,0,0,0.3)",
    "md": "0 6px 18px rgba(0,0,0,0.4)",
    "lg": "0 14px 36px rgba(0,0,0,0.5)"
  },
  "font": {
    "sans": "'Century Gothic', 'Futura', 'Poppins', sans-serif",
    "display": "'Broadway', 'Futura', 'Arial Black', sans-serif",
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
    "standard": "cubic-bezier(0.34, 1.56, 0.64, 1)"
  },
  "extra": {
    "chrome-gradient": "linear-gradient(135deg, #eef3ff 0%, #9fb6d8 45%, #4a6a9c 55%, #eef3ff 100%)",
    "starburst": "repeating-conic-gradient(from 0deg, rgba(46,230,208,0.10) 0deg 8deg, transparent 8deg 20deg)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Chrome-and-neon "World of Tomorrow" optimism: a diagonal `--chrome-gradient` (silver-to-blue metallic band) applied to any element meant to feel machined, punched through by a `--starburst` conic pattern behind hero content, all set against a deep midnight-blue `--color-bg`. Corners either stay sharp (`--radius-sm`) for panels or go full pill (`--radius-lg`) for rocket-nose buttons — nothing in between.



### Defining traits

- Sleek rockets, ray guns, chrome fins
- Streamlined optimistic space age
- Bold geometric sans + starbursts
- 1950s "World of Tomorrow" futurism

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- `--chrome-gradient` text-on-chrome combinations often fail contrast — never place body text directly on the gradient; use it for chrome/borders only, keep text on `--color-surface` or `--color-bg`.
- `--starburst` behind text must stay below ~12% opacity or be masked away from the text block entirely.
- Respect `prefers-reduced-motion` for the rotating starburst loading indicator — swap to a static chrome bar.



### Do

- ✅ Reserve `--chrome-gradient` for borders, buttons, and chrome — not text backgrounds.
- ✅ Use `--starburst` as a subtle background accent, always masked away from legible text.
- ✅ Keep the pill/sharp corner contrast deliberate — don't blend to a uniform medium radius.

### Don't

- ❌ Put body copy directly over the chrome gradient.
- ❌ Use full-opacity starburst patterns behind dense text.
- ❌ Mix in cool modern sans fonts that break the Googie-era display type feel.

### Don't confuse this with…

*Commonly confused neighbors:* atompunk, googie, space-age.
