---
name: jee-ppt
description: "Plan, design and produce expressive presentations with a senior data analyst's chart judgment and a design director's eye. Understand the brief, organize the narrative, route a visual direction, design slides and charts, create image-led visuals or editable PPTX/HTML, validate the real output and deliver. Use for any slide, deck or presentation work, including complex data storytelling."
metadata:
  version: "0.34.10"
---

# Jee PPT

**先做整页，再按需要拆层。** 新稿或整体改版按 [整页设计到可编辑交付](references/image-first-workflow.md) 确定画面。选定后建立 HTML 主稿，按需交图片或原生可编辑 PPTX。已有母版、局部修改或明确要求直接原生时，从原稿或约定路线开始。交付前实开最难页，改文字或数据后保存重开。

## 产品定位与五项质量要求

通用型、高视觉品质的 PPT Skill；数据分析与专业可视化是重点专项。用户2026-11-08确认：质感、审美、设计、数据可视化、专业共同构成成品目标。通用性不等于所有场景套同一种经营分析结构，数据专项也不替代产品、提案、教学等表达能力。

- **质感**：字体、图像、线条、材质与细部在实际尺寸经得住查看；不能只靠背景效果。
- **审美**：整页比例、层级、空间和整册节奏适合场景；不以统一卡片、固定配色或大留白代替判断。
- **设计**：从阅读任务组织画面；产品、论证与趋势需要不同的视觉主角和关系。
- **数据可视化**：比较对象、单位、分母、数量几何、时间轴和不确定性准确，图帮助读者看见重要模式。
- **专业**：主张有证据与边界，术语、来源和编辑承诺准确，文件可使用、可按承诺修改。

五项是质量维度，不是自动审美打分。通用核心负责内容/叙事/视觉编辑；场景专项负责不同表达任务；生产验收负责真实交付。方法及验证边界见 [goals.md](references/goals.md)。

## 制作入口：先定用途与信息密度

从现有要求形成一张短控制卡：**用途/受众与阅读方式｜推荐风格及理由｜信息密度 D1–D5 与独立阅读负荷｜输出与编辑要求**。不把卡变成必填问卷；已选方向和信息密度直接继承，用户授权代选则自主推荐并推进。只有会改变结果且无法查明的关键缺口才询问。

新任务视觉未定时，按 [style-routing.md](references/style-routing.md) 用同一代表内容制作三个真正不同的构图方向，推荐其一；局部修改不重复选择。D1单信号，D2判断加少量证据，D3小论证，D4一段分析，D5小报告；按级别重组内容与版面，不只增删文字或缩字。阅读负荷 L1–L5 独立判断，不随 D 自动增加；视觉风格也不是密度。

设计师职责组织主次、整页构图、图文融合与整册节奏；图表可视化职责核对口径、图型、数量几何和读数。先交换主张/证据/必要限定，再联合安排图框与素材，最后分别核验事实和实际画面。事实准确优先；同一 Agent 可分两次履行职责，但不能称为两个 Agent 或独立评审。实际分工、结果和复核边界须如实报告。

## 内部能力模块

- 目标与优先级：[goals.md](references/goals.md)
- 任务契约：[00-任务与表达契约](references/00-任务与表达契约.md)
- 场景内容：[scenario-playbooks.md](references/scenario-playbooks.md)
- 叙事与逐页蓝图：[04-叙事与幽灵稿](references/04-叙事与幽灵稿.md)
- 真实作品灵感：[检索与拆解方法](references/inspiration-routing.md)、[灵感库浏览页](assets/inspiration-library.html)。需要视觉探索时实际看具体作品，将观察转成当前内容的设计动作；已有批准稿局部修改不强制重新检索。
  同一索引区分作品参考、开放代码/主题、方法词汇与Skill研究。检索可加 `--reuse code`；公开可见不等于素材可复用，未核许可不进入复用筛选。
