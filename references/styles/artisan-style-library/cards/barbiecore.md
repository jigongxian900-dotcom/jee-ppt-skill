# Barbiecore

Slug：`barbiecore`｜分类：亚文化与情绪｜上游年代：2022–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/barbiecore.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Saturated hot/bubblegum pink everywhere
- Glossy plastic, glam, playful
- Bold sans display type
- Fun, femme, unapologetic

- 英文别名：Barbie pink
- 上游所列来源：2023 Barbie film revived hot-pink maximal femininity.
- 上游参考例：Barbie (2023) marketing.（识别线索，不表示已实看或获资产授权）
- 易混风格：[coquette](coquette.md)、[mcbling](mcbling.md)、[maximalism](maximalism.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#ff2e93",
    "surface": "#ffffff",
    "surface-strong": "#ffd6ec",
    "border": "#ffffff",
    "text": "#3a0021",
    "text-muted": "#7a0a45",
    "primary": "#ff0080",
    "accent": "#ffe600"
  },
  "radius": {
    "sm": "12px",
    "md": "20px",
    "lg": "32px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 4px 10px rgba(122,10,69,0.25)",
    "md": "0 10px 26px rgba(122,10,69,0.3)",
    "lg": "0 20px 46px rgba(122,10,69,0.34)"
  },
  "font": {
    "sans": "'Poppins', 'Baloo 2', system-ui, sans-serif",
    "display": "'Baloo 2', 'Poppins', system-ui, sans-serif",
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
    "gloss-shine": "linear-gradient(115deg, rgba(255,255,255,0.55) 0%, rgba(255,255,255,0) 35%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Everything is drenched in one inescapable saturated hot pink — background, surfaces, chrome — finished with a diagonal glossy-plastic shine sweep across every raised surface, as if the whole UI were injection-molded and buffed to a showroom shine. Corners go fully soft (pill/rounded) so nothing reads as "serious software," and a sunshine-yellow accent punches through for anything that needs to pop.



### Defining traits

- Saturated hot/bubblegum pink everywhere
- Glossy plastic, glam, playful
- Bold sans display type
- Fun, femme, unapologetic

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- `--color-text` (#3a0021) on the hot-pink `--color-bg` reads as decorative, not body copy — keep long-form text on `--color-surface` white cards, never directly on the saturated pink field.
- The bright yellow `--color-accent` on white or pink can fail contrast for small text — reserve it for large display type, icons, or backgrounds behind dark text, and verify with the contrast script.
- Bouncy `--ease-standard` overshoot motion should respect `prefers-reduced-motion` — fall back to a simple linear fade for users who opt out.



### Do

- ✅ Reserve pure white surfaces for anything with body text or dense data.
- ✅ Repeat the gloss-shine sweep on every raised surface so the "plastic" material feels systemic.
- ✅ Let corners go fully soft — sharp corners break the toy-like read.

### Don't

- ❌ Put body copy directly on the saturated pink background.
- ❌ Mix in muted or desaturated pinks — Barbiecore is maximal, not dusty-rose.
- ❌ Use sharp, boxy shadows — softness and gloss are the whole point.

### Don't confuse this with…

*Commonly confused neighbors:* coquette, mcbling, maximalism.
