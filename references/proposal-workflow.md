# 从提案母稿到现场讲解

完整商业提案、需要母稿审阅或双屏讲解时读本页。单张改版沿用场景制作入口。只启用项目实际需要的确认点和交付格式。

## 制作顺序

1. **定决策。** 核准听众、需要作出的决定、约束、现有证据和素材授权。只问会改变策略且资料无法补齐的关键问题。按[跨页接力](04-叙事与幽灵稿.md#跨页接力)写各章要回答的问题、前章交出的证据以及下一章接住的判断。再给每页分配稳定 ID。
2. **母稿审阅。** 用[本地母稿工作台](#母稿工作台)改标题、上屏内容和讲稿。对确定的判断或文字用选区批注、回复和核对。页面与章节确认绑定源内容，修改后的页面及所属章回到待确认。正式内容冻结后，按已批准版本制作与校验。
3. **校准视觉。** [图像与精确内容](visual-gen.md)同时起稿。先实看封面和信息最密的内页，在原稿中记录材质、主色职责、版式、真实数据、最长文字和品牌保护区，确认后把共用决定固定为当章样式。图像、文字、图形、数据各自选择能兑现编辑要求的载体。
4. **逐页生产及审阅。** 每页按稳定 ID 做源稿和实际渲染。用[逐页看稿](autonomous-design-loop.md#showme-逐页改稿)定位问题及目标位置，修订后只更新受影响页。需要独立视觉评审时按[真实渲染检查](07-验收与修改.md)绑定评审对象。核对原生 PPTX 可编辑项与画面，按[生产治理](production-governance.md)记录批准和交付条件。
5. **放映与交付。** 用最终页序检查讲稿。按请求出原生 PPTX、审定截图或离线 HTML。现场演讲可加[双窗口讲解](#离线双窗口讲解)，通读投屏终态、动效关闭与前后翻页。最终版 PPTX 走 PowerPoint 保存重开。源文件和审阅记录随约定交接。

## 跨阶段沿用项目决定

项目跨轮或分工时，把已确认的用途、内容口径、设计取舍及交付要求放入项目 JSON 的 `decisions`。每条记 `id`、可执行的 `text`、用户答复所在的 `source` 和 `status`。指定 `stages` 为相关阶段，省略时适用全流程。局部决定加稳定页 ID `page`。见[示例](../examples/project-workflow.example.json)。

- 进阶段时调用 `python scripts/project_decisions.py project.json --stage design --page P03`。阶段依次为 `brief` 接题、`content` 内容、`design` 构图、`build` 制作、`review` 审阅、`handoff` 交付。先把读到的决定用在当前页面，再做本阶段取舍。
- 用户后期调整时用相同 `id` 和作用范围追加 `confirmed` 记录。当前阶段适用的单页决定优先于同 ID 的整稿决定。`proposed` 留给候选，`withdrawn` 撤下同 ID、同范围的记录。修改后更新涉及的原稿及输出，按需要复核原生编辑、导出或放映。
- 决定留在本项目。跨题适用的设计方法按[经验复验](self-evolution.md)沉淀。用户采用了什么、这版是否获批，分别查决定记录和[审阅记录](autonomous-design-loop.md#showme-逐页改稿)。

阶段回读和随时记录的做法参考 [Slide Maker 6.3.0](https://github.com/addsumtech/slides_maker/releases/tag/v6.3.0)。

## 母稿工作台

启动 `python scripts/proposal_workbench.py <母稿.json>`，打开它打印的本机地址。母稿为 `slide-master/manuscript-v1`，需要 `project_id`、`title`、`owner`、`chapters`。每章有 `id`、`title`、`pages`，每页有 `id`、`title`、`body`、`notes`。所有 ID 在项目内唯一。

保存修改写回所选母稿文件，同时留存本地编辑前的内容。工作台可读取同文件的外部更改，提交冲突时保留浏览器输入。选中文字后新增批注。回复、核对及确认分别操作。标题链用于连读，观众视图仅显示上屏文案。逐章确认或所在章所有页分别确认后，方可下载冻结母稿。用 `workflow_gate.py <下载文件> --phase content` 核实其内容阶段记录和内容快照。看稿和母稿的审批对象分别是渲染图和内容版本。

确认由人执行。该工作台服务限定在本机浏览器，确认人来自当前项目设置。跨人或跨机构部署需另有身份验证和权限模型。演示样例使用隔离副本。

## 离线双窗口讲解

用 `enable_speaker_console.py <离线稿.html> <讲稿配置.json> --out <双屏.html> --report <节奏扫描.json>` 为现有演示添加演讲者窗口。顺序按投屏页，配置需要 `title` 和 `slides`。每页给 `id`、`title`、`notes: {zh,en}`，可提供相对路径 `preview` 与是否有有效动效的 `motion`。如已有逐对象核对的双语上屏，配置 `audience_languages: ["zh","en"]`，由演示页实现 `language(lang)` 和 `state().language`。

演示页提供 `window.slideMasterPresenter`，含零起点 `go(index)`、`step()`、`whole()`、`motion()` 和 `state(): {index,cue,motion}`。切页、更新讲解焦点或改变动效后发出 `sm-presenter-change`。页上用 `data-sm-console-actions` 指定开关插入位置，`data-sm-console-chrome` 标出投屏时可隐藏控件，`data-sm-console-shell` 标出主画面容器。预览和讲稿随稿内联，原演示需先自行满足离线要求。

实际打开两个窗口，检查两端翻页同步、当前与下一页预览、中文和英文讲稿切换、编辑保存与导出、计时、讲解焦点、净屏和静态回退。多页静态连续段由构建回执提示，评阅者按阅读目的判断节奏。双语讲稿与屏幕画面的本地化分别验收。

## 能力与验证入口

| 能力 | 现有入口 | 当前边界 |
|---|---|---|
| 关键决策访谈、策略与章节接口 | [任务契约](00-任务与表达契约.md) · [逐页蓝图](04-叙事与幽灵稿.md) | 当前由制作方按材料推进；按实际用户答复记录 |
| 母稿工作台、选中文字、回复与逐章确认 | [本地工作台](#母稿工作台) · [来源复核](content-review.md) | 本地协作。远程多人身份、飞书双向与历史编辑差分待验证 |
| 真实素材校准、产品身份、视觉样张 | [品牌设计](scenes/brand-visual.md) · [整页制作](whole-slide-direction.md) | 技术通过与长篇视觉水准分别判断 |
| HTML 像素校准、持续改图与原生形状 | [浏览器编辑](html-editing.md) · [PPTX 重建](visual-to-editable.md) | 编辑后需按实际格式重验 |
| 页面框选、改稿与画面确认 | [逐页审阅](autonomous-design-loop.md#showme-逐页改稿) | 可搬运审阅记录，真实团队协作待验 |
| 阶段门禁、证据、独立审阅、最终文件 | [生产治理](production-governance.md) · [交付证据](delivery-evidence.md) | 内容、视觉与用户批准各有证据 |
| 项目决定与可复用经验 | [按阶段回读](#跨阶段沿用项目决定) · [候选、复验与采纳](self-evolution.md) | 项目阶段由制作方调用，跨题经验按案例复验 |
| 静态、可编辑 PPTX 与 HTML 放映 | [格式交付](general-design-pipeline.md) | 矢量 PDF 的选字与保真随实际文件检查 |
| 双屏、计时、分步、双语讲稿 | [离线双窗口](#离线双窗口讲解) · [原生动效](native-motion.md) | 上屏中英随已录入文案切换。现场物理双屏、交互 3D、实景视频按项目验证 |

起飞以其[公开作品、功能说明和许可](https://github.com/chenxupeng1990-eng/qifei-proposal-skill)作外部参照。这里的本地工具、数据契约和界面由 Jee PPT 独立维护。完整替代需以真实提案从策略到现场演示的结果验证，逐项机器检查不能代替成品审阅。
