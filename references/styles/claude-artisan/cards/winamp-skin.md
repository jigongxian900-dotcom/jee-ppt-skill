# Winamp Skin

Slug：`winamp-skin`｜分类：亚文化与情绪｜上游年代：late-1990s/early-2000s

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/winamp-skin.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Brushed-metal or chrome-gradient panel chrome throughout
- Tiny, pixel-precise controls (buttons, sliders, knobs)
- Neon-green LED-style level meters/visualizer accents
- Dense, more-controls-than-space skeuomorphic hardware-panel layout

- 英文别名：skinnable media player UI, brushed-metal player chrome
- 上游所列来源：Winamp's classic skin engine (1997 onward); a vast fan skinning economy produced thousands of brushed-metal and chrome hardware-panel skins through the early 2000s.
- 上游参考例：Classic Winamp 2.x default skin; Winamp Skin Museum archive; Sonique-era hardware-panel skins.（识别线索，不表示已实看或获资产授权）
- 易混风格：[y2k-futurism](y2k-futurism.md)、[acid-graphics](acid-graphics.md)、[amiga-workbench](amiga-workbench.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#0c0d10",
    "surface": "#26292e",
    "surface-2": "#34383f",
    "text": "#d8dde3",
    "text-muted": "#8b929c",
    "primary": "#39ff6a",
    "primary-dim": "#1c8f3b",
    "accent": "#ffb347",
    "led-red": "#ff4d4d",
    "chrome-hi": "#eef1f4",
    "chrome-lo": "#14161a"
  },
  "radius": {
    "sm": "2px",
    "md": "3px",
    "lg": "6px",
    "pill": "999px"
  },
  "shadow": {
    "panel": "inset 0 1px 0 rgba(255,255,255,0.15), inset 0 -1px 0 rgba(0,0,0,0.6), 0 2px 4px rgba(0,0,0,0.5)",
    "inset": "inset 0 2px 3px rgba(0,0,0,0.7), inset 0 -1px 0 rgba(255,255,255,0.06)",
    "led": "0 0 6px rgba(57,255,106,0.8)"
  },
  "blur": {},
  "font": {
    "sans": "'Arial', 'Tahoma', sans-serif",
    "display": "'Arial Narrow', 'Tahoma', sans-serif",
    "mono": "'Fixedsys', 'Courier New', monospace"
  },
  "text": {
    "xs": "0.625rem",
    "sm": "0.6875rem",
    "base": "0.75rem",
    "lg": "0.875rem",
    "xl": "1rem",
    "2xl": "1.25rem",
    "3xl": "1.75rem",
    "4xl": "2.25rem",
    "5xl": "3rem"
  },
  "space": {
    "1": "2px",
    "2": "4px",
    "3": "6px",
    "4": "10px",
    "6": "16px",
    "8": "22px",
    "12": "32px",
    "16": "48px",
    "24": "72px"
  },
  "ease": {
    "standard": "cubic-bezier(0.4, 0, 0.2, 1)"
  },
  "extra": {
    "brushed-metal": "repeating-linear-gradient(180deg, #2d3037 0 1px, #24272c 1px 2px)",
    "chrome-gradient": "linear-gradient(180deg, #eef1f4 0%, #9aa1ab 45%, #14161a 51%, #3a3e46 100%)",
    "led-meter": "linear-gradient(90deg, #1c8f3b 0%, #39ff6a 70%, #ffb347 88%, #ff4d4d 100%)",
    "bg-image": "none"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

The whole interface reads as a physical hardware faceplate shrunk into a tiny window: brushed-metal or chrome-gradient panels, bevelled buttons the size of postage stamps, and a neon-green LED-style spectrum/level meter that's always animating. Controls are packed edge-to-edge — the UI deliberately fits more knobs, sliders, and readouts than the available space comfortably allows, because that density is what reads as "professional audio gear" rather than "software."



### Defining traits

- Brushed-metal or chrome-gradient panel chrome throughout
- Tiny, pixel-precise controls (buttons, sliders, knobs at native small sizes)
- Neon-green LED-style level meters/visualizer accents
- Dense, "more controls than space" skeuomorphic hardware-panel layout

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Body text `#d8dde3` on the brushed-metal surface `#26292e` measures 10.68:1, and the LED green `#39ff6a` on the near-black readout well `#0c0d10` measures 14.51:1 — both verified AA/AAA with 当前工程的对应校验.
- The style's native type sizes are very small (native skins often used 6–8px bitmap fonts); the tokens here are scaled up to a minimum `--text-xs` of 10px — never go below that for real body copy or labels, regardless of how "authentic" tinier text looks.
- Tiny pixel-precise controls fail touch-target guidance (44×44px minimum) at their native size — keep the *visual* footprint small but pad the actual hit area on interactive elements so the aesthetic doesn't create a mobile/motor-accessibility failure.
- LED-meter and glow-shadow color must never be the only signal for an error/success state — pair it with an icon or text change, since the green/red LED pairing is a common colorblind confusion.



### Do

- ✅ Keep every panel textured with the brushed-metal repeating gradient, not a flat fill.
- ✅ Use the neon-green LED accent sparingly but consistently for meters, indicators, and "live" states.
- ✅ Pack controls densely — negative space reads as "wrong" for this style; let panels feel crowded.

### Don't

- ❌ Round corners generously or add soft ambient shadows — chrome/metal panels use hard bevels, not soft elevation.
- ❌ Use a broad Y2K rainbow palette — Winamp skins are dominated by metal greys plus one neon accent, not multicolor holography (that's y2k-futurism's territory).
- ❌ Space controls out for modern touch-friendly breathing room — the density is the signature, not a flaw to fix.

### Don't confuse this with…

*Commonly confused neighbors:* y2k-futurism, acid-graphics, amiga-workbench.
