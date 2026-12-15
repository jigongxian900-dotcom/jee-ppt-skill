# 一张纸的音量 · FOLD 01

[完整放映](https://jigongxian900-dotcom.github.io/jee-ppt-skill/fold/) · [下载 PPTX](fold.pptx) · [中文首页](../../README.md) · [English overview](../../README.en.md)

展览、展桌与数据均为原创演示设定。折纸以参数化几何构建，保留为 PowerPoint 矢量形状；无外部图片、字体文件、客户材料或第三方案例复用。字体使用华文中宋、微软雅黑、Times New Roman 和 Consolas，未嵌入文件。

## 六页实渲

[![封面](page-1.jpg)](page-1.jpg)
[![纸面实验](page-2.jpg)](page-2.jpg)
[![长桌动线](page-3.jpg)](page-3.jpg)
[![完成率](page-4.jpg)](page-4.jpg)
[![未完成环节](page-5.jpg)](page-5.jpg)
[![下一轮试展](page-6.jpg)](page-6.jpg)

## 数据和边界

三个时段分别有 6/16、10/16、13/16 人独立完成，合计 29/48。分时段入组，不足以证明提示方式造成差异。剩余 19 人按首次停顿互斥计数：未开始 9 人、只试一张纸 6 人、未留节奏谱 4 人。按一位小数取整的百分比之和可能不为 100%。后两场每场至少 24/30 是下一轮目标，不是本轮结果。

## 本地重建

在仓库根目录，用已按 [安装说明](../../INSTALL.md) 配置的 Python 环境运行。命令会覆盖当前目录下的同名示例文件，请先另存自改稿。

```sh
python docs/fold/make.py
```

[make.py](make.py) 调用公开版 [native_pptx.py](../../scripts/native_pptx.py) 和 [story_charts.py](../../scripts/story_charts.py) 生成原稿。加上 `--proof` 会另外生成本地测试稿 `fold-proof.pptx`，只把内嵌数据和图表缓存改成 6、9、4；图外文字故意不动，用于检查联动范围，不能当作修改后的成稿。

浏览器对照使用 Windows PowerPoint 的 1600 × 900 JPEG 导出，裁切至图表。目录中的 `edit.jpg` 是测试稿第 5 页整页实渲，仅用于演示圆环变动，标题和右侧数字仍为原稿。脚本只生成演示文稿，不代替 PowerPoint 实渲。
