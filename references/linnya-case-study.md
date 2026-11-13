# Linnya：具体作品与可迁移方法研究

2026-11-10。实际查看两套作品的9张官方完整图：**《观看的发明》1、2、4、8、13页；《中国工商业储能投研》1、2、12、19页**。不是对两本所有页面的逐页验收，也没有核验其研究数据或原生PPTX导出/编辑能力。

## 来源与实现边界

- [官网案例库](https://linnya.com/slides)提供6套案例。官网对风格/素材的描述是作者陈述；下面页面观察来自实际像素。
- [观看的发明](https://linnya.com/slides/invention-of-seeing)、[工商业储能](https://linnya.com/slides/industrial-energy-storage)。逐图官方URL、SHA256与观察见`cases.json`。
- [源码固定版](https://github.com/linnlabs/linnya/tree/1ac0727143c25d9e8938085339030fab2777ac2e)，Apache-2.0。Slides技能frontmatter为7.20。只读源码，没有安装客户端或调用模型/API，没有把上游引擎接入本技能。
- 仓库许可不自动覆盖示例照片、艺术品照片与商标。储能附录自身列有CC BY/CC BY-SA等逐图许可；本次原图只保留作内部研究，不能直接当可商用资产。

## 实际观察

| 作品与页 | 真正看到的设计 | 可以转化的动作 | 不应照搬 |
|---|---|---|---|
| 观看P1 | 酒红深底、细金双框、暖白宋体、右侧手稿大图 | 内容材料、字体语气、配色一起选；让实物建立身份 | 金边、文艺复兴字体和酒红不能变成通用模板 |
| 观看P2 | 转浅纸底，横向大画先展开环境，正文与三个编号随后解释 | 同一视觉身份可以改变画面明暗与信息密度 | 固定页脚、罗马页码与小字署名不适合本用户的默认汇报页 |
| 观看P4 | 大图为透视装置，右侧三项就近解释，底部一条归纳 | 图片是论据时以原图细节组织文本，避免装饰照片 | 页面“第一次”等历史主张需自己的证据，不能凭画面成熟就认可 |
| 观看P8 | 地图大图与解释列共用系统；长句第二行以逗号开头 | 语义断行和行首标点也需要真实看图；好案例允许含反例 | 不把全部细节都录为“优秀实践” |
| 观看P13 | 深底与封面呼应、居中收束、末部列来源 | 收束页可回收整本身份，方法/版权可以独立成页 | “真正的X，不是X，而是X”不能当万能高级文案 |
| 储能P1 | 深墨蓝与现场图柔和融合，铜色细线、明确对象/期间 | 研究稿也可用实物照片建立场景，图像和文本有共同光线/留白 | 无关照片不能暗指研究对象；不要把照片本身当数据证明 |
| 储能P2 | 五条结论与证据共轴，右侧深色区承担决策 | 把“发生了什么”和“如何取舍”区分职责，颜色保持克制 | 底部脚注/分母过密，本用户应用中应移备注或就近放可读必要限定 |
| 储能P12 | 同构五列表、明显列头、缺值写未披露；底行挤近来源 | 同类对象共用字段、缺数据不补0；密度压力页单独验收 | 不用小字号救窄列，不把同一表骨架套满整本 |
| 储能P19 | 口径、测算、截止与图片版权独立附录 | 复杂方法与版权记录独立收束，避免正文堆长来源串 | 不把影响判断的核心单位/假设全部藏进附录 |

## 源码中已读的方法与合同

实际读取仓库内`packages/plugins/slides/resources/skills/slides-design/SKILL.md`及其`references/design.md`、`style-consulting-report.md`、`style-cultural-imagery.md`，另读`packages/plugins/slides/src/shared/visual/themeSpec.ts`。以下均以固定提交为准，不把版本号当运行能力证明。

| 方法或合同 | 固定版本证据位置 | 证据说明 |
|---|---|---|
| 技能版本7.20 | [SKILL.md L1–8](https://github.com/linnlabs/linnya/blob/1ac0727143c25d9e8938085339030fab2777ac2e/packages/plugins/slides/resources/skills/slides-design/SKILL.md#L1-L8) | frontmatter中的metadata；不是软件运行版本验证 |
| concept/composition/signature | [design.md L7–14](https://github.com/linnlabs/linnya/blob/1ac0727143c25d9e8938085339030fab2777ac2e/packages/plugins/slides/resources/skills/slides-design/references/design.md#L7-L14) | 设计意图、构图密度节奏、单个视觉记忆点分开声明 |
| 锚点/密集/呼吸节奏 | [design.md L39–49](https://github.com/linnlabs/linnya/blob/1ac0727143c25d9e8938085339030fab2777ac2e/packages/plugins/slides/resources/skills/slides-design/references/design.md#L39-L49) | 内容关系决定页面形式；不是按页码强制循环 |
| 材料取色 | [style-cultural-imagery.md L27–40](https://github.com/linnlabs/linnya/blob/1ac0727143c25d9e8938085339030fab2777ac2e/packages/plugins/slides/resources/skills/slides-design/references/style-cultural-imagery.md#L27-L40) | 不默认米纸；纸、书、拓片才适用纸色 |
| theme语义字段 | [themeSpec.ts L6–20](https://github.com/linnlabs/linnya/blob/1ac0727143c25d9e8938085339030fab2777ac2e/packages/plugins/slides/src/shared/visual/themeSpec.ts#L6-L20) | colors/fonts/chart等为合同字段；direction/reading注释明确只供检查、不写入PPTX |
| 最终版本真实读图 | [SKILL.md L50–51](https://github.com/linnlabs/linnya/blob/1ac0727143c25d9e8938085339030fab2777ac2e/packages/plugins/slides/resources/skills/slides-design/SKILL.md#L50-L51)、[L119–121](https://github.com/linnlabs/linnya/blob/1ac0727143c25d9e8938085339030fab2777ac2e/packages/plugins/slides/resources/skills/slides-design/SKILL.md#L119-L121) | 检查和像素验收分开，旧图不能计入新版本覆盖 |
| 不移植的数值规则 | [style-consulting-report.md L17–25](https://github.com/linnlabs/linnya/blob/1ac0727143c25d9e8938085339030fab2777ac2e/packages/plugins/slides/resources/skills/slides-design/references/style-consulting-report.md#L17-L25)、[L43](https://github.com/linnlabs/linnya/blob/1ac0727143c25d9e8938085339030fab2777ac2e/packages/plugins/slides/resources/skills/slides-design/references/style-consulting-report.md#L43) | 骨架重复次数、图片比例、字号下限属于上游场景建议 |

1. **视觉方向拆成三件事**：concept说明为何适合内容；composition说明密度与节奏；signature只声明一项贯穿全稿的视觉记忆点。可转为每本稿开工时的简短视觉契约，不能写成“高级、专业”等空形容词。
2. **共享系统，不强制共享骨架**：同类页共享标题、图注、字体和语义色；各页构图跟着独有看点走。源文档区分锚点页、证据密集页和呼吸页。这适合用作整本缩略图复核问题，不应变成固定每隔N页必须换底。
3. **材料决定配色**：文化风指南会从朱金、青绿、水墨、靛蓝、铜锈等材料出发，明确纸色只在纸/书/拓片本身适合时使用。它与“所有红色稿都浅粉白”是不同场景，不能互相覆盖。
4. **共享主题合同约束跨页身份**：主题合同声明colors/fonts/chart/direction/reading，其中direction与reading只参与检查、不写入PPTX。源码存在这些字段，说明其设计意图；本轮没有实际运行渲染/导出链，不能把README“高保真原生导出”宣传视为本轮验证结果。
5. **真实读图与修订版本绑定**：源技能区分inspect检查和最终实际render，失败/未读/旧版图不能计入当前检查；这可吸收为自进化记录的证据规则。

## 不进入slide-master默认规则的内容

- 上游新稿先封面并固定等待批准的流程，不覆盖用户现有授权与检查点。
- 上游咨询风固定脚注、页码及7—9pt来源字号，与当前用户默认禁页脚小字冲突。
- 上游“同骨架最多两页”“一半以上论证页有照片”等数值只是其方法建议，不能当所有PPT的硬门禁。
- 上游阅读模式的具体字号下限与特定画幅绑定，不能移植为所有投影/阅读环境的统一阈值。
- 装饰框、书法、古典金线和深底是选项，不是审美能力本身。

## 建议作为自进化候选的三条方法

- **候选 LNY-01：共享身份、变化构图。** 适用：连续多页专题；验证：同源主题下的独特主角仍清晰，各页关系不同则骨架可变；失效：每页随机换风格、身份消失。
- **候选 LNY-02：材料调色，而非按行业贴色。** 适用：有实物/艺术/文化素材；验证：文字对比和语义色稳定，底色不吞主体；失效：为了“高级”固定米纸、金线，或挤压数据编码。
- **候选 LNY-03：好案例同时记录反例。** 适用：任何案例学习；验证：保留看到的成功机制、缺点和不适用条件；失效：只收藏链接/只写好看、把官网示例直接当已验收模板。

这些目前是**研究候选**，没有在本技能的新任务中完成跨场景复验，不应直接标为已学会或已采纳。

## 本轮记录验收

9张本地研究图与`cases.json`逐条核对：页面组合、路径、字节数、SHA256全部一致；仓库HEAD与许可证SHA256亦一致。此项只证明记录对应本次文件，不证明页面数据正确、设计方法已复验、用户已经认可，或Linnya原生PPTX编辑/导出链已经通过。本研究方法已收录为候选；未将上游生产代码、模板或图片接入运行时。
