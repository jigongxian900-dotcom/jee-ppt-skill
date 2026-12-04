# Streamline Moderne

Slug：`streamline-moderne`｜分类：历史平面设计｜上游年代：1930s

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/streamline-moderne.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Aerodynamic curves and horizontal speed lines
- Rounded corners, nautical/machine forms
- Silver, cream, chrome accents
- Sleek, futuristic-for-its-time

- 英文别名：Art Moderne, Streamline
- 上游所列来源：Late Art Deco offshoot, US industrial design.
- 上游参考例：Chrysler Airflow; diners; ocean-liner graphics.（识别线索，不表示已实看或获资产授权）
- 易混风格：[art-deco](art-deco.md)、[googie](googie.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#f2efe9",
    "surface": "#ffffff",
    "surface-strong": "#e6e2d8",
    "border": "#b9c1c6",
    "text": "#1c2226",
    "text-muted": "#52605f",
    "primary": "#16414d",
    "accent": "#c9a34b",
    "chrome": "#9aa7ac"
  },
  "radius": {
    "sm": "10px",
    "md": "20px",
    "lg": "40px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 5px rgba(28,34,38,0.14)",
    "md": "0 6px 16px rgba(28,34,38,0.16)",
    "lg": "0 16px 36px rgba(28,34,38,0.2)"
  },
  "font": {
    "sans": "'Century Gothic', 'Poppins', system-ui, sans-serif",
    "display": "'Broadway', 'Bebas Neue', 'Poppins', system-ui, sans-serif",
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
    "standard": "cubic-bezier(0.16, 1, 0.3, 1)"
  },
  "extra": {
    "speed-lines": "repeating-linear-gradient(180deg, var(--color-chrome) 0px, var(--color-chrome) 2px, transparent 2px, transparent 7px)",
    "chrome-band": "linear-gradient(180deg, #fdfdfd, var(--color-chrome) 50%, #7c898d)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Repeating horizontal chrome "speed line" bands (`--speed-lines`) placed along the leading edge of nav bars and cards, combined with fully-rounded, aerodynamic-nose corners (`--radius-lg`: 40px) that mimic a locomotive or ocean-liner hull cutting forward. The whole system leans into implied forward motion rather than static ornament — buttons translate 3px on hover as if gliding, echoing the Chrysler Airflow's wind-tunnel-shaped bodywork.



### Defining traits

- Aerodynamic curves and horizontal speed lines
- Rounded corners, nautical/machine forms
- Silver, cream, chrome accents
- Sleek, futuristic-for-its-time

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- `--color-chrome` and `--chrome-band` are mid-gray metallics that can fail contrast against both `--color-bg` and `--color-surface` — never use them for text; reserve them for decorative bands and verify any adjacent text with 当前工程的对应校验.
- The condensed, all-caps display font (`--font-display`, Broadway/Bebas Neue) is a legibility risk below large headline sizes — keep body and form copy in `--font-sans` at `--text-base` or larger.
- Reduce or remove the hover/hover-translate "gliding" motion and the animated `--speed-lines` loading pattern under `prefers-reduced-motion: reduce`.
- Keep the `--speed-lines` band confined to a fixed-width edge strip, never running behind body text, so the repeating stripe pattern doesn't interfere with reading.



### Do

- ✅ Repeat the fully-rounded aerodynamic-end radius on every primary surface.
- ✅ Keep the speed-line band as a fixed decorative edge strip, not a full-surface texture.
- ✅ Use chrome/brass accents sparingly against the cream/white base for a metallic highlight, not the dominant palette.

### Don't

- ❌ Use chrome gray for any text.
- ❌ Set body copy in the condensed all-caps display font.
- ❌ Sharpen corners to 0px anywhere — the aerodynamic curve is the entire identity.

### Don't confuse this with…

*Commonly confused neighbors:* art-deco, googie.

vs art-deco: Art Deco is vertical, geometric, and ornamented with zigzags and sunbursts (skyscraper imagery); Streamline Moderne strips that ornament away in favor of smooth horizontal curves and speed lines borrowed from aerodynamics and naval design. vs googie: Googie is the 1950s-60s roadside-diner descendant with boomerangs, starbursts, and jetsons-era exaggeration; Streamline Moderne is its more restrained, industrial-design-grade 1930s predecessor.
