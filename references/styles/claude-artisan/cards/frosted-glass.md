# Frosted Glass

Slug：`frosted-glass`｜分类：玻璃与透明材质｜上游年代：2013–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/frosted-glass.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Simple backdrop-filter blur behind modals/overlays
- Semi-opaque white or dark scrim
- Content legibility via blur + tint
- No strong refraction or edge lighting

- 英文别名：frosted panel, blur overlay
- 上游所列来源：Generic pattern popularized by iOS 7 blur layers.
- 上游参考例：iOS Control Center; modal backdrops across the web.（识别线索，不表示已实看或获资产授权）
- 易混风格：[glassmorphism](glassmorphism.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#7c8a99",
    "bg-photo-a": "#93a2b0",
    "bg-photo-b": "#5c6b7a",
    "surface": "rgba(255, 255, 255, 0.55)",
    "surface-strong": "rgba(255, 255, 255, 0.72)",
    "border": "rgba(255, 255, 255, 0.4)",
    "text": "#16202b",
    "text-muted": "#3d4a58",
    "primary": "#1f6feb",
    "accent": "#1a1f26"
  },
  "radius": {
    "sm": "8px",
    "md": "14px",
    "lg": "20px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 2px 8px rgba(10,16,24,0.18)",
    "md": "0 6px 20px rgba(10,16,24,0.22)",
    "lg": "0 14px 36px rgba(10,16,24,0.26)"
  },
  "blur": {
    "backdrop": "12px"
  },
  "font": {
    "sans": "'SF Pro Text', -apple-system, system-ui, sans-serif",
    "display": "'SF Pro Display', -apple-system, system-ui, sans-serif",
    "mono": "'SF Mono', ui-monospace, monospace"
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
    "standard": "cubic-bezier(0.2, 0, 0, 1)",
    "bg-image": "linear-gradient(160deg, var(--color-bg-photo-a) 0%, var(--color-bg-photo-b) 100%)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A simple, workmanlike `backdrop-filter: blur(--blur-backdrop)` behind an overlay with a semi-opaque white scrim (`--color-surface` at 55–72% opacity) — no edge lighting, no refraction tricks, no colorful gradient underneath. The point is pure legibility: whatever is behind the panel gets softened into an unobtrusive smear so foreground content reads cleanly.



### Defining traits

- Simple backdrop-filter blur behind modals/overlays
- Semi-opaque white or dark scrim
- Content legibility via blur + tint
- No strong refraction or edge lighting

### Accessibility corrections (required)

- Always provide a solid fallback via `@supports not (backdrop-filter: blur(1px))` — this pattern is old enough that some contexts still lack support, and text must never depend on the blur to be legible.
- Honor `prefers-reduced-transparency: reduce` by swapping `--color-surface`/`--color-surface-strong` to fully opaque equivalents.
- Verify `--color-text` on `--color-surface` (55% white) passes contrast against the busiest expected background photo — use 当前工程的对应校验 with the worst-case composited color, not just the token alone.



### Do

- ✅ Reserve strong blur (`--blur-backdrop`) for temporary overlays: modals, sheets, nav-on-scroll.
- ✅ Use `--color-surface-strong` (72% opacity) wherever body text lives, `--color-surface` (55%) only for large chrome.
- ✅ Provide an opaque fallback for reduced-transparency and unsupported browsers.

### Don't

- ❌ Add colorful edge lighting or refraction — that's glassmorphism, a different, more decorative style.
- ❌ Stack two frosted layers on top of each other.
- ❌ Use frosted panels over plain flat backgrounds — the blur has nothing to soften and looks pointless.

### Don't confuse this with…

*Commonly confused neighbors:* glassmorphism.
