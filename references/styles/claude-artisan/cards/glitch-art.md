# Glitch Art

Slug：`glitch-art`｜分类：纹理、材料与渲染｜上游年代：2010s–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/glitch-art.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- RGB channel split / chromatic aberration
- Pixel sorting, block corruption, tearing
- Scan glitches, jitter, noise
- Broken-signal energy

- 英文别名：glitch, datamosh, databending
- 上游所列来源：Digital-error aesthetics (databending, datamoshing).
- 上游参考例：Glitch music visuals; cyberpunk UIs; error-art.（识别线索，不表示已实看或获资产授权）
- 易混风格：[cyberpunk](cyberpunk.md)、[vhs](vhs.md)、[crt](crt.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#050505",
    "surface": "#0d0d0d",
    "text": "#f2f2f2",
    "text-muted": "#8a8a8a",
    "primary": "#ff003c",
    "accent": "#00f0ff",
    "green": "#00ff5f",
    "border": "#ff003c"
  },
  "radius": {
    "sm": "0px",
    "md": "0px",
    "lg": "0px",
    "pill": "0px"
  },
  "shadow": {
    "rgb-split": "2px 0 #ff003c, -2px 0 #00f0ff"
  },
  "blur": {},
  "font": {
    "sans": "'Space Mono', 'Courier New', monospace",
    "display": "'Major Mono Display', monospace",
    "mono": "'Space Mono', monospace"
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
    "standard": "steps(2, jump-none)"
  },
  "extra": {
    "chromatic": "drop-shadow(2px 0 #ff003c) drop-shadow(-2px 0 #00f0ff)",
    "noise": "repeating-linear-gradient(0deg, rgba(255,255,255,0.04) 0 1px, transparent 1px 2px)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

Digital-error aesthetics: RGB channel split/chromatic aberration, pixel sorting, block corruption, scan tearing, and jitter. Broken-signal energy — usually an accent layer on dark UI.



### Defining traits

- RGB channel split / chromatic aberration
- Pixel sorting, block corruption, tearing
- Scan glitches, jitter, noise
- Broken-signal energy

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Glitch/flicker can trigger motion sensitivity and seizures — keep it brief, low-frequency, and fully disabled under `prefers-reduced-motion`.
- Never glitch body text that users must read; glitch decoration only.
- Keep a stable, readable resting state.



### Do

- ✅ Use RGB split and tearing as brief accents.
- ✅ Anchor it on a clean dark, readable base.
- ✅ Give everything a stable settled state.

### Don't

- ❌ Glitch continuously or glitch readable content.
- ❌ Ignore reduced-motion/seizure safety.
- ❌ Let it become pure noise.

### Don't confuse this with…

*Commonly confused neighbors:* cyberpunk, vhs, crt.

vs cyberpunk: glitch is a *technique* (signal corruption) often used within cyberpunk, but cyberpunk is the whole neon-dystopia world. vs VHS: VHS is analog-tape artifacts (tracking, warble); glitch is digital corruption.
