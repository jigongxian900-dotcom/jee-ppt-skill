# Weirdcore

Slug：`weirdcore`｜分类：亚文化与情绪｜上游年代：2020–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/weirdcore.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Low-quality nostalgic photos, distorted
- Deliberately 'off', eerie, uncanny
- Text overlays, arrows, dream-logic
- Nostalgic dread

- 英文别名：strangecore
- 上游所列来源：Unsettling amateur-photo internet aesthetic.
- 上游参考例：Weirdcore image boards.（识别线索，不表示已实看或获资产授权）
- 易混风格：[dreamcore](dreamcore.md)、[liminal-spaces](liminal-spaces.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#d8d3c4",
    "surface": "#eae5d6",
    "surface-strong": "#f4f0e4",
    "border": "#6b6558",
    "text": "#201f1a",
    "text-muted": "#55523f",
    "primary": "#c23b3b",
    "accent": "#3b6fc2",
    "sickly": "#a8b23f"
  },
  "radius": {
    "sm": "2px",
    "md": "2px",
    "lg": "2px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 0 rgba(0,0,0,0.3)",
    "md": "0 3px 0 rgba(0,0,0,0.3)",
    "lg": "0 6px 10px rgba(0,0,0,0.35)"
  },
  "font": {
    "sans": "'Times New Roman', 'Georgia', serif",
    "display": "'Impact', 'Arial Narrow', sans-serif",
    "mono": "'Courier New', monospace"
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
    "standard": "cubic-bezier(0.6, 0, 0.4, 1)"
  },
  "extra": {
    "grain-filter": "contrast(1.05) saturate(0.75) brightness(0.98)",
    "tilt-off": "rotate(-0.6deg)",
    "arrow-overlay": "\"→\""
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Faded disposable-camera photograph energy: a desaturated `--grain-filter` (`contrast(1.05) saturate(0.75) brightness(0.98)`) applied over every image/surface, a slight `--tilt-off` rotation on cards as if scanned crookedly, and a red Impact-font `--arrow-overlay` ("→") pointing at things that shouldn't need pointing at. Sickly yellow-green (`--color-sickly`) appears as an accidental accent, never intentional decoration.



### Defining traits

- Low-quality nostalgic photos, distorted
- Deliberately 'off', eerie, uncanny
- Text overlays, arrows, dream-logic
- Nostalgic dread

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- The faded, desaturated `--grain-filter` palette can push real content below contrast minimums — verify `--color-text` on `--color-bg`/`--color-surface` with 当前工程的对应校验 and never apply the grain filter to text layers themselves, only to photo/decorative layers.
- Jittery/misaligned layouts and abrupt (non-eased) transitions must respect `prefers-reduced-motion` — provide a calm, aligned fallback state.
- Keep the "off" feeling cosmetic: never rely on the deliberately awkward tilt/jitter for anything a screen reader or keyboard user needs to parse structurally.



### Do

- ✅ Apply the grain filter and slight tilt consistently across photo/card surfaces so the unease feels systemic, not random.
- ✅ Use the red arrow/Impact-caption motif sparingly — one or two per view, like a found-photo annotation.
- ✅ Keep real UI structure (nav, forms) plain and almost boringly normal — the wrongness should live in the imagery, not break usability.

### Don't

- ❌ Push the tilt/jitter far enough to disorient or nauseate — this is "slightly off," not glitch-art chaos.
- ❌ Apply the grain/desaturation filter to text — it must stay decorative-only.
- ❌ Explain the eeriness with heavy copy — weirdcore works through visual dissonance, not narration.

### Don't confuse this with…

*Commonly confused neighbors:* dreamcore, liminal-spaces.

vs dreamcore: dreamcore is softer, hazier, glowing and surreal; weirdcore is flatter, grainier, and more aggressively "found-photo" wrong. vs liminal-spaces: liminal-spaces is about empty architectural spaces and fluorescent light; weirdcore is about distorted amateur photography and text-overlay dream-logic, populated or not.
