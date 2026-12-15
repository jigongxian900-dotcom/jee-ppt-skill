# 整页起稿与生产交接

## 只让需要审美方向的任务停下来
- 新做整套正式 PPT：采用整页路线。既有页单点修订、改字、继承指定模板走原路径；密页以图表为主，不要求塞摄影。
- 读材料后定受众、要做的决定和证据。未知且会改变结果才问，带一个推荐。用同一份上屏文案比较视觉方案，避免用文案差异评审设计。
- 报告先用真实数据定图、刻度和信息排序，把正确图形作为绘图参考。先做开场及最难内页；定调要能覆盖实际场合的阅读距离、长标题和最复杂的关系。
- 用 [编译器](../scripts/compile_slide_prompt.py) 在 brief 中声明 `visual_route: whole_slide_v1`。提供首眼焦点、对齐与读序、全幅层次和字色。经营页附主图合同；不需要照片时让图承担画面。
- 选中的原图来自真实返回；原图、净板、裁切、文字和数据各有职责。后续稳定的是媒介、字阶和颜色职责，变化的是镜头、面积和内容关系。先半宽看主次，再全尺寸看读数。
- 批量制作沿用同一工作台和稳定页 ID；分批看整套缩略图的松紧变化和原尺寸最弱页。每个重点数据只排一次；必要说明在 notes/附录。

## 候选执行合同
在现有 project manifest 增量记录，不另建业务主稿。给 project 和制作 source 同时声明 `visual_route: whole_slide_v1`；project 的 `production_source_sha256` 指向制作 source 当版。每页仍沿用 `slide_id, content_sha256, design_version`，新增：
- `density` 1–5、`composition`（focal_point、alignment、layers、lettering）和 `page_role`；data 页附存档证据摘要 `evidence_sha256`。
- `design.calibration.samples_by_role` 把原有校准样张角色映射到真实页 ID；最高密度样张用 `dense-high`。独立模块用 `representative`。继承模块沿用父项目校准记录并复核特有数据页。
- `selected_visual` 记录 `kind: whole_slide`、相对 `path`、`sha256` 和 `approved`：by、record_id、image_sha256、content_sha256、evidence_sha256（数据页）、design_version。批准来自同一工作台的真实用户决定，不填模拟记录当正式批准。
- 数据原图同时记录 `plot_check`，绑定选中图及证据摘要，保存实测定位所得的 `samples`（字段见 verify_plot_measurements.py）；需零基线的页面在页记录 `axis_min_expected: 0`，并在回执记录 `axis_min_observed`。只在真实读到样张后登记测量，截断轴或比例错就回到该页。
- 指定生产入口：`python scripts/produce.py source.json --workflow-manifest project.json --out results`。生成内容/设计阶段分别可用已有 workflow_gate。缺难页或原图遭替换，在写入生产结果前停止。旧快改格式不要求重制其原有视觉。
- 新做可编辑 PPTX 先走[整页图与净板留证](image-first-release.md)，再执行上面的生产命令。看原图与同版 PowerPoint 实渲，有浏览器交付时另验 HTML。实际修改图表副本中被引用的数值、保存并重开，核读数、图形与随附数据后才说图表可改数。工作簿变了但图没变时退回修正。

