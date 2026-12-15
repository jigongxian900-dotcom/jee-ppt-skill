# 让一只梨自己走 · Stop Motion

[三页演示](https://jigongxian900-dotcom.github.io/jee-ppt-skill/pear/) · [下载 PPTX](https://jigongxian900-dotcom.github.io/jee-ppt-skill/pear/pear.pptx) · [逐格看动作](https://jigongxian900-dotcom.github.io/jee-ppt-skill/pear/#lab) · [改题对照](https://jigongxian900-dotcom.github.io/jee-ppt-skill/pear/#proof) · [English](../../README.en.md)

这堂大屏微课先把毛毡梨、布景和完整文字一起生成为整张原案，用前页约束后页的角色、色彩和字形。再逐页从原案生成无字底板，最后在 PowerPoint 重建上屏文字和分隔线。以下为原始生图、配套底板和 Windows PowerPoint 16.0 实际导出。原案和底板的细小纹理与字距可能存在差异；画面不是实拍。

| 整页原案 · 点开 PNG | 无字底板 | 可编辑 PPTX 实渲 |
| :-- | :-- | :-- |
| [![第 1 页带字原案](master-1.jpg)](master-1.png) | [![第 1 页配套底板](plate-1.png)](plate-1.png) | [![第 1 页实渲](page-1.jpg)](page-1.jpg) |
| [![第 2 页带字原案](master-2.jpg)](master-2.png) | [![第 2 页配套底板](plate-2.png)](plate-2.png) | [![第 2 页实渲](page-2.jpg)](page-2.jpg) |
| [![第 3 页带字原案](master-3.jpg)](master-3.png) | [![第 3 页配套底板](plate-3.png)](plate-3.png) | [![第 3 页实渲](page-3.jpg)](page-3.jpg) |

## 怎么讲这堂课

1. 看封面：不用录像，怎么让一只梨走起来？提醒学生盯住地上的胶带。
2. 看三帧：固定镜头，挪一点，手退出画面再拍。红鞋从胶带右边走到左边。网页小实验把第 2 页的三个关键姿势依次展示，不是 12 张连续摄影，也不在 PPTX 里自动播放。
3. 做一道题：每张照片显示一帧，按恒定帧率播放一次，时长 = 张数 ÷ 每秒帧数。12 张按每秒 6 张播放，是 2 秒；按每秒 12 张，是 1 秒。

## 怎么换题

三页含 16 个原生文本框、3 条分隔线、3 张可替换的无字底板和逐页演讲者备注。三联图是一张底板；鞋、梨和胶带不能拆开编辑。微软雅黑和 Consolas 未嵌入。

按[安装说明](../../INSTALL.md)准备依赖，在仓库根目录运行：

```sh
python scripts/pptx_revision.py docs/pear/pear.pptx docs/pear/changes.json --out pear-test.pptx --report pear-receipt.json
```

[三个独立改动](changes.json)把题干改为 24 张、答案改为 4 秒和 2 秒。已用 Windows PowerPoint 16.0 另存、关闭、重开并导出[改题实渲](edit.jpg)。文本框不会自动重算，测试只改屏幕文字，不改原讲稿。正式授课前应同步备注。[核验记录](checks.json)

如需用现有底板重新生成演示，先另存自己的修改稿，再运行 `python docs/pear/make.py`。这会覆盖同名示例，不会调用图片服务，也不会代替 PowerPoint 导图。[构建代码](make.py)