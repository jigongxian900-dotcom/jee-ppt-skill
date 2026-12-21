# Jee PPT 0.124.0

本版同步现行 0.124.0 的制作入口和工具改动。以所收副本和提交为准：本版自有技能源码采用 [PolyForm Noncommercial 1.0.0](LICENSE)，[商业授权与范围](COMMERCIAL.md)另列。历史快照、样例和[第三方许可](THIRD-PARTY-NOTICES.md)不追溯变更。

这是一份基于 0.124.0 的精选公开发行版。可以在当前仓库独立构建 HTML 和可编辑 PPTX；不包含工作区历史、个人学习记录或非公开项目素材。示例沿用仓库中标注的模拟数据与虚构品牌。

[本期作品与研究档案](docs/studio/) · [六类验证任务](evals/README.md) · [生产路线](references/production-lookup.md)

## 先做，再验

1. 按[安装步骤](INSTALL.md)生成四页示例。正文用原生对象保留；照片和纹理仍是图片。打开文件核对页序、文字与数据。
2. [连续页构图](references/scenes/projected-read.md)先问每页新增了什么，再用[共行图](references/scenes/chart-integration.md#共行图与实渲验证)对齐两期分子、分母和净变化。看实际投屏上能否找到导致改判的例外。
3. [原生折线和圆环](references/native-story-charts.md)保留图表与内嵌工作簿。改数后保存副本、重开、对比两份实渲。图外结论不随工作簿自动更新，需重新计算。分列图也可生成独立可编辑形状，但不是联动图表。
4. [从整页到可编辑成稿](references/image-first-release.md)先锁定原图、无字底板和文字，后核对改字、改数及实际实渲记录。脚本能核对材料与结果是否一致，不证明事实来源、审美或评审独立性。

## 兼容性

旧版外部图表加载入口已停用。选型使用本仓库的 `scripts/chart_select.py`，共行图使用 `scripts/visual_evidence_contract.py`，可编辑图表使用 `scripts/native_pptx.py` 与 `scripts/story_charts.py`。旧项目不要直接覆盖，先复制原稿，再核对每一步生成物。

浏览器探针可选，需 Node.js、Playwright 和本机 Chromium。仅在可信文件上运行。需要复跑 LibreOffice 双导出测试时，另装 `pypdfium2` 并将 `JEE_SOFFICE` 指向本机可执行文件。第三方渲染不代表 PowerPoint 原机结果。
