# 开炉 PPT / Slide Master

**参考图可以贴进 PowerPoint，也可以拆成真正能改的演示稿。开炉 PPT 做后者。**

<p align="center"><img alt="Field Notes：原始参考和 PowerPoint 可编辑实渲" src="showcase/field-notes/comparison-2up.jpg" width="100%"></p>

[看第一件作品](showcase/field-notes/README.md) · [下载可编辑 PPTX](showcase/field-notes/reconstructed.pptx) · [看三联实渲](showcase/field-notes/comparison-triptych.jpg) · [第一次使用](#第一次使用) · [English](README.en.md)

### 两种起稿方式

| 你已有的材料 | 开炉怎么做 |
|---|---|
| 一组内容，没有确定风格 | 先让同一页用不同的阅读顺序和视觉重点说话。选定代表页，再校准同一套的最疏页和最密页。 |
| 已有截图、PDF 或 PPTX 作为参考 | 先确定要保留的是版式语言还是指定页。锁住主次、图片比例、字形与证据关系，再并排验原图、浏览器和 PowerPoint 实渲。 |

### 作品 01 · FIELD NOTES

模拟湿地调查的一页。地形纹理做成独立可换的图片；左边的排印与右边的标签保留成原生文字，柱形图绑定内嵌工作簿。

![FIELD NOTES：PowerPoint 成品实渲](showcase/field-notes/office.png)

`01 原始参考 → 02 浏览器实渲 → 03 PowerPoint 实渲 → 04 修改标题并保存重开`

- **一个方向看三次。** 三根数据条共用左基线；实测 Office 相对参考的最大中心位移为 3.5 px，最大长度差 1 px（1600 × 900）。
- **文字不是烧在背景里。** 13 个原生文字对象、1 张可替换纹理、1 张原生图表和工作簿。标题在实际 PowerPoint 里修改、保存、关闭、重开后仍生效。
- **数据对上。** OOXML 审计比较的 7 个缓存／工作簿值一致。图外读数是独立文字，改工作簿后须同步更新，不宣称任意读数自动联动。

### 第一次使用

1. [下载样本 PPTX](showcase/field-notes/reconstructed.pptx) 和 [模拟数据](showcase/field-notes/source.json)。在 PowerPoint 修改标题，保存、关闭，再打开。
2. 改图时右击柱形图，选择“编辑数据”。另同步图右侧单独的读数，检查长短顺序和行中心。
3. 给能读取你参考文件的 Agent：`用 slide-master 按这张参考做一页。保留两行标题、背景的明暗分区、右侧同基线条形图。用我提供的数据。先给浏览器预览，再交可编辑 PPTX，并实际核对渲染。`
4. 想看浏览器演示，把 `showcase/field-notes/` 目录下载完整，本地打开 `index.html`，不要只下载单个 HTML 文件。

### 版本与验证范围

本仓库中的 Skill 仍是对外的较早快照（0.34.9 + 2026-11-13）。以上 **FIELD NOTES 是单独的作品和交付方法展示**，不是将工作区新版本上传，也不是对旧快照能力的认证。[快照安装说明](INSTALL.md) · [样例证据和复现](showcase/field-notes/README.md)

本案例使用原创纹理和虚构数据。方法参考：[OIL README 作品先行](https://github.com/oil-oil/beautify-github-readme) · [Lieflat 成品与目录的组织](https://github.com/larashero3-dotcom/lieflat-charts) · [Ref-to-PPTX 实渲核验](https://github.com/forguse/ref-to-pptx-skill)。未复用上游素材。

快照安装需要 Python 3.10+，依赖和可选外部服务设置请见 [INSTALL.md](INSTALL.md)。公开读取不代表已授予再许可或素材再分发权利；第三方依赖适用各自条款。