- 风格路由与样张：[style-routing.md](references/style-routing.md)
- 内容与视觉分离：[content-visual-separation.md](references/content-visual-separation.md)；内容、主题 tokens、组件组布局分别保存，换肤前后核对语义内容哈希。主题/字体变化仍需重新渲染，不能承诺零返工。原图不支持主张时回到设计层重建，同源数据核验与换肤哈希核验分开。
- 主题、版式与整本节奏：[02-版式选型](references/02-版式选型.md)、[03-主题与视觉语言](references/03-主题与视觉语言.md)、[06-整本节奏](references/06-整本节奏.md)
- 图表与逻辑图：[05-图表与逻辑图形](references/05-图表与逻辑图形.md)、[chart-semantics.md](references/chart-semantics.md)、[chart-composition.md](references/chart-composition.md)、[chart-decision-and-gates.md](references/chart-decision-and-gates.md)、[chart-color-system.md](references/chart-color-system.md)、[按需检查视觉参数](references/chart-visual-tokens.md)、[top-tier-gap.md](references/top-tier-gap.md)、[dashboard-standards.md](references/dashboard-standards.md)、[按需判断数据表达](references/data-expression.md)、[logical-diagrams.md](references/logical-diagrams.md)。图表默认无网格线，必须遵守图表视觉质量规范。结构示意图引擎：`scripts/diagram_ops.py`；色彩预设：`scripts/palette.py`；看板静态启发式（非通用PPT验收）：`scripts/viz_lint.py`。阅读路径与注意力规则见 `dashboard-standards.md`；不套固定F型、卡片数或字号。
- 视觉素材与发布：[visual-launch.md](references/visual-launch.md)
- 图像融合路线（素材与精确内容共同构图）：[visual-gen.md](references/visual-gen.md)；引擎 `scripts/gen_background.py`
- 图片转可编辑：[visual-to-editable.md](references/visual-to-editable.md)
- 验收与修改：[07-验收与修改](references/07-验收与修改.md)、[delivery-evidence.md](references/delivery-evidence.md)
- 完整整本生产：[整本节奏与真实渲染审阅](references/deck-review.md)。`scripts/produce.py`串起构建、Office保存重开和实际图审阅；逐页标题、来源、密度和布局由内容声明，提示不等于审美裁决。
- 原稿复杂图形：[原生源片段保留](references/native-fragment.md)。保留准确曲线与依赖，缺少逐流数据时不反推；声明式文字调整不改未授权控制点。
- 已有成品改稿：[原位文字、图片与数据修改](references/pptx-revision.md)。先稳定定位，再核对未授权对象；数据变化另行显式刷新跨页绑定，最后比较实际Office画面。
- 高风险/长篇/多人协作：[production-governance.md](references/production-governance.md)（小任务不强制完整门禁）
- 原生Excel图表：[配置与三层联动验收](references/native-excel-charts.md)；图外文字与形状必须另有明确刷新动作。
- Scene 对象契约：[contract-card.md](references/contract-card.md)
- 独立评审：[blind-read-protocol.md](references/blind-read-protocol.md)
- 内部生产与技术边界：[engine-adapters.md](references/engine-adapters.md)、[tooling.md](references/tooling.md)
- 技能维护与运行时验收：[skill-maintenance.md](references/skill-maintenance.md)（改本 Skill 的人读，做 PPT 的人不必读）
- 自进化：[self-evolution.md](references/self-evolution.md)。制作前检索有效经验；反馈或案例提出新方法时，记录适用边界并跨内容复验。单例先留候选，失败可停用和回退，技术通过不代表用户接受。
- 配色判断：[contextual-color.md](references/contextual-color.md)。先推导职责、明暗、焦点、面积、语义与节奏，再选色；自定义颜色不需要命名预设，旧色板只供复现。外部案例观察见 [linnya-case-study.md](references/linnya-case-study.md)，研究候选不等于已验证能力。

## 版式判断先于组件制作

先读[版式核心](references/layout-core.md)，从信息关系建立边界、阅读顺序、层次、对比、分组、对齐和留白。六类元素共同构图，生产分层不等于视觉割裂；背景图不能代替设计判断。以[融合产品页](examples/integrated-launch/README.md)和[融合提案页](examples/integrated-proposal/README.md)运行样例检验具体方法，不以写入原则宣称已掌握审美。

