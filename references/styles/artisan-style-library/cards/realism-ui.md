# Hyperrealism UI

Slug：`realism-ui`｜分类：拟物与触感｜上游年代：2008–2013

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/realism-ui.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Photorealistic materials and reflections
- Physically plausible lighting
- Detailed micro-textures
- Tactile knobs, dials, switches

- 英文别名：photoreal UI, realistic skeuomorphism
- 上游所列来源：High-water mark of skeuomorphic app design.
- 上游参考例：Korg iMS-20 synth app; early podcast/voice-memo apps.（识别线索，不表示已实看或获资产授权）
- 易混风格：[skeuomorphism](skeuomorphism.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#2a2a2c",
    "surface": "#38383b",
    "surface-strong": "#46464a",
    "border": "#1c1c1e",
    "text": "#f5f5f2",
    "text-muted": "#b8b8b4",
    "primary": "#3ea6ff",
    "accent": "#ffb238",
    "highlight": "rgba(255,255,255,0.22)"
  },
  "radius": {
    "sm": "6px",
    "md": "10px",
    "lg": "16px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 1px 1px rgba(0,0,0,0.5), inset 0 1px 0 var(--color-highlight)",
    "md": "0 4px 10px rgba(0,0,0,0.55), inset 0 1px 0 var(--color-highlight), inset 0 -2px 4px rgba(0,0,0,0.35)",
    "lg": "0 12px 28px rgba(0,0,0,0.6), inset 0 1px 0 var(--color-highlight), inset 0 -3px 6px rgba(0,0,0,0.4)"
  },
  "font": {
    "sans": "'Helvetica Neue', Helvetica, Arial, sans-serif",
    "display": "'Helvetica Neue', 'Futura', sans-serif",
    "mono": "ui-monospace, 'Menlo', monospace"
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
    "standard": "cubic-bezier(0.2, 0, 0, 1)"
  },
  "extra": {
    "brushed-metal": "repeating-linear-gradient(180deg, #3a3a3d 0px, #3d3d40 1px, #363638 2px)",
    "led-glow": "0 0 6px 2px color-mix(in srgb, var(--color-primary) 70%, transparent)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A four-layer physical-lighting stack on every raised control: a hard drop shadow (light source implied from above), a 1px inset top highlight (`--color-highlight`), an inset bottom shadow that reads as ambient occlusion, and a micro-texture (`--brushed-metal`) filling the surface itself. Nothing is a flat fill — every panel simulates a physical material lit from a single consistent direction.



### Defining traits

- Photorealistic materials and reflections
- Physically plausible lighting
- Detailed micro-textures
- Tactile knobs, dials, switches

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- Multi-layer inset/outset shadows create false depth cues for low-vision users — never rely on shadow alone to signal "clickable"; pair with a visible border or label.
- Dark chrome/metal palettes plus subtle highlight text can fail contrast — verify `--color-text-muted` against `--color-surface`, not just `--color-bg`.
- The "pressed" (inset-only) active state must still show a visible focus ring; a control that only changes shadow direction is not perceivable to keyboard/screen-reader users.
- Avoid photoreal textures behind body copy; keep long text on the flattest, most uniform region of the material.



### Do

- ✅ Keep one consistent light source (top-left or top) across every control on the page.
- ✅ Use texture (`--brushed-metal`) sparingly — on control bodies, not on text blocks.
- ✅ Flip highlight/shadow order to sell a "pressed" or "recessed" state.

### Don't

- ❌ Mix light directions between components — it breaks the physical illusion instantly.
- ❌ Apply the full four-layer shadow stack to small elements like badges; it turns to noise at small sizes.
- ❌ Use photoreal chrome/leather textures as a backdrop for paragraphs of text.

### Don't confuse this with…

*Commonly confused neighbors:* skeuomorphism.

vs skeuomorphism: skeuomorphism borrows an object's *cues* abstractly (a subtle bevel, a felt-green background) with fairly simple, single-layer shadows; Hyperrealism UI pushes those same cues to near-photographic fidelity — multi-layer physically-modeled lighting, brushed-metal/leather micro-textures, and LED-style glows meant to be mistaken for a photograph of a real device.
