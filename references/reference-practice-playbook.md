# Jee 的两套对标做法｜逐项落到制作动作

这是用法指引，不是对成品质量的认证。按需读当前阶段，不把两套工具的确认点机械叠加。调用前保留本地版本；对标源更新时复核差异，不能把文档中有一句话当作已经稳定执行。

| 项 | 起飞本机做法 | OIL Slide 本机做法 | Jee 接法与验收 |
|---|---|---|---|
| 01 读任务 | 选择说服型或视觉型，登记可用工具及缺口；不静默降级。入口 task-modes-and-runtime、doctor | 先辨认真实对象再问，只有影响出稿的缺项才集中追问。入口 SKILL | from-brief 先锁谁看、要理解/决定什么、在哪看。现场型以讲述推进，阅读型保留可复述的证据与结论。没有生图时明确受限，不用网页卡片冒充。验同材料两种读者是否实际上改变布局和字量。 |
| 02 内容链 | 总策略→章命题→页论证；上一章的输出供下一章使用。strategy-continuity-contract、cross-page-semantic-qa | 先做调研及简洁大纲，每页结论、自由构图、资产和预计出图。SKILL | proposal_workbench 保留冻结稿和章节确认；deck_editorial 让相邻页承接写入出图。验每页是否新增判断/证据/动作，重复只能用于对照或收束。复核读者能否从数据推到行动。 |
| 03 品牌与素材 | 区分官方明文、官方采样与提案选择；说清图像里是哪些产品。visual-direction、page-production-loop | 官网截图、标志或吉祥物、品牌参考卡、真实产品照片；原素材优先。brand-and-canvas、brand_ref.py | brand-art-direction、visual_context_direction、evidence_direction：同一张图声明原件证据、场景参考或示意，官方认证不外推；产品出现前须有身份素材，找不到不造。验原图像素、来源、裁切和品牌身份，不能声称生成实拍。 |
| 04 旧稿翻新 | 先识别能继续承担信息的载体，不留丑模板外壳。deck-makeover-workflow、makeover-visual-taste-and-carriers | 拆 PPTX 中的版式内容、原图/备注，挑真实资产复用。extract_pptx.py | pptx-revision 分原位/重构/指定复刻，不翻新未授权区域。登记原页编号、文案、图片、表、备注及保留/改写理由。验遗漏真实成果、漏备注和原图被合成替换。 |
| 05 多方向探索 | 相同冻结文案做真图，不拿 moodboard 或 CSS 换色顶替。visual-direction | 用不同媒介和视觉点子；同一真实品牌每个方向都不能丢。art-directions、prompt-compiler | 冻结母稿接入 visual_intake explore，三个实渲候选走 style_selection；摄影/插画不是唯一分法，也可比较主证据怎么和构图发生关系。验半宽第一眼与读序确实改变，不能只验像素不同。有指定参考走 fixed。 |
| 06 母图与变化 | 继承设计系统的排字、净区、媒介；参考里原来的产品不自动带到下一页。design-system-contract、page-production-loop | 定稿母图为第一参考，附本页素材，换镜头不换视觉身份；结构化底景可留净板。prompt-compiler | compile_slide_prompt：母图、场景底、业务原件和数据几何分角色；render_direction 写要保留的特征和焦点如何改变。试同一题三页，实看是否统一且不复刻。 |
| 07 校准难页 | 测首页、章节、结尾、不同密度、最难正文、透明模块、文字与实景结合。design-calibration-contract | 含字整页原图先看，快照看整套；回到原图看字形、背景过渡和图文关系。prompt-compiler | whole_slide_gate 保留最高密度样本；first_draft_review 先看校准页实际画面。不为凑页数做没必要目录；既有确认合同按项目遵守。独立评审能读最密页才放行，不以密度标签或封面外观代替。 |
| 08 图像生产与可编辑对象 | 按页选整图、场景底、原生补图或极少例外；HTML 保护真实字数、数据和关系。page-production-loop | 完整整页先看，再按无字背景、透明物件、原图裁切、原生文字/图形四路还原。restore-and-pptx | 整页生图时使用有字正式内容；可编辑时分离同画面净底与真实文本、数据，不把整页当可改。原始截图局部保真，背景、原件和原生对象角色不混。验拿掉对象还能单独改字改数。 |
| 09 证据准确性 | 先让审查者实际读图，再与冻结上屏文字核对。page-production-loop | 还原稿检文字和参考图几何；拟合不了的真实比例走原生。verify_deck、measure_slide_layout | Jee 原生数据链继续保护零轴、正负号、单位与几何，插画中的计数、面积、长度也验。数据读数或官方资产错一处即阻挡，不用美感平均分抵扣。 |
| 10 逐页视觉检查 | 用真实渲染和区块定位，检查裁切、孤字、压保护区、Logo 槽位。page-production-loop、design_review.py | 看单张全尺寸，检查字形、边距、主体、净区和颜色；缩略总览不是逐页验收。restore-and-pptx | actual_render_v1 分半宽第一眼和全幅原图，固定字阶、背景支持和证据项。评语写坐标/区域及可复述观察，用当前图和请求指纹；如果没有独立看图，显示未核。 |
| 11 整套验收／修改 | 反馈按页绑定，修改真实源，不在交付的 PNG 上偷偷补。validate_design_loop、validate_assembly_ready | 整套看视觉连续和构图节奏，改哪页只重新看相应输出，并验证再合并。deck_shell、verify_deck | 工作台留稳定页 ID；首图按顺序审风格、版式和推进关系。文本、图像、素材、母图换版后沿依赖重审；同一依赖未变化的不强制返工。验换一页后旧审批不能被重用。 |
| 12 还原和交付 | 浏览器布局测量、可编辑文字、当前导出的校验。capture_editable_layout、validate_editable_pptx | 逐页量像素骨架、对照 HTML/PPTX、检测背景光色/纹理与文字。measure_slide_layout、verify_deck | verify_reference_reconstruction + PowerPoint 实渲，校准后在副本真改标题、图表数据、保存并重开；确实发生变化再报可编辑。没有目标应用不报过线。 |
| 13 工作台与适配 | 浏览器评论、彩排和视觉呈现，动画另有条件。draft_studio、presenter-html-and-motion | 横版、竖版、社交卡片及多格式；宿主分支降级有边界。SKILL | proposal_workbench、image_deck、review/Office；调研只能证明已有部分路径。竖版、多宿主、动画、复杂素材和评论锚定按真实文件单独验证。未验证不改名叫「已覆盖」。 |

## 一条默认路线

新稿从真正批准的母稿冻结文件进入 `python scripts/visual_intake.py frozen.json --author 制作者 --style-mode explore --out project.json`。指定参考用 `--style-mode fixed --reference <项目内原件>`。冻结稿、参考和正式项目放在同一项目根；旧任务和局部修订走原路径，不自动重做。

入口只固定意图与状态，**不伪造设计、校准、单页或最终批准**。新项目注册出图审查策略，探索路线没登记真实方向样张、固定路线换参考、母稿换版、或移除评审策略均无法按原入口继续。之后执行已有的内容、出图、验收与导出脚本；不是另起一套工作台。切勿把单测或成功登记当成画面上已经达标。

上游入口：[起飞](https://github.com/chenxupeng1990-eng/qifei-proposal-skill)；[OIL Slide](https://github.com/oil-oil/oil-slide)。表中的粒度以本机版本为准，按本次可核入口列举。
