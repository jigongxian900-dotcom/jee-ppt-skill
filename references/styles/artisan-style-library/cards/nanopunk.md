# Nanopunk

Slug：`nanopunk`｜分类：复古未来主义｜上游年代：2000s–present

本页是来源资料卡，按 [风格库适配规则](../../../style-library.md) 使用。先确定阅读任务，再取本风格的具体机制；网页数值、字体和风格内禁用项只在本方向内作为候选。当前用户要求、中文可读性、事实和数量几何优先。

来源：[固定版本规格](https://github.com/ara-mkr/claude-artisan/blob/ae6d3add319e7be885f8b02fc0feec8085b0bfc1/design-language/references/00-flagship-implementation-specs/nanopunk.md)。许可：[MIT 原文](../LICENSE-source.txt)、[design-language 说明](../LICENSE-design-language.txt)。本卡省略上游安装流程、执行命令、重复 Tailwind 代码和十类 UI 控件清单；需要某个真实交互控件时再读原规格。未附字体、品牌图像或外部案例资产。

## 识别线索

- Swarming particle/grey-goo motifs
- Clinical near-future tech
- Molecular grid overlays
- Smart-material morphing surfaces

- 英文别名：nanotech futurism
- 上游所列来源：Cyberpunk offshoot centered on nanotechnology.
- 上游参考例：Prey; various near-future sci-fi UIs.（识别线索，不表示已实看或获资产授权）
- 易混风格：[cyberpunk](cyberpunk.md)、[biopunk](biopunk.md)

## 参数候选

以下来自同一固定版本的原始 catalog。选择实际需要的色彩、排印、间距、材质和缓动角色，映射进已有 Page Spec／共享样式；不在项目中另立一套生效配置，也不原样继承网页小字或拉丁字体。

```json
{
  "color": {
    "bg": "#050a09",
    "surface": "#0d1917",
    "surface-strong": "#142622",
    "border": "rgba(180, 255, 232, 0.22)",
    "text": "#e6fff8",
    "text-muted": "#8fc9bc",
    "primary": "#33f2c0",
    "accent": "#a6ff3d",
    "swarm": "#5ad1ff",
    "danger": "#ff4f6d"
  },
  "radius": {
    "sm": "2px",
    "md": "6px",
    "lg": "12px",
    "pill": "999px"
  },
  "shadow": {
    "sm": "0 0 8px rgba(51,242,192,0.18)",
    "md": "0 0 22px rgba(51,242,192,0.22)",
    "lg": "0 0 44px rgba(51,242,192,0.26)"
  },
  "font": {
    "sans": "'Eurostile', 'Orbitron', system-ui, sans-serif",
    "display": "'Orbitron', 'Eurostile', sans-serif",
    "mono": "'Share Tech Mono', ui-monospace, monospace"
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
    "standard": "cubic-bezier(0.16, 1, 0.3, 1)",
    "molecular-grid": "radial-gradient(circle, rgba(51,242,192,0.28) 0.5px, transparent 0.6px) 0 0/14px 14px",
    "scan-rule": "linear-gradient(90deg, transparent, var(--color-primary), transparent)"
  }
}
```

## 上游风格机制与纠偏

### Signature move(s)

A `--molecular-grid` of tiny radial dots overlays every clinical-dark surface, evoking swarming nanoparticles at rest; on interaction, a `--scan-rule` beam sweeps across the element as if being "assembled" molecule by molecule. Corners stay tight and precise (2–12px), never soft — this is engineered matter, not organic growth.



### Defining traits

- Swarming particle/grey-goo motifs
- Clinical near-future tech
- Molecular grid overlays
- Smart-material morphing surfaces

### Accessibility corrections (required)

Trendy styles often fight legibility by default. For this style specifically:

- The `--molecular-grid` dot texture must stay under ~0.3 opacity and never sit directly behind body text — verify with 当前工程的对应校验 on the composited (texture + surface) value, not the base surface alone.
- The `--scan-rule` sweep and swarm-coalesce loading animation must respect `prefers-reduced-motion` — replace with a static `--color-primary` state change.
- `--color-danger` (contamination/warning red) must be reserved exclusively for actual error/danger states so it isn't confused with the ambient teal/green glow palette.



### Do

- ✅ Keep the molecular-grid texture subtle and confined to backgrounds, never under text.
- ✅ Use the scan-rule sweep as a state-change signal (focus, load, assemble), not constant ambient motion.
- ✅ Keep corners tight and precise — nanopunk is engineered, not organic.

### Don't

- ❌ Round corners generously or use soft blob shapes — that reads as biopunk, not nanopunk.
- ❌ Run the swarm/scan animations continuously in the background; they should be event-triggered.
- ❌ Let `--color-swarm` (blue) and `--color-primary` (teal) collide without enough separation — reserve swarm-blue for secondary/informational accents only.

### Don't confuse this with…

*Commonly confused neighbors:* cyberpunk, biopunk.

vs cyberpunk: cyberpunk is magenta/cyan neon-noir HUD styling on black with scanlines; nanopunk is teal/green clinical precision with a molecular dot-grid and assembly-sweep motion, no magenta. vs biopunk: biopunk is wet, organic, asymmetric blob shapes with bio-glow; nanopunk is dry, precise, tight-cornered geometry with particle-swarm texture.
