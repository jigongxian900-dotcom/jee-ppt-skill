# 从听众的问题到整页画面

先回答四个问题。听众要作什么决定，什么事实足以改变它，这个差别能通过何种动作看见，余下空间让哪些字先被读到。

1. 圈出一句判断和一处主证据。例如第三周增加最多。核对全部四期，再让真实折线占据天空，风筝只负责引入视线。下一页解释增量来源，换成正上方切开的果实，准确扇区由数据重建。不能为了形似扭曲线段、顺序或角度。
2. 分清母图、实物和精确图形底稿的作用。母图负责身份、媒介和色温，景别由这页新增的事实决定。先定主物怎样接上证据，再写净区和排字。坐标留给内部核验。
3. 核实际提交的参考分工、整套风格、本页结论与主画面、版面与读序、逐字上屏稿、设计基线。普通 whole_slide_v1 现场稿有 jee_visual_preflight 时自动按六段组织，兼容旧读取器将逐字稿放最后。正式项目按下文登记母图和证据。
4. 原稿先查吸引力、连页节奏和融合感，再核字、数、顺序和暗示关系。选定整页之后才用 --backdrop-from 清掉文字和图表。检查实际渲染的标签、单位和编辑副本。

来源历史见 source-register.md。

正式新稿先走原有简报、大纲和母稿冻结。借鉴起飞的逐页前提、结论、证据、下页问题，不把策划笔记上屏。新启动的正式项目锁定 visual_prompt_policy。每页 brief 设置 visual_prompt_profile 为 oil_method_v2 并带 production_handoff；选择申报场合 live/report/brand，并填 oil_brief：slide_id、audience、viewing_context、physical_subject、visible_action、proof_relation、quiet_zone。受众明确不重问，不默认按发布会排工作汇报。

第一张在 oil_brief.style_dna 写 surface、temperature、ink、accent、medium、light、type。逐页六段固定，结尾使用本项目的 styles/jee-design-baseline.txt，保留已核业务口径、图形和身份约束。不把颜色值、字号和边距占比塞成模板。现场重视画面和动作；传阅页优先观点与证据，允许多图；品牌页按实物身份及品牌审计，先定结构再画。资料齐全不强行扩写无关氛围。风格未定且用户要比较，先做少量同题不同媒介校准样张，不换色冒充方向。沿用用户指定的选图和授权方式。内部试作可以择优，不能记作用户签批。

后续页使用已选第一张为排第一的实际参考，deck-style 带 master_image、anchor_slide_id、anchor_sha256、anchor_shot、style_dna 与既有 style；选了背景净板时作为第二张。后续页写独立的 shot_description 并切换镜头，沿用母图而不是上一张；若宿主不能传图，不把仅文字复述记作正式派生。用 compile_slide_prompt.py --request-record 留下实际提交的 prompt 与按序文件；实际调用之后把 generation.submitted_reference_sha256 按真实提交顺序登记（无参考填空数组），不能从计划回执复制声称已发。整体审阅同时看风格有无漂移、版式是否重复、照片/图标有无信息职责。只重生出问题的页，留存原始输出。程序核对记录及文件，不能独立证明图像服务理解了参考，也不能评判成图审美。

原图关系审核：日期、顺序、归组、因果和阈值均不得由生成器自行补齐。已冻结数量但未指定分配时用同排并列、无编号物件，不使用连续编号、时间轴或箭头暗示顺序。独立审稿人在选中原图的 first_draft_review.visible_relation_review 写 anchor（实际区域）、observation（图上实际关系）、unsupported（未冻结关系的列表，核实没有才填空）。不仅查文字，也查物件的位置、编号、箭头和流程。缺记录或列表非空均不得放行。此门禁验证审稿记录，不替代看图。


v2 正式汇报须写 report_plan：role（decision 或 explanation）、evidence（逐条 id、copy、job，copy 与已冻结 on_slide 完全相同）、visual_role（none/context/explains；explains 必带 scene_job）、encoding（direct_text 或 scaled）。决策页必须把 action 写进上屏原文。限制、门槛或停止条件登记为 boundary，必要时设置 boundary_required=true，保留原意与数值。未给出限制时省略该字段，不补免责声明。说明页不凭空制造决定。direct_text 不画定量形状；scaled 必带现有 chart_precision；多图额外沿用 design_due_diligence 的逐图尺度。独立审稿人在 report_content_review 填 evidence（每条 id 的实际位置）、visual_role、encoding、reading_observation；决策页另填 action_anchor，有实际限定时填 boundary_anchor。漏证据、错编码或比例不明不放行。v1 已冻结项目沿原版检查，不冒充 v2。
对正式汇报中多对象同口径的期间对比，若展示为表而全组共用同一门槛，写 report_plan.comparison_grid（columns 为对比列名，不包括对象名或共享门槛；rows 逐行 label + evidence_ids；shared_ref 指共享门槛的证据 id）。图表方案不套表格门槛，不为使用表而拆掉有价值的图。借鉴 OIL 的开放版面：总判断和共用说明脱离表头，时间列逐行对齐，注释退后；相邻图表与表同顶线，以留白分组而不套容器。不同页改变证据结构和视觉重心，不强制同款纸堆。
**数据净区不等于整页无场景。** 题材有辨识度、用户希望融合背景时默认选 context，不把表格修复退化为全页无物。样稿从题材原生物件或空间拿出一个视觉线索，和内容共底材、分区边界或留白；别做右侧贴图框，也不耽误数值阅读。填写 scene_integration（role=illustrative、motif、layout_link、light、quiet_area）；无可用题材线索、明确极简或场景确实妨碍阅读才选 none，真实图证仍走已有来源门禁。实图评审记录 scene_location、layout_link、quiet_area、same_light=true 和 unverified_readout=false。实图审稿填写 comparison_grid_review 的 aligned_periods、benchmark_outside_columns、no_empty_or_merged_value_cells、benchmark_location、row_location。若表旁并列一张精确图，登记 scaled_panel 指向独立图题的证据 id；实图还需 scaled_panel_count=1、scaled_panel_location，余下比较用排字，不新增未登记比例图。真实 L5 多图页走逐图尺度方案，不把单图限制扩展到整套。这些是实图人工/模型观察回执，不代表代码自动识别图像。新汇报建议为首稿结论登记 claim_support：单期用 current_only；确有延续判断用 same_series，区分同口径两期证据、对象和范围，两条证据分别登记 period 和相同的 comparison_scope（对象、指标、分母范围），不能用全局两期值给单站的“仍占”背书。校验只核登记，不证明事实或趋势成立；旧项目缺这项保留原提示。
