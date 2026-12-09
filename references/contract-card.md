# Deck Contract Card：让整套制作共享同一份事实

读取时机：完整 PPTX、图片视觉稿转原生稿、跨格式交付、需要持续改稿的项目。短问答和一次性单图不强制建立文件。

## 目的

把分散在任务契约、幽灵稿、数据底稿、Scene 和交付验收中的关键决定，压缩成一张可追踪的索引。它不是第二份蓝图，也不是把所有内容复制一遍。

**唯一事实源分工：**
- Page Spec 保存页面任务、可见文案、主张、证据来源和对象依赖。
- Scene 保存对象 ID、几何位置、层级和关系，不重复保存业务数字或权威文案。
- 原始数据／源文件保存事实；PPTX、图片稿和 HTML 是派生产物。
- Contract Card 只索引以上资料、审批状态和验收回执。

## 最小字段

| 区块 | 必须记录 | 作用 |
|---|---|---|
| Deck | deck_id、版本、受众、使用方式、输出格式 | 确认当前任务和交付范围 |
| Sources | source_id、路径/定位、SHA-256、状态、期间、范围 | 防止来源与版本混淆 |
| Page | page_id、page_job、takeaway、narrative_role | 一页做什么、让读者带走什么 |
| Claim | claim_id、可见主张、source_refs、状态、单位/期间/分母 | 防止没有证据的判断进入页面 |
| Element | element_id、kind、editability、source_refs、data_refs、depends_on、on_change | 知道改一个对象会影响什么 |
| Design | visual_concept、signature_move、signature_reason、proof_role、approval_status | 把设计意图和实际成品对照 |
| Delivery | 每个产物路径、SHA-256、render/audit/office_edit/review 状态 | 证据绑定当前文件，不沿用过期回执 |

## 改稿影响规则

1. 源数据改变：定位引用该 source/data_ref 的图表、数字、标题、正文、备注和派生结论。
2. 元素改变：定位 Scene 中对应 object_id，检查位置、遮挡、底图残影和相邻关系。
3. claim 改变：复核所有引用它的页面、摘要、标题和讲稿；不能只更新数字。
4. 公共字体、主题、Logo 或图像处理改变：重查所有引用该公共资产的页面。
5. 无法从依赖表确认影响范围时，扩大到整页／整本人工复核，不得假定“未登记即不受影响”。局部改稿先跑 impact_report.py；清单包含直接修改的对象以及下游。untraced_changed_sources 非空时，先补核源的实际引用，不凭空清单复用。

## 边界

- 依赖关系是影响检查清单，不是自动正确性证明。
- on_change 可写 manual_review；真实业务判断不自动生成。
- Scene 几何与 Page Spec 内容分离。不能让两个文件各自维护一份不同的数字。
- 修改数据后必须重建受影响的几何／图表并重验收。修改讲稿时检查是否重复页面内容。
- 稳定 ID 不等于跨引擎对象 ID；导入／导出时须保存映射并验证。

Schema：schemas/page-spec.schema.json 与 schemas/scene.schema.json。validate_scene_contract.py 检查已声明的核心结构、引用和几何约束；impact_report.py 按 source_refs/data_refs/depends_on 解析声明的下游影响对象。二者都不声称实现了完整 JSON Schema 规范、自动语义判断或自动渲染。