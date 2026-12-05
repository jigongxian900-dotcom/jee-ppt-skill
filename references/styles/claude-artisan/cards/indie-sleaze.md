# Indie Sleaze

Slug：`indie-sleaze`｜分类：亚文化与情绪｜上游年代：2006–2012 (revived 2021)

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/indie-sleaze.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Harsh on-camera flash photography
- Grainy, messy, American Apparel era
- Neon-on-black party grit
- Ironic, hedonistic, lo-fi

- 英文别名：hipster 2008, blog-house
- 上游所列来源：Late-2000s hipster party aesthetic.
- 上游参考例：Cobrasnake party photos; blog-house era.（识别线索，不表示已实看或获资产授权）
- 易混风格：[vhs](vhs.md)、[grunge](grunge.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#0c0c0c",
    "surface": "#161616",
    "surface-strong": "#1f1f1f",
    "border": "#3a3a3a",
    "text": "#f5f5f2",
    "text-muted": "#b8b3ad",
    "primary": "#ff2d9c",
    "accent": "#ccff00",
    "flash": "#ffffff"
  },
  "radius": {
    "sm": "1px",
    "md": "2px",
    "lg": "3px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 0 0 1px rgba(255,255,255,0.08), 0 2px 10px rgba(0,0,0,0.6)",
    "md": "0 0 24px rgba(255,255,255,0.14), 0 8px 24px rgba(0,0,0,0.7)",
    "lg": "0 0 40px rgba(255,255,255,0.18), 0 16px 40px rgba(0,0,0,0.75)"
  },
  "font": {
    "sans": "'Helvetica Neue', Arial, sans-serif",
    "display": "'Impact', 'Arial Black', sans-serif",
    "mono": "'Courier New', ui-monospace, monospace"
  },
  "text": {
    "xs": "0.75rem",
    "sm": "0.875rem",
    "base": "1rem",
    "lg": "1.125rem",
    "xl": "1.375rem",
    "2xl": "1.85rem",
    "3xl": "2.5rem",
    "4xl": "3.4rem",
    "5xl": "4.6rem"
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
    "standard": "cubic-bezier(0.3, 0, 0.4, 1)",
    "flash-grain": "url(\"data:image/svg+xml",
    "collage-tilt": "rotate(-1.5deg)",
    "collage-tilt-alt": "rotate(1deg)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A harsh on-camera flash look: pure-white "flash" highlights (`--color-flash: #ffffff`) blown out against near-black surfaces, everything slightly tilted (`--collage-tilt: rotate(-1.5deg)`) like a scanned party photo dropped into a collage, with almost no border-radius so nothing feels designed — it feels dumped.



### Defining traits

- Harsh on-camera flash photography
- Grainy, messy, American Apparel era
- Neon-on-black party grit
- Ironic, hedonistic, lo-fi

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Flash-strobe effects (rapid white flicker on loading/hover) are a photosensitivity risk — gate them fully behind `prefers-reduced-motion: reduce` and cap flash frequency well under 3 flashes/second even when motion is allowed.
- `--collage-tilt` rotation must never be applied to primary reading content (paragraphs, forms, tables) — restrict to card/modal container framing only, and keep the tilt small enough (≤2deg) that clickable targets stay easy to hit.
- Verify `--color-text-muted` (warm gray) against the near-black `--color-bg` with 当前工程的对应校验 — grainy dark palettes often look fine visually but sit right at the contrast floor.



### Do

- ✅ Keep radii near zero across the board — any roundness makes it look too polished/modern.
- ✅ Reserve `--collage-tilt` for card/photo-like containers, applied inconsistently (not all the same angle) to feel unplanned.
- ✅ Use pure white flash highlights sparingly as accents on hover/active states, not as a base fill.

### Don't

- ❌ Round corners or add soft pastel shadows — this style is deliberately harsh, not cute.
- ❌ Apply strobe/flash animation without a reduced-motion gate.
- ❌ Tilt body text or form fields — tilt is a container-level flourish only.

### Don't confuse this with…

*Commonly confused neighbors:* vhs, grunge.
