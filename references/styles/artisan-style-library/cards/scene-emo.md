# Scene / Emo

Slug：`scene-emo`｜分类：亚文化与情绪｜上游年代：2004–2012

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/scene-emo.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Neon + black, hot pink, leopard, checkerboard
- Choppy hair, glittery graphics, hearts/skulls
- Comic-sans-adjacent chaos, sparkles
- Loud, angsty, DIY

- 英文别名：scene aesthetic, emo, 2000s scene
- 上游所列来源：Mid-2000s Myspace youth subculture.
- 上游参考例：Myspace scene profiles; 2000s emo band art.（识别线索，不表示已实看或获资产授权）
- 易混风格：[mcbling](mcbling.md)、[kidcore](kidcore.md)、[webcore](webcore.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#0a0a0c",
    "surface": "#17151c",
    "surface-strong": "#211c29",
    "border": "#ff2fb0",
    "text": "#f5f2fa",
    "text-muted": "#b9aecb",
    "primary": "#ff2fb0",
    "accent": "#ccff00",
    "electric": "#7a2fff"
  },
  "radius": {
    "sm": "2px",
    "md": "10px",
    "lg": "18px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 0 6px rgba(255,47,176,0.45)",
    "md": "0 0 18px rgba(255,47,176,0.5), 0 4px 14px rgba(0,0,0,0.6)",
    "lg": "0 0 32px rgba(255,47,176,0.55), 0 10px 26px rgba(0,0,0,0.7)"
  },
  "font": {
    "sans": "'Comic Sans MS', 'Chalkboard SE', 'Trebuchet MS', sans-serif",
    "display": "'Jokerman', 'Impact', 'Trebuchet MS', sans-serif",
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
    "checkerboard": "repeating-conic-gradient(#1c1822 0% 25%, #0a0a0c 0% 50%) 0 0 / 16px 16px",
    "neon-text-glow": "0 0 8px rgba(255,47,176,0.8), 0 0 18px rgba(255,47,176,0.4)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Neon hot-pink text and borders glowing against near-black (`--shadow: 0 0 18px rgba(255,47,176,0.5)`), layered over a checkerboard background pattern (`--checkerboard`) and set in chaotic display fonts (Jokerman/Impact) — the loud, DIY, "customized Myspace profile" energy where nothing matches on purpose but everything glows.



### Defining traits

- Neon + black, hot pink, leopard, checkerboard
- Choppy hair, glittery graphics, hearts/skulls
- Comic-sans-adjacent chaos, sparkles
- Loud, angsty, DIY

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Comic Sans / Jokerman / Impact display fonts must never carry dense body copy or form instructions — restrict them to headlines and short glowing labels; keep actual body text on a plain, highly legible fallback even if it dilutes the chaos slightly.
- Neon glow text-shadow (`--neon-text-glow`) can reduce legibility at small sizes — verify body-adjacent text still passes 当前工程的对应校验 against `--color-bg` with the glow accounted for, and drop the glow below `--text-base` if it fails.
- The checkerboard pattern must stay at low opacity/contrast behind text-bearing surfaces — never place body text directly over full-strength `--checkerboard`.



### Do

- ✅ Push hot-pink neon glow on every interactive element's focus/hover state — the glow is the primary affordance signal.
- ✅ Use the checkerboard pattern as a background texture at reduced opacity, not as a text backdrop.
- ✅ Mix in `--color-accent` (acid green) and `--color-electric` (violet) sparingly against the pink/black base for that "everything clashes on purpose" chaos.

### Don't

- ❌ Set body paragraphs in Comic Sans or Jokerman — reserve loud fonts for headlines only.
- ❌ Drop the neon glow shadows in favor of flat neutral ones — that erases the entire identity of the style.
- ❌ Place text directly on full-opacity checkerboard — it destroys legibility.

### Don't confuse this with…

*Commonly confused neighbors:* mcbling, kidcore, webcore.
