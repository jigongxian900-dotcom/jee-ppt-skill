# 原生动效配方与实测

这个模块接在原生 PPTX 制作之后。读者要按次序看到证据时选分步。章节之间只需过渡时选轻淡切。同一个语义对象确实发生位置或尺寸变化时用 Morph。经营自读、附录或 PDF 保留信息完整的静态版。

| 配方 | 可编辑样件 | Windows PowerPoint 16.0 核对 |
|---|---|---|
| 分步显现 | [同页三个语义组](../examples/native-motion/reveal.pptx) · [静态版](../examples/native-motion/reveal-static.pptx) | 保存重开后三个原生对象按独立起始延迟出现。导出视频能分别看到零、一、二、三个信息组。 |
| 轻淡切 | [章节间淡入](../examples/native-motion/fade.pptx) · [静态版](../examples/native-motion/fade-static.pptx) | 转场参数 0.62 秒。导出视频能看到过渡色和前后两页。 |
| 两态 Morph | [原生对象跨页移动](../examples/native-motion/morph.pptx) · [静态版](../examples/native-motion/morph-static.pptx) | 前后两页同名对象，转场 0.9 秒。导出视频可见单个对象在中间帧经过两端之间。 |

三组视频可在 [离线选型](../assets/style-motion-picker.html) 播放。当前实测覆盖 Windows PowerPoint 的时间线回读和视频出片。其他播放器按实际使用环境校验，随样件提供静态底稿。

## 用在现有 PPTX

把需要动的对象稳定命名。配置在独立 JSON，按页填写。Morph 从第二页起需要前后页同名 PowerPoint 对象，名称形如 `!!analysis-object`。作用对象类型相同，并且有清楚的前后语义和几何变化。[Microsoft Morph 操作](https://support.microsoft.com/en-us/powerpoint/morph-transition-tips-and-tricks)

```json
{"pages":[
  {"index":1,"reveal":[{"shape":"evidence","delay":0.65,"duration":0.37}]},
  {"index":2,"transition":"fade","duration":0.62},
  {"index":3,"transition":"morph","duration":0.9,"anchors":["!!analysis-object"]}
]}
```

此处字段为独立示例。用实际件稳定对象名称与图形验证。分步采用 With Previous 的绝对延迟。该阶段用于具有主时间线为空的输入。原件只读，输出路径使用新文件名。

```powershell
powershell.exe -NoProfile -File scripts/apply_native_motion.ps1 -Source input.pptx -Recipe motion.json -Pptx playback.pptx -Playback review.mp4
```

省略 `-Playback` 时构建并核对原生时序，放映另行检查。实际交付还应核查第一信息组出现前、转场中间态和终态。[合成动效样件](../examples/native-motion/README.md)提供可复验的演示。导出采用 [PowerPoint CreateVideo](https://learn.microsoft.com/en-us/office/vba/api/powerpoint.presentation.createvideo)。

## 按讲者点击揭示证据

在同一页的 `reveal` 数组中，首个 `trigger: "click"` 开始一个讲解步骤，紧随的 `"with"` 与它同步。下一次 `"click"` 重新计时。每一步内 delay 依次排列，设为 0 即同拍出现。既有未指定 trigger 的定时配方沿用原行为。用独立对象名把读数与对应结论配成一拍。

```json
{"pages":[{"index":1,"reveal":[
  {"shape":"comparison-a","trigger":"click","delay":0,"duration":0.25},
  {"shape":"finding-a","trigger":"with","delay":0,"duration":0.25},
  {"shape":"comparison-b","trigger":"click","delay":0,"duration":0.25}
]}]}
```

重开成品并在 PowerPoint 放映模式逐次前进。记录每次推进后的当前页和点击步数，最后一步之后应进入下一页。
## 外部动图与视频

已有 GIF、MP4、产品录屏或需要动态背景时，走[媒体嵌入与播放](slide-media.md)。这条路线支持同图位的 HTML 播放、PPTX 静态底稿与用户指定的 PowerPoint 内嵌媒体。用户要在 PowerPoint 里逐步揭示文字或图表对象时，用本页的原生时间线配方。

