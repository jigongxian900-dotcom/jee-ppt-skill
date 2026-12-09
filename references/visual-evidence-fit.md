# 首稿选图、证据与放行
1. 冻结读者决策、结论及每个证据图要回答的不同问题；排除同一数字多次表达。敏感限定语做逐字上屏项，不由读者猜。
2. 内容证据、真实素材、题材气氛分开。比较至少两个真正不同的画面：视点、主体、裁切、在数据区的冲突。真实素材按要求原样；没原图的场景只能作氛围，不能是事实。
3. 先分一主与旁证，再定边缘。边缘题材有一个具体物件和明确裁切，不把整张底变现场图，也不把气氛去成白板。别给模型冲突的第二套描述。
4. 一张有字整页先行。两版探索必须使用同一内容；正式同题比较按相同首稿次数，不选最好一次。不把设计参考和数据来源混用。
5. 当 `design_due_diligence` 启用且为 L5，主图、所有副图都必须有量尺或真实非定量例外。查看原图量取后，用同一组轴核每个登记值。半幅读序、题材清晰、证据完整和内容精度单列；不能平均。
6. 只有用户认可视觉、要求可编辑才重建。没有通过就回到对应阶段，不交正式样稿。单测过关不能替代视觉验证或真实 PowerPoint 验收。

## 场景、主图与器物要共同组成页面

- 先指定一个读者任务和一个第一眼。资金/经营页先看结论或关键差距，再找支撑原值，其他证据不平分画幅。展陈页先看主体真实可见的特征，再沿构图完成观察，不必做成图表报告。
- 让选中的素材承担职责：用轮廓或光影做分区/读序，用表面局部说明材质，用场景定位业务，或让图表自己承载画面。做一次移除测试：如果去掉素材不损失任何定位、判断或读序，删除或降级它；净区不可牺牲。不要用同样宽的照片与证据块拼成两张图。
- 物件为主时，指定可见区别、光向和跨页不变的身份。例如变焦或切换观察角度，不能发明纹理、接口、标志。让构图走向、位置、明暗和正确落点形成观察顺序；遮住注释再检查。真实原件没有授权不得重画。
- 新做正式稿时，构图及精准读数相关页把这些选择填入 `page_integration`（`policy: page_integration_v1`）：`reader_job`、唯一 `focus`、`read_path`（第一项为 focus）、`role`（structure/evidence/context/evidence_only）、`carrier`、`join`、`after_removal`；主体页 `subject_dominant: true` 并配 `material.surface/light/identity`。用 `allowed_actions` 明确该页冻结的执行文案，无动作则填空数组，防止把观察对象写成执行对象。
- 真实原图验收新增独立记录：半宽检查 `focus_without_labels`、`visible_path`，原尺寸检查 `functional_scene_join`、有材质要求时检查 `subject_surface_and_light`。有动作约束的页，在 `actual_visible_action_scope` 下确认上屏范围，另在评审记录的 `observed_action_copy` 逐条转录实际动作语句（零则空数组），含所有页眉、页脚和小字。观察没做不能仅抄冻结文案造记录。测试和评分不能替代真图。

### 等格长度图
当同尺长度是结论证据，在 chart_precision 或对应 scale_groups 条目登记 equal_lattice: {segments:10, anchor_ids:[track_start,track_mid,track_end]}，同时保留 axis_visibility:hidden、ticks:[0,5,10]、scale_anchors:{track_start:0,track_mid:5,track_end:10} 及冻结 values/tolerance。区间端点和内部参照必须可辨，可用轨道或公共短标，无需印满刻度；不能用数据点充当自己的基准。目标线可用 equal_lattice.thresholds 登记，通过 thresholds_px 量测独立短线和每条柱是否在正确的一侧。成图记录独立 anchor_evidence 和 anchors_px、各段 origins_px/marks_px。先核尺度和共用零点，再核读数。绘图区不够宽、证据不独立或任一端点超差，保留首出原图，只能重新整页生图或暂不放行，不贴图补数、不转可编辑绕开。等格并非所有场景通用，只用于能承载同尺长度判读的图。

### 数字事实要按角色和位置复核
数量风险高的页面可在 page_integration 开启 numeric_claim_audit。approved 的每项登记 surface(copy/chart/prop)、role(actual/target/threshold/activity/qualifier/derived/scale)、实际可见 text、可见限定 context 和其同一条完整 frozen_copy。保持精确数值、符号、单位和对象；一个合法数字不能改成另一角色，更不能为场景另造标准、仪表读数或业务限定。必要的纯编号或页码提前写入冻结文案，才可登记 allowed_incidental，role 只能为 identifier 或 folio。没提供的场景数字留空或避开，不因追求真实感新增。
审阅需记录 numeric_surface_scan 的 copy、chart、prop 三处检查依据。observed_numeric_claims 各项独立转记实际 surface、role、text、context 和 location；编号、页码再写 incidental_reason。标题、页脚、目标线及背景中的表盘、道具标语、屏幕都要扫到；有含义的数字不得按编号放行。护栏核对实际人工观测与绑定原图和请求的冻结契约，不执行 OCR，也不能替代逐图人工检查。缺数、改单位、错角色或新增可解释数字均先退回整页生图，不能靠综合分掩盖。

### 正负增量：先核累计，再核最小步
用 waterfall_geometry（policy:waterfall_steps_v1）锁定 source_ref、unit、initial(id/label/value)、按源顺序的 steps(id/label/delta) 与 final(id/label/value)，不能用四舍五入凑闭合。适用于主图或 design_due_diligence.scale_groups 的瀑布图证据。生图前冻结独立三参照 scale_anchors、方向、planned_plot_px、min_step_px（默认6）、position_tolerance 和 relative_delta_tolerance（不超过25%）。常规两列正负差异图继续走 signed_geometry；它不是瀑布图。
mode:proportional 时审核记录图中三处独立 anchors_px、anchor_evidence 和每步沿读序的 along_px、变动起止 start_px/end_px；查方向、相邻累计、最终闭合、每步变化的比例误差和最小可辨像素。非零步画三倍不能凭标值获准。若预估画幅放不下最小步，先加大图；仍不足，提前选 mode:direct_labels，记录 fallback_reason 和期初、每个带符号原值、期末的 exact_copy（逐项在冻结 on_slide）。此路线是整页生图中的无比例算式/分解；每项等权直标、不能以长短斜率或台阶暗示量级。审阅须确认 proportional_marks_present:false，记录 non_proportional_evidence 和各项实见位置。不能用后期混编、改阈值或选修图来掩盖首出失败。
