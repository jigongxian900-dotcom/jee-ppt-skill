## 首稿出图与放行（候选标准）

新做正式稿的 brief 用 `first_draft_standard: render_review_v1`，保留题材输入，再写 `render_direction` 六项：medium（媒介）、camera（观察位置与裁切）、integration（场景与主图/字的连接）、accent（强调的业务关系）、preserve（不可改变）、vary（跨页变化）。先定正向画法，再调用整页生图。若画面和数据各占一栏，必须说明两者如何共同读出本页关系；说不清时换构图而非加色条。

默认由制作者[自主定稿](visual-study.md)，在真实代表页验证，不发起投票。用户明确要求三选一或已有人工选样约定时，才用 style_selection，按约定提交同稿同素材的构图实样。不以文字说明、配色变化或缩略图代替。给定参考时不强加探索；先按真实文字和最难内页校准：主体/真实素材/媒介/光色/层级沿用，按证据关系换取景、密度和构图。阶段二还原才走对象定位；参考图比例或显示交付不能代替可编辑实测。

用 compile_slide_prompt.py 的 `--request-record` 保存实际提交的 brief、prompt、附件与各自指纹，保持输出原图。项目 manifest 用 `first_draft_review_policy: actual_render_v1` 并登记 author。保留项目已有的 owner 审批且不代填。内部审美取舍单独记录。对校准页（生产前）与全部页（评审/导出）分别登记 `selected_visual.request_record`（相对路径+sha256）和 `first_draft_review`。每页绑定 image_sha256、request_sha256、content_sha256、design_version，独立 reviewer 实看后将各项记为 verdict/scale/anchor/observation；半宽验 first_read，原尺寸验 subject_fit、image_text_integration、type_and_density、fact_chart_source。任一 repair/fail 或 unresolved_defects 非空不得放行，分数不抵扣硬伤；换素材、图片、内容、设计或提示词须复验。

全套在 design.calibration.first_draft_series_review 先比较校准页，design.first_draft_series_review 在评审/导出阶段比较全套。按稿件顺序记录 ordered_renders，从 style_continuity、layout_variation、reader_progression 三项逐项留定位和观察，不能找一张最好看的页替代整套。程序校验声明和当前产物，不证明有人真实看过、图像后端实际调用或审美水平；事实、图表、素材身份需分别复核。只在新正式稿启用；旧稿局部修改及历史清单保持兼容。


在原尺寸看 pictorial_quantity：日历勾数、图标数量、面积、剪影高度若被读成比较，按数据图同等核查。不按比例的图示必须避免可计数或可排大小的暗示。正负号及限定词仍单独核对。