## 数据密页：先锁数据，再生成整页
- 大纲同时确定本页结论、主图和图下证据。先按[证据图设计](scenes/chart-integration.md)从同一份数据生成比例正确的主图，再围绕主图定版面。把准确的图形与逐字稿作为[最难页整图试稿](image-first-release.md#最难页试稿与连续构图)的依据。先检查整图原稿中的图形、刻度、标签和每项决策限定。比例失真就返修原稿并留存问题。获准重建后再从相同数据绘制原生图。
- 原生瀑布图可在制作 source 对应页声明 `plot_authority: native_waterfall_v1`；运行 `python scripts/source_plot_proof.py source.json PAGE_ID CHART_ID chart.svg`，把输出的 JSON 和相对路径 `svg_path` 记为该 manifest 页的 `plot_proof`。其他类型仍走现有流程。控制合计需由证据读取，不拿同一串贡献自算值冒充独立对账。
- 原生图和实际预览共用数据。更改数值、颜色职责或图表位置后，从 source 重跑 SVG 并重新确认该页；保留已选背景和其余页面。预览锁定不能代替编辑数据、保存重开和整页审美评审。
### 正负混合图的首张可读样稿（rc.3）
- 先锁口径、正负、零轴与真实数据参考。数据密页也先生成带真实上屏文字和构图的完整视觉稿；图形未通过时修图或记录不通过，不把原生预览替换成首稿。
- 内部精确制图可用 python scripts/report_first_draft.py source.json --out 新目录 --render-office --engineering-preview；它只做工程验证，不能替代第一阶段。用户确认整页原图并要求可编辑后，再还原并核对图表与实体数据对象。
- 保留一个视觉主角。大区总览和渠道构成放辅助位；颜色用于指示异常，不替代公共尺度。较小的正值标签仍在零轴正侧。支持图不得盖住证据图。

## 经营页编辑式排版（rc.4）

1. 先确定读者要决定什么，以及一张主证据。比较看差异，趋势看变化，流程看先后。围绕证据构图而不是围绕等宽卡片。
2. 去掉底色和边框做一次快速检查。仍需通过对齐、邻近、字阶读出主次和分组；分隔线只在两项内容容易混淆时用。
3. 图片只承担可说清的作用：真实图可作为工作成果；示意图可识别场景，必须和证据区分；不把生成素材说成实拍。缺有用素材时仍把数据与文字排好。
4. 建立统一边距、栏宽与标题正文图注字阶。最多两种字体。用一个主色、一个强调色以及中性色，保持相同颜色表达同一业务角色。
5. 信息密度随页型变化，不平均分摊；用真实比例、符号、业务标签和有效限定逐项核对生成的图形。


## 证据定构图（rc.5）

先从材料选择一个值得报告的判断，再选一个去掉就损失阅读证据的视觉动作。例如：同一时间基准上对照先后，或用原成果截图中的真实界面解释怎样完成一个动作。先读材料，不把常见箭头、工作流程或故意抽象的“改法”当成用户现状。把设计主张写成只有这道题才成立的一句；如果换主题还讲得通，重选主证据，而不是换色。

- 正式新稿逐页启用 `editorial_mode: evidence_led_v1`（与现有 `visual_route: whole_slide_v1` 并用）。`editorial_direction` 写 `decision, topic_specific, relationship, composition_move, focal_proof, assertions, attachments`。主证据和论断逐字绑定 on_slide；论断标 `observed/plan/hypothesis/synthetic` 和依据。计划与假设还记录资格限定落在标题、分区还是本句。编译校验字段与记录存在，状态含义与业务真实性仍要读源核查。
- 对用户交来的成果截图，`received_evidence: true`；按原图附件顺序记录 `reference, role, function, placement`，role 用 `original_evidence`。编译回执单列原图摘要、位置和源文件；正式交付逐一核对原像与实图，不能把模型仿制界面发给用户。只准整页生图而又必须原样保存的项目，无法同时证明时，该图保留内部；可获准后选原像落位路线，并如实说明。
- 复杂比例图设 `geometry_required: true`，需要 `chart_geometry` 参考。若仍走纯整页生图，在真实生成后实量零轴、端点和系列，不用参考图通过冒充成稿通过。旧稿快改仍走原路。
- 先做一组开场、强证据内页、收束：共同网格和色纸，重心随证据变，不沿用同一个组件形状。内部不发样稿；每张先半宽盲读、再原尺寸查字数和证据，取最弱页为整组下限。比 OIL 时使用同输入、同一模型、等重试预算；审美、事实图表和素材完整分列。

- 多页正式新稿，将整套叙事和视觉系统写入现有 `--deck-style` 的 `editorial_system`：`reader_promise, type_scale, grid, emphasis, pages`。`pages` 按阅读顺序列 `id, role, claim, proof, composition`；后续页的 `builds_on` 写清它推进的上一页结论，保持与上一条 `claim` 一致；第 1 页用 `opening`。每个页 brief 填相同的 `page_id`、该页 `takeaway` 和逐字 `focal_proof`。用相同的版心、字号层级、强调语义控制整套一致性，依据叙事任务调整主证据的形态和布局。先编译抽查首尾与最密集页，再按真实输出判断。相同语义版式可复用。通过该校验只表示任务与文案对得上，不能代替审美评审。

### 新稿首视：先定题材场景与读数区

新做正式稿在 brief 添加 `first_draft_standard: contextual_v1` 和 `visual_context`，沿用整页路线。先锁内容与证据；再找能辨认这个对象、这项业务动作的两个以上现场特征。调研产物要进入真实生图请求，不能只写在资料目录或用“高级、干净”代替。可设图表为视觉主角，不强加照片。

- 通用字段：`mode, subject, composition_move, reading_zone, swap_test`。换行业或城市仍能原样使用时，换场景或重构图，不只改色。背景和正文分配光线、空间、反差；最密页也先留图表净区。
- `generated_context`：附 `cues`（2–4 项，每项 `detail, source, use`）及逐字清单中的 `caption`。线索映射到画面的具体位置或功能，生成场景与实拍和证据分开。
- `referenced_context`：在上项基础上用 `reference` 绑定实际附图；场景图不能冒充真实成果证据。用户原件仍走原件真值保护。
- `evidence_only`：例如公开统计密页、原件本身已足够定位对象。写 `no_scene_reason` 说明为什么背景会降低可读性，用具体证据关系决定画面，不加无关图。
- 前测看真实开场和最密页：两页保持字阶、色彩职责和场景连续性，构图随证据变。先固定全页视觉，再做保真还原；密图的数值比例沿原生路径核对，不能把整页生图当成数据真值。只交单页时不扩套。
- 首稿留实际图片和请求记录，未看图不宣称合格。旧稿局部编辑、复刻、已有指定样板不走此新增门槛。

### 仅按指定版本交付已选原图

用户只要原图或地址时直接给原图或路径，不另制 PPTX。确需打包图片版时，先读每页应有的报告类型、期间和原件内容，把确定的页位和原件摘要另存为独立 `revision_lock`；锁记录 `deck_revision` 和有序 `pages`，每页填 `slide_id`、`report_type`、`period`、`asset_sha256`。导出清单声明同一版本和锁文件，并在每页给相同前三项及 `image`、`title`。使用 `scripts/image_deck.py <manifest> --out <new-dir> --require-revision-lock`。冻结后不可扫描目录挑最新或用候选组装结果反向重写锁。报错按页修资产，不能只改标题或重算错图摘要。此校验保真与放置，不替代首次人工核对图中实际内容。
