# Jee PPT · Jee吉吉

**把内容做成一整套有主见的演示。拿到 PowerPoint，仍然能编辑。**

![Jee PPT 精选作品](showcase/portfolio/selected-works.jpg)

[看完整作品](#作品集) · [安装](#安装) · [第一次使用](#第一次使用) · [English](README.en.md)

## 作品集

### 01 折麦 · 品牌提案（8 页）

从燕麦脆片的双层断口，长出主视觉、包装家族、货架与电商。所有排印和包装结构原生可改，照片可换。

| 封面 | 代表内页 |
| --- | --- |
| [![折麦封面](showcase/portfolio/fold-oat/frame-1.jpg)](showcase/portfolio/fold-oat/fold-oat.pptx) | [![折麦代表内页](showcase/portfolio/fold-oat/frame-2.jpg)](showcase/portfolio/fold-oat/fold-oat.pptx) |

[下载可编辑 PPTX](showcase/portfolio/fold-oat/fold-oat.pptx) · [前四页](showcase/portfolio/fold-oat/spread-1.jpg) · [后四页](showcase/portfolio/fold-oat/spread-2.jpg) · [源稿与说明](showcase/portfolio/fold-oat/README.md)

### 02 岸线鲜食 · 高密度经营汇报（9 页）

从区域缺口追到店效、品类毛利、晚档损耗和续租决策。六张原生图表，116 项图表缓存与内嵌工作簿数据相符。模拟经营案例。

| 封面 | 代表内页 |
| --- | --- |
| [![岸线鲜食封面](showcase/portfolio/shoreline-ops/frame-1.jpg)](showcase/portfolio/shoreline-ops/shoreline-ops.pptx) | [![岸线鲜食代表内页](showcase/portfolio/shoreline-ops/frame-2.jpg)](showcase/portfolio/shoreline-ops/shoreline-ops.pptx) |

[下载可编辑 PPTX](showcase/portfolio/shoreline-ops/shoreline-ops.pptx) · [整套预览](showcase/portfolio/shoreline-ops/spread.jpg) · [源稿与说明](showcase/portfolio/shoreline-ops/README.md)

### 03 稀疏观测 · 科研论文汇报（8 页）

同一缺失比例下比较两种缺失形态与三种重建法。包含三张原生图表、八页讲者备注和 960 条可复算的合成记录。

| 封面 | 代表内页 |
| --- | --- |
| [![稀疏观测封面](showcase/portfolio/signal-research/frame-1.jpg)](showcase/portfolio/signal-research/signal-research.pptx) | [![稀疏观测代表内页](showcase/portfolio/signal-research/frame-2.jpg)](showcase/portfolio/signal-research/signal-research.pptx) |

[下载可编辑 PPTX](showcase/portfolio/signal-research/signal-research.pptx) · [整套预览](showcase/portfolio/signal-research/spread.jpg) · [源稿与说明](showcase/portfolio/signal-research/README.md)

### 04 雨停以后 · 城市编辑提案（9 页）

用地图、地上地下剖面、晴雨切换和六周试点，把雨洪空间提案画成可审议的计划。全篇原生矢量。

| 封面 | 代表内页 |
| --- | --- |
| [![雨停以后封面](showcase/portfolio/rain-street/frame-1.jpg)](showcase/portfolio/rain-street/rain-street.pptx) | [![雨停以后代表内页](showcase/portfolio/rain-street/frame-2.jpg)](showcase/portfolio/rain-street/rain-street.pptx) |

[下载可编辑 PPTX](showcase/portfolio/rain-street/rain-street.pptx) · [整套预览](showcase/portfolio/rain-street/spread.jpg) · [源稿与说明](showcase/portfolio/rain-street/README.md)


以上是演示作品。所有预览均来自 PowerPoint 实渲，可下载原稿。模拟数据和虚构品牌在各案例注明。

## 你给什么，我会产出什么

| 工作 | 要看见的效果 | 本来就能改的东西 |
| --- | --- | --- |
| 品牌提案 | 主视觉、识别规则、物料与推广计划由同一创意贯穿 | 标题、文字、形状、图文关系；摄影独立可换 |
| 高密度经营分析 | 先做业务判断、再排图表；完整写到要拍板什么 | 原生表格、形状、带嵌入数据的图表 |
| 科研与论文汇报 | 研究问题、方法、实验证据、限制与下一步 | 图例、实验结构、图表与可替换论文图 |
| 参照图或旧稿改版 | 按主体比例、字形、裁切、读序对齐实渲 | 原生对象优先。保留独立图像来源 |

## 安装

适用于支持 SKILL.md 的 Agent。PPTX 构建需要 Python 3.10+；要做实际 Office 验收，还需要能打开 PowerPoint 的环境。

```sh
git clone https://github.com/jigongxian900-dotcom/ornn-ppt.git .agents/skills/jee-ppt
```

Claude Code 安装到 `.claude/skills/jee-ppt`。打开新会话，使用 `$jee-ppt` 或 `/jee-ppt`。环境准备、旧快照和字体说明见 [INSTALL.md](INSTALL.md)。

## 第一次使用

1. 发主题、材料、读者和页数。若是经营分析，再给数据口径；若有参考，说清是照着做还是只学视觉语言。
2. 让 Jee PPT 先给代表页。看最密一页和最疏一页是不是同一套，同时能一眼找到重点。
3. 拿到 PPTX 后清楚知道哪里能改。改一个标题；右击原生图选「编辑数据」，保存重开核对。

> 用 $jee-ppt 做一份给区域负责人的月度复盘。先用我给的数据写判断，再从缺口、趋势和经营动作组织整套。交 PowerPoint 原生可编辑稿，先给最密的一页实渲核对。

有参考图时，背景与资料图作为可换资产，文字、图表和形状直接在 PPT 中构建。[看同页原生复刻的证据](showcase/field-notes/README.md)。

## 早期短例

想先看四页研究、图文与经营短例，可从 [基础示例](showcase/jee-ppt/README.md) 下载。

## 版本与范围

公开版 0.34.10 加入整页设计和单页可编辑还原。用 Oil Slide 的设计基线先生图。选定构图后拆层到 HTML 或 PPTX，有纹理和密表的参考图可以用已安装的 SlideMuse。标题形态靠笔势、纹理构成时，可用独立透明图层，正文仍能直接编辑。[看完整工作流](references/image-first-workflow.md)

原有公开作品和早期快照可分别按本页作品集和 [安装说明](INSTALL.md) 获取。公开作品的再使用按各自来源和许可执行。
