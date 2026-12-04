# Acubi

Slug：`acubi`｜分类：亚文化与情绪｜上游年代：2022–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/acubi.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Cool-toned grey, silver, black, white
- Minimal cyber-Y2K, low-rise sleek
- Metallic + muted, clean lines
- Edgy, futuristic, understated

- 英文别名：Y2K minimal, cyber-y2k fashion
- 上游所列来源：Korean-origin sleek minimal-Y2K fashion aesthetic.
- 上游参考例：Acubi TikTok/Korean fashion.（识别线索，不表示已实看或获资产授权）
- 易混风格：[y2k-futurism](y2k-futurism.md)、[chromecore](chromecore.md)、[minimalism](minimalism.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#121316",
    "surface": "#1c1e22",
    "surface-strong": "#26282d",
    "border": "#35383f",
    "text": "#f2f3f5",
    "text-muted": "#a7abb3",
    "primary": "#c7ccd4",
    "accent": "#7dd3fc"
  },
  "radius": {
    "sm": "2px",
    "md": "4px",
    "lg": "8px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 3px rgba(0,0,0,0.4)",
    "md": "0 6px 20px rgba(0,0,0,0.5)",
    "lg": "0 16px 40px rgba(0,0,0,0.55)"
  },
  "font": {
    "sans": "'Helvetica Neue', 'Pretendard', system-ui, sans-serif",
    "display": "'Helvetica Neue', 'Pretendard', sans-serif",
    "mono": "'IBM Plex Mono', ui-monospace, monospace"
  },
  "text": {
    "xs": "0.75rem",
    "sm": "0.85rem",
    "base": "0.95rem",
    "lg": "1.1rem",
    "xl": "1.3rem",
    "2xl": "1.7rem",
    "3xl": "2.2rem",
    "4xl": "2.9rem",
    "5xl": "3.8rem"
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
    "metal-gradient": "linear-gradient(135deg, #7d828c 0%, #dde1e6 22%, #6b6f78 48%, #c7ccd4 74%, #7d828c 100%)",
    "hairline": "1px solid var(--color-border)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

The brushed-metal sheen: primary surfaces catch a directional `--metal-gradient` — a five-stop diagonal sweep from graphite to silver and back — like light raking across a metal buckle or bag hardware, applied only to the elements that should read as "the object," while everything else stays flat charcoal. A single hairline (`--hairline`) traces edges instead of a visible border, and text sizes run slightly compressed (0.95rem base) for that low-rise, tightly-cut silhouette. Cool cyan (`--color-accent`) is the only color note against an otherwise monochrome grey-on-black system.



### Defining traits

- Cool-toned grey, silver, black, white
- Minimal cyber-Y2K, low-rise sleek
- Metallic + muted, clean lines
- Edgy, futuristic, understated

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Text placed on top of `var(--metal-gradient)` shifts contrast across its width — verify the darkest stop (#6b6f78) against your text color with 当前工程的对应校验, not just the average.
- `--color-text-muted` (#a7abb3) at the compressed `--text-sm`/`--text-base` sizes on `--color-bg` needs an explicit AA check — small type plus muted grey is a common failure combo.
- Hairline-only borders on inputs need a stronger focus treatment than a color swap alone; add a 2px `--color-accent` outline so keyboard focus is unambiguous against the near-monochrome palette.



### Do

- ✅ Reserve `var(--metal-gradient)` for the one or two elements that should read as "the hardware" — overuse flattens its effect.
- ✅ Keep the palette cool and desaturated; `--color-accent` (icy cyan) is the only color permitted.
- ✅ Use hairlines consistently instead of visible borders for a low-rise, seamless silhouette.

### Don't

- ❌ Warm up the palette — any amber/orange undertone breaks the cool cyber-Y2K read.
- ❌ Apply the metal gradient to body text or large background fields — it's a hardware accent, not a wallpaper.
- ❌ Round corners past `--radius-lg` — this style stays tight and structured, not soft.

### Don't confuse this with…

*Commonly confused neighbors:* y2k-futurism, chromecore, minimalism.