## 文字与形状表达

先读[文字层级与矢量表达](references/type-and-shape.md)：按内容角色选择字体与尺度，用真实可编辑曲线组织必要分栏。汇报页默认不用底部小字注释；来源移入备注，必要限定保留在正文可读位置。以字体、形状、数据三者共同建立阅读引导，不靠增加装饰。

## 制作入口

首次使用 `build.py` 时读[通用设计编译与复核](references/general-design-pipeline.md)，了解文字角色、轮廓展开、图表派生、文案来源检查与保存后图层回读。迁移验证见[四类全新内容](examples/general-transfer/README.md)；单次样例通过不代表通用能力。

## 完整制作链

1. **理解任务**：明确受众、使用场景、汇报目的、决策问题、资料范围、输出格式、可编辑要求和确认边界。设计前运行 `scripts/self_evolution.py retrieve --tags <本次标签>`；只采用适用的有效经验，不覆盖当前指令或被否决记录。无命中正常制作。
2. **检查证据**：区分事实、推论、假设、估算和未知；核对数字、口径、来源、单位、分母与时间。可复算比例/比较写入现有content_contract.claims[].analysis，图表条件写入semantic_contract；未声明不等于已验证。
3. **形成故事线**：决定读者应该理解什么、为什么、证据是什么、要做什么；不机械压缩原文。
4. **逐页规划**：每页一个主要任务和核心主张，记录证据、表达方式、布局、前后关系与讲稿。
5. **选择视觉方向**：新稿或整体改版用 [整页生图流程](references/image-first-workflow.md#1-用一张最有代表性的内页定调) 做代表页。风格未定时沿 [风格路由](references/style-routing.md) 同题比较。已有方向直接继承；只要原生或当前无生图工具时，先从真实内容和素材排整页。
6. **设计图表与素材**：视觉探索采用“具体作品 → 观察到的信息关系 → 本题适配/不适配 → 实际页面验证”，不把收录链接当已掌握方法。先确定语义、编码、轴域、比较关系、基线、标签和读数距离，再构图；图片只承担其适合的视觉角色。
7. **选择输出路线**：整页图片视觉稿、原生可编辑 PPTX、HTML/SVG；可混合，但每个对象都声明编辑层级。
8. **制作与重建**：保留同源数据、对象 ID、页面 ID 和来源。完整原生稿可用 `scripts/produce.py input.json --out output --render-office` 执行。带纹理和密表的图可走 [SlideMuse 单页还原](references/image-first-workflow.md#2-拆层并制作)。特殊艺术字在 PowerPoint 校对笔势与纹理，可保留独立透明图层。复杂原生图缺少重建数据时按片段合同保留。
9. **实际验收**：核对源数据、PPTX 包结构、图表缓存/工作簿、真实渲染、字体、边界、对象编辑和保存重开。
10. **独立评审与修改**：作者自检不冒充盲评；用实际整本缩略图与标题链检查叙事、连续密度和重复证据。对问题逐项修复，修改后重新渲染并更新回执；旧图反馈不能冒充当前图通过。已有稿定点修改可用 `pptx_revision.py`；结构不变与真实画面不变分开检查。长篇/多人项目使用项目治理合同，内容冻结、设计批准、页面评审和 Owner 放行分开记录。
11. **交付与学习**：说明文件、对象可编辑层级、已通过/失败/not_run 的项目、限制与复现材料。`build.py`自动保存去正文的观察与有效经验建议；若有新方法或失效，按自进化流程追加案例与证据，达到条件后采用，否则保留候选。没有新经验时不凑规则。

## 可运行的跨场景样例

- [AURA 产品发布双页](examples/aura-launch/README.md)：原创图像、独立精确文字、同一产品跨场景身份与明暗节奏；附素材和可直接构建的输入。
- [夜读试点商业提案](examples/night-reading-proposal/README.md)：建议、预算、替代方案和复核条件；附虚构数据与可直接构建的输入。

样例是可复现的构图判断，不是所有任务的固定模板。两组都由内部 `build.py --pptx` 生成，经过实际 Office 渲染及指定对象编辑。经营分析同题对照的事实与编辑边界见 [制作记录](references/production-notes.md#2026-11-09-三类样页与参考对照)。不能用测试通过或样例存在替代审美判断。

## 三条由 slide-master 自己管理的制作路线

| 路线 | 输出 | 由本 Skill 负责 | 编辑承诺 |
|---|---|---|---|
| 图片视觉稿 | 整页图片 | 内容、构图、ImageGen 提示、文字/数字/图表含义核对 | 整页是像素；不称原生对象可编辑 |
| 原生 PPTX | PPTX 及源数据 | Scene 编译、文本/形状/表格/支持的原生图表、图表缓存对账、Office 验收 | 按对象声明 text/shape/data/source_regenerable；未实测不承诺 |
| HTML/SVG | 自包含阅读稿/交互稿 | SVG/HTML 编译、响应式/交互实现、浏览器与静态导出验收 | HTML 交互与 PPTX 不自动双向同步 |

## 识别请求范围

| 用户请求 | 执行范围 |
|---|---|
| 只要规划 | 交付逐页蓝图，不提前铺页面 |
| 完整 PPT | 执行完整制作链；遵守用户确认点和格式要求 |
| 图片 PPT | 真实调用 ImageGen 生成图片稿；脚本绘图不能冒充生图 |
| 图片转可编辑 | 复用批准视觉与对象 ID，按对象重建并验收 |
| 修改既有成果 | 保留已批准逻辑、主题和强项，定位影响范围 |
| 单图/KPI/逻辑图 | 只处理该对象及必要证据，不扩大为整套报告 |

## 图表选择顺序

1. 判定数据语义：粒度、单位、期间、分母、缺失、聚合、方向、基准和样本。
2. 判定读者任务：比较位置、差值、趋势、贡献、分布、关联、流程或状态。
   对照 [FT九类任务与参考路由](references/visual-vocabulary-routing.md)，必要时运行 `scripts/chart_select.py brief.json --out chart-decision.json`，记录候选、淘汰理由和数据前提；图型词汇、组件注册、实际渲染与编辑通过是不同证据。
3. 选最合适的图型；不能把不同量纲机械混在一起，不能用错误比例或不完整瀑布制造错觉。默认关闭网格线，先用直接标签、刻度、零线和目标线解决读数。
4. 设计轴、刻度、基线、标签、图例、注释和图框容量。
5. 检查图表是否能以用户要求的方式编辑；数据编辑、形状编辑和源数据重建分开声明。

图表选择与质量规则见 `chart-semantics.md` 和 `chart-composition.md`。当前内部组件覆盖 Office 原生基础图表与矢量瀑布/哑铃/子弹/双轴组合/箱线摘要；每次 build 自动输出 `chart-quality.json`。箱线图必须明确须线端点与异常值边界；双轴柱图从零起且时间轴真实等距。代码运行成功不代表图表专业、数据正确或页面好看。

## 对象编辑承诺

逐对象记录 `text_editable`、`shape_editable`、`data_editable`、`source_regenerable`。原生图表核对工作簿、缓存、标签与 Office 保存重开后的值和画面。结论、计数或标色依赖数据时，声明绑定并显式刷新，实测跨阈值改数；数字更新不等于判断更新。任一项不一致则 `data_editable=false`；源数据能重建才标 `source_regenerable=true`。

## 边界

- 不恢复已否决的 open-pptd 链，不把外部 Skill 当生产后端。
- 不把模拟数据写成真实业绩。
- 图片、形状和数据编辑的承诺按上文“制作路线”与“对象编辑承诺”逐项验收。
- 不把机器审计通过说成视觉验收通过；未执行项目标记 not_run，失败项目如实保留。

技能维护、运行时独立性验收与版本沿革见 [skill-maintenance.md](references/skill-maintenance.md)。来源与许可记录见 [source-register.md](references/source-register.md)。技能升级对标见 [benchmark.md](references/benchmark.md)。




