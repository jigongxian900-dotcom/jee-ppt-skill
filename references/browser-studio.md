# 浏览器制作工作台

用户要求在 Agent 浏览器里制作、逐步查看、选择灵感或审稿时，先打开这个入口。工作台复用结构化母稿和现有 PowerPoint 导出链，不另建一套演示文件格式。

## 开始

已有项目：

```powershell
python scripts/jee_studio.py --project <项目目录>
```

从现有结构化母稿初始化：

```powershell
python scripts/jee_studio.py --project <项目目录> --init-source source.json --init-renders deliver
```

在同一机器的 Agent 浏览器打开终端显示的地址（默认 http://127.0.0.1:8769/）。服务只监听回环地址；项目素材留在本机。源稿、版本预览、导出均限定在项目目录；先按现有流程制备母稿及风格候选。只有当前工作台未连接时才启动；可用 --port 给测试副本单独留状态。

## 从需求到导出

1. **需求**：保存受众、用途、交付和当次视觉偏好。按题材定素材；要求避开米白时，给数据正文使用真白、冷白，或选满足对比度的明确彩底。
2. **灵感**：根据项目内容先形成自己的画面构想。用户给了参考或明确要求对标时，再用[本地索引](../assets/inspiration-library.html)查看原件，按行业、风格和页型筛选后把选中参考写入项目。作品优先显示真实缩略图，外部原站入口注明来源。
3. **大纲**：浏览并编辑标题链。改分析正文、数字或图表时，Agent 先按该页职责修改结构化母稿。用户修改标题或母稿更新时，重新生成。 
4. **视觉方向**：浏览实际候选版本并选择生产主稿，历史稿只作对照。更换方向后复审密页和章节转场。
5. **预览**：点击实渲，等待 PowerPoint 复开报告，逐页比对当前版本与历史版。渲染失败时修源后重试；预览图不能替代原生可编辑文件。
6. **审稿**：用户在页上保存批注，Agent 按任务单和页 ID 修改并回到实渲；用户确认当前修订。批注页无法直接确认。
7. **导出**：下载审稿任务单，或在当前修订全部通过后导出 PPTX 与 HTML。界面不替用户确认，不开放任意本地命令。

大纲页的来源类型读取母稿 `sources[来源ID].scope`。内部资料用 `private`，公开资料用 `public`，品牌草案用 `concept`，模拟数据用 `demo`。一页引用多种来源时，工作台并列显示相应类型。没有明确类型的旧母稿显示「来源未分类」，原 `demo` 来源 ID 仍识别为模拟数据。

## 免费 PPT 灵感索引

用 [Wikimedia 开放许可真实演示](https://commons.wikimedia.org/wiki/File:FY2024_Annual_Plan_Summary_Slides_English.pdf) 学运营与预算叙事，用 [Cue Slides 开放部分](https://github.com/Sophon-LLC/awesome-slide-templates#open-decks) 学图版，用 [Decklet](https://github.com/grunion-ai/decklet) 学 HTML 版式。区分真实报告和占位模板；公共条目留作者、来源、许可。本流程不依赖付费 MCP 或网站 UI 素材。

1. 在工作台的灵感页按行业、风格、页型筛选。需要自有样本时先把选定 PPTX 导出 PDF，再运行 `python scripts/jee_ppt_index_pdf.py --project <项目目录> --spec <导入清单.json>`。清单是数组，每项填 id、file、title、topic、style、purpose、desc、pages；导入器用 pypdfium2/Pillow。默认导入为私有，使用 open 时填 url、author、license、license_url。
2. Agent 走本地 stdio：`python scripts/jee_ppt_inspiration_mcp.py --project <项目目录>`。先 search_slides，再 get_slide_reference 或 list_deck_pages。只读已登记的内容；本机有预览的条目返回 PNG，公开链接型条目跳到作者原作。私有原件默认不经 MCP 返回。
3. 使用指定参考时，取同职责的内页，观察层级、视线起点、主证据位置和整套节奏。用当前业务数据独立落版，在连续页里让证据关系决定构图变化，再用实际导出复查。

