# Pulp Magazine Cover Art

Slug：`pulp-magazine`｜分类：亚文化与情绪｜上游年代：1930s–1950s (revival ongoing)

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/pulp-magazine.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Dramatic, high-contrast painted single-image illustration (not sequential panels)
- Saturated primary colors against heavy black shadow
- Bold slab/condensed masthead display type
- Lurid, melodramatic newsstand energy

- 英文别名：pulp fiction cover art, pulp illustration, lurid pulp painting, newsstand pulp
- 上游所列来源：Cheap American pulp-fiction magazine cover illustration — mass-market newsstand paperbacks and digests printed on cheap wood-pulp paper, sold to move copies fast.
- 上游参考例：'Weird Tales', 'Amazing Stories', 'Black Mask' cover paintings; Norman Saunders and Margaret Brundage newsstand cover art.（识别线索，不表示已实看或获资产授权）
- 易混风格：[comic](comic.md)、[film-noir](film-noir.md)、[halftone](halftone.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#1a1210",
    "surface": "#241a17",
    "surface-2": "#33231e",
    "text": "#f5e6d3",
    "text-muted": "#c9ad8f",
    "primary": "#d4361f",
    "accent": "#f2b705",
    "pulp-blue": "#1c4f8c",
    "shadow-ink": "#0c0806"
  },
  "radius": {
    "sm": "2px",
    "md": "4px",
    "lg": "10px",
    "pill": "999px"
  },
  "shadow": {
    "lurid": "6px 6px 0 #0c0806",
    "lurid-sm": "3px 3px 0 #0c0806"
  },
  "blur": {},
  "font": {
    "sans": "'PT Sans', 'Helvetica Neue', system-ui, sans-serif",
    "display": "'Anton', 'Oswald', 'Arial Black', sans-serif",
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
    "standard": "cubic-bezier(0.5, 0, 0.15, 1)"
  },
  "extra": {
    "painted-vignette": "radial-gradient(120% 90% at 50% 20%, rgba(212,54,31,0.22), transparent 60%), radial-gradient(140% 100% at 50% 100%, rgba(0,0,0,0.55), transparent 55%)",
    "masthead-shadow": "4px 4px 0 #0c0806, 8px 8px 0 rgba(0,0,0,0.25)",
    "bg-image": "linear-gradient(180deg, #241a17 0%, #1a1210 60%, #0c0806 100%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A single dramatic painted illustration moment — never a sequence of panels — rendered in saturated primary color with a hard black offset shadow behind every major shape, like a cheap four-color press slightly out of registration. A radial vignette wash pushes the eye toward one lurid, melodramatic focal point, and the masthead/headline type sits in heavy black-shadowed slab caps across the top.



### Defining traits

- Dramatic, high-contrast painted single-image illustration (not sequential panels)
- Saturated primary colors against heavy black shadow
- Bold slab/condensed masthead display type
- Lurid, melodramatic newsstand energy

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- `--color-text` (#f5e6d3) on `--color-bg` (#1a1210) is warm cream on near-black — passes AA with large margin; verify with 当前工程的对应校验.
- `--color-text-muted` (#c9ad8f) on `--color-surface`/`--color-surface-2` stays well above 4.5:1 — re-check if you lighten either surface tone.
- Dark ink text on the accent-yellow badge/tooltip fill is intentional and passes AA; never swap in the primary red for small badge text — it drops below 4.5:1 at that size.
- The painted vignette wash is decorative; keep body copy on the flat surface color, not directly inside the darkest vignette corner.
- Hard offset "press" shadows on hover/active must still respect `prefers-reduced-motion` — keep the shadow but drop the translate animation.
- Keep focus rings a solid accent-yellow outline with real offset; the offset shadow is not a substitute for a focus indicator.



### Do

- ✅ Keep every raised surface's shadow hard-edged and offset — no blur, no gradient fade.
- ✅ Reserve full saturation (red, yellow, blue) for a few dominant shapes; let the ground stay dark and desaturated.
- ✅ Set masthead/headline type in heavy shadowed slab caps — that's the newsstand "grab the eye" voice.

### Don't

- ❌ Break the composition into sequential panels or speech bubbles — that's comic's territory, not a single painted pulp cover.
- ❌ Soften the offset shadow into a blurred drop-shadow — it must read as flat, hard-edged, slightly misregistered ink.
- ❌ Desaturate the whole palette into moody grays — pulp covers are lurid and saturated, even against a dark ground.

### Don't confuse this with…

*Commonly confused neighbors:* comic, film-noir, halftone.
