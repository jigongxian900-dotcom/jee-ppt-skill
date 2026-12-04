# 媒体嵌入与播放

默认交动态 HTML 与静态可编辑 PPTX。PDF 取可独立阅读的静态状态。用户要求 PPTX 也播放时，按同一图位内嵌媒体并实放。标题、正文、图表和遮罩各自保有原来的图层。

先决定观众需要看见哪个动作或哪段证据。用真实素材试播，然后选短循环、点击播放的片段或可编辑的原生动画。

| 用途 | 媒体 | 保留什么 |
| --- | --- | --- |
| 开场或章节的整幅动态背景 | 静音循环 MP4 | 先让背景盖住画布，再以固定的文字净区与遮罩保住对比。试最亮和最暗的帧。 |
| 反复观察一个简单动作、状态或短变化 | 动画 GIF | 保留原文件的帧和循环方式。说明动作目的，选一帧能读懂的画面做静态封面。 |
| 播放操作录屏、现场证据、产品演示或带声音的段落 | 本地 MP4 嵌入。推荐 H.264，音轨用 AAC | 保留原画幅，准备预览帧，按现场节奏设点击或自动开始。必要对白加字幕。 |
| 讲者需要逐点揭示图表、节点或前后关系 | [原生动画](native-motion.md) | 用可移动对象和独立文字，让讲者控制步骤。复杂镜头可另做短片。 |

## 直接在桌面 PowerPoint 做

- **GIF** 走「插入 → 图片 → 此设备」，选择真实的动画 GIF。进入幻灯片放映观看。网页端 PowerPoint 可插入 GIF，放映时显示静态图。需要在网页端放映动作时，优先核验嵌入 MP4 或交 HTML。[Microsoft GIF 指南](https://support.microsoft.com/en-us/powerpoint/add-an-animated-gif-to-a-slide)
- **MP4** 走「插入 → 视频 → 此设备」，选「插入」将文件嵌入。通过「播放 → 开始」设置「单击时」「按单击顺序」或「自动」。需要开口讲解或等待信号时用点击；入页直接演动作才自动。选中的视频可设海报帧。[Microsoft 视频指南](https://support.microsoft.com/en-us/powerpoint/insert-and-play-a-video-file-from-your-computer)
- **兼容格式** 采用 H.264 MP4，有音轨时用 AAC。放映用设备实测声音、解码和全屏。长视频保留必要段落，媒体体积有影响时按目标设备输出可读的分辨率和码率。[Microsoft 格式说明](https://support.microsoft.com/en-us/powerpoint/video-and-audio-file-formats-supported-in-powerpoint)

## 从 HTML 主稿到 PPTX

1. 在主稿给每个媒体位置放一张 PNG 或 JPEG 海报帧，保留独立图像 ID。海报与媒体共用宽高比、裁切和位置。准备简短的功能标签及媒体替代文本。如果媒体走复杂裁切，先把裁切烘入片段与海报。
2. 从已有 HTML/PPTX 输出运行下面的命令。HTML 在同一海报位播放 GIF 或 MP4。前景 MP4 按需启动，离开可见区域即暂停。打印时显示海报帧，减少动态设置下 GIF 与动态背景显示海报。

   ```powershell
   python scripts/embed_slide_media.py <原始构建目录> <媒体清单.json> <新输出目录>
   ```

   原始构建目录需有 `index.html` 和 `slide-master-samples.pptx`。视频预检使用已安装的 FFprobe。媒体路径相对清单，可同时指定多页和多个素材。

   ```json
   {
     "media": [
       {"page":1,"poster":"short-motion","file":"short.gif","alt":"光标定位异常"},
       {"page":1,"poster":"full-video","file":"walkthrough.mp4","alt":"发现、处理、复核的操作录屏"},
       {"page":2,"poster":"chapter-surface","file":"ambient.mp4","role":"background","alt":"浅层波纹背景"}
     ]
   }
   ```

   用户要求 PPTX 内播放时，在同一命令末尾加 `--powerpoint-media`。带 `role: "background"` 的 MP4 进页自动静音循环，随翻页结束。海报原位靠底层时，视频也保持该层。GIF 作为图片嵌入，保留帧和自身的循环设置。前景 MP4 由讲者控制。媒体与文件一起保存。获得 `media.pptx` 后在桌面 PowerPoint 实放。

3. 需要把自制 HTML 动画渲染成媒体时，先写清初帧、主要动作与终态。支持时间定位的 HTML 可以调用[花叔的逐帧渲染入口](https://github.com/alchaincyf/huashu-design/blob/master/references/video-export.md)，从同一时间线产出 MP4，再用调色板把短循环派生为 GIF。轨道、数值和动作应在关键帧同时可读。嵌入用静态海报从实际帧取。

4. **打开两种交付看成品。** 先看画面四边，确认满屏背景覆盖画布，页内媒体贴合图位。HTML 实查开始、换帧、离页暂停、减少动态和打印海报。动态 PPTX 从真实放映开始，等背景自然播完一轮并回到起点，检查前景帧变化，再翻到下一页。把实播画面与静态底稿对齐。最后在副本改一个文字或图形，保存并重开。媒体关系与设置写入的回执用于追溯，实播结果用实际放映判断。

## HTML 动态背景与适配动效

- **开场、章节页和品牌叙事**可用低对比循环背景。先放足够清楚的静止海报，再把动态作为底层。MP4 背景静音、在视口中循环，离开视口暂停。静态文字和图表保持最高层级。
- **数据分析**让动效说明比较关系。先出现目标或基期，再揭示实绩与差额；密集看板可以直接显示终态。
- **工作汇报与培训**让动效跟随步骤或交接。每次突出当前动作，左右位置、读数和可回看的终态保持稳定。
- **科研与证据图**优先揭示方法和观察顺序。数轴、比例尺和关键图例持续可读。详细做法见 [HTML 演示与动效](html-stage.md)。
