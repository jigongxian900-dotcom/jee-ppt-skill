# VHS / Analog Video

Slug：`vhs`｜分类：纹理、材料与渲染｜上游年代：Evokes 1980s–90s

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/vhs.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Tracking distortion, tape warble, timestamp overlay
- Chromatic bleed, soft blur, grain
- Date/REC HUD, interlacing
- Warm nostalgic degradation

- 英文别名：retro video, tracking lines, camcorder
- 上游所列来源：Nostalgia for analog videotape artifacts.
- 上游参考例：80s home-video aesthetic; music videos; horror pastiche.（识别线索，不表示已实看或获资产授权）
- 易混风格：[crt](crt.md)、[glitch-art](glitch-art.md)、[vaporwave](vaporwave.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#0a0a0f",
    "surface": "#16161f",
    "surface-strong": "#1e1e2a",
    "border": "#3a3a4a",
    "text": "#f0ece0",
    "text-muted": "#a3a0ae",
    "primary": "#ff3b5c",
    "accent": "#2de2e6",
    "tape-yellow": "#f5c518"
  },
  "radius": {
    "sm": "2px",
    "md": "4px",
    "lg": "6px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 6px rgba(0, 0, 0, 0.5)",
    "md": "0 6px 18px rgba(0, 0, 0, 0.55)",
    "lg": "0 12px 32px rgba(0, 0, 0, 0.6)"
  },
  "font": {
    "sans": "'Helvetica Neue', Arial, sans-serif",
    "display": "'VCR OSD Mono', 'Courier New', monospace",
    "mono": "'VCR OSD Mono', 'Courier New', ui-monospace, monospace"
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
    "standard": "steps(6, end)",
    "chroma-shadow": "-1.5px 0 var(--color-accent), 1.5px 0 var(--color-primary)",
    "scanlines": "repeating-linear-gradient(0deg, rgba(255,255,255,0.05) 0px, rgba(255,255,255,0.05) 1px, transparent 1px, transparent 3px)",
    "tape-grain": "radial-gradient(ellipse at 50% 0%, rgba(255,255,255,0.06), transparent 70%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Simulated tape degradation layered over every surface: a `--chroma-shadow` red/cyan fringe offset on display type (mimicking chromatic bleed), `--scanlines` repeating-linear-gradient overlaying the whole viewport, and stepped `steps(6, end)` easing so motion feels like a tracking-glitchy tape deck rather than smooth digital animation. A REC/timestamp HUD chip in `--font-display` VCR-OSD monospace completes the camcorder illusion.



### Defining traits

- Tracking distortion, tape warble, timestamp overlay
- Chromatic bleed, soft blur, grain
- Date/REC HUD, interlacing
- Warm nostalgic degradation

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- `--chroma-shadow` fringing must never be applied to body text — reserve it for short display labels/headlines where a 1-2px offset doesn't blur legibility.
- `--scanlines` and `--tape-grain` overlays must stay under ~8% opacity over any text-bearing surface, or be excluded from the text container entirely via a clipped inner layer.
- Wrap all glitch/`steps()` motion and flicker effects in `prefers-reduced-motion` checks — VHS-style stutter animation is a common vestibular trigger.



### Do

- ✅ Reserve `--chroma-shadow` for short display type, never paragraph text.
- ✅ Keep `--scanlines`/`--tape-grain` as thin, low-opacity overlays layered above solid content, not the primary surface.
- ✅ Use `steps()` easing intentionally for glitch beats, and normal easing for anything a user needs to track precisely (like scroll position).

### Don't

- ❌ Apply chromatic fringe to long-form body copy.
- ❌ Let grain/scanline overlays push effective contrast below 4.5:1.
- ❌ Autoplay flicker/glitch loops without a reduced-motion fallback.

### Don't confuse this with…

*Commonly confused neighbors:* crt, glitch-art, vaporwave.
