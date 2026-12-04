# Lunarpunk

Slug：`lunarpunk`｜分类：复古未来主义｜上游年代：2020s–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/lunarpunk.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Moonlit bioluminescence over deep indigo/black
- Dark botanical and celestial motifs (moths, moonflowers, star charts)
- Appropriate-tech-at-night: solar batteries, glow-lanterns, quiet machinery
- Soft glowing edges instead of hard neon; mystical over corporate

- 英文别名：night solarpunk, moonpunk, dark solarpunk
- 上游所列来源：Emerged online ~2020s as the nocturnal, mystical counterpart to solarpunk within eco-futurist communities.
- 上游参考例：Lunarpunk art communities on Tumblr/DeviantArt; 'nocturnal eco-futurism' zine covers.（识别线索，不表示已实看或获资产授权）
- 易混风格：[solarpunk](solarpunk.md)、[cyberpunk](cyberpunk.md)、[dreampunk](dreampunk.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#0a0e1a",
    "surface": "#12182b",
    "surface-2": "#1a2340",
    "text": "#e8ecf7",
    "text-muted": "#9aa4c4",
    "primary": "#2dd4bf",
    "accent": "#a78bfa",
    "moonsilver": "#c7d2e0",
    "nightbloom": "#5b4b8a"
  },
  "radius": {
    "sm": "8px",
    "md": "16px",
    "lg": "28px",
    "pill": "999px"
  },
  "shadow": {
    "glow-teal": "0 0 24px rgba(45,212,191,0.35), 0 8px 24px rgba(0,0,0,0.4)",
    "glow-violet": "0 0 20px rgba(167,139,250,0.30), 0 8px 20px rgba(0,0,0,0.4)"
  },
  "blur": {
    "soft": "18px"
  },
  "font": {
    "sans": "'Spectral', 'Cormorant Garamond', system-ui, serif",
    "display": "'Cormorant Garamond', 'Spectral', serif",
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
    "standard": "cubic-bezier(0.22, 0.61, 0.36, 1)"
  },
  "extra": {
    "moonlight-gradient": "radial-gradient(circle at 80% 0%, rgba(199,210,224,0.18), transparent 45%)",
    "bioluminescent-veil": "linear-gradient(180deg, rgba(45,212,191,0.08), rgba(167,139,250,0.08))"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Where solarpunk paints appropriate-tech in noon sunlight, lunarpunk paints it at night: deep indigo-to-black grounds lit only by soft bioluminescent glow — teal and violet halos with feathered, blurred edges (never a hard neon stroke) — wrapped around dark botanical silhouettes (moth wings, moonflowers, fern fronds) and celestial motifs (star charts, phases of the moon).



### Defining traits

- Moonlit bioluminescence over deep indigo/black
- Dark botanical and celestial motifs (moths, moonflowers, star charts)
- Appropriate-tech-at-night: solar batteries, glow-lanterns, quiet machinery
- Soft glowing edges instead of hard neon; mystical over corporate

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Verify white/light text against the deep indigo-black background with 当前工程的对应校验 — it passes easily, but glow shadows must never substitute for text contrast.
- Glow-on-glow (e.g. violet text on a violet-glow surface) can wash out; keep body text on the flat `--color-text` value, reserve glow for decoration.
- Pulsing/breathing glow animations must respect `prefers-reduced-motion` — fall back to a static glow.
- Keep focus rings solid (moonsilver or teal) and offset; the ambient glow is not a substitute for a visible focus indicator.



### Do

- ✅ Keep the palette nocturnal: indigo/black grounds, never a bright daylight background.
- ✅ Feather every glow (blur, radial gradient) — no hard neon edges.
- ✅ Reserve the violet accent for rare, special moments (it reads as more mystical the less it's used).

### Don't

- ❌ Reuse cyberpunk's hard neon-on-black — lunarpunk glow is soft and diffuse, not a scanline glare.
- ❌ Let bioluminescent glow shadows carry text contrast — text must stand on its own against the flat background.
- ❌ Add daylight elements (sun, warm gold) — that's solarpunk's territory, not lunarpunk's.

### Don't confuse this with…

*Commonly confused neighbors:* solarpunk, cyberpunk, dreampunk.
