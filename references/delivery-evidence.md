# 当前产物与验收证据

读取时机：交付完整 PPTX、多格式成品，或修改会影响数据、图表、关联文字时。规划问答不建验收工程；小改动复用仍与当前文件一致的证据。三个脚本都独立于已退役的 open-pptd 链。

## 先按产物选检查

| 对象 | 入口 | 能证明 | 不能证明 |
|---|---|---|---|
| 原生 PPTX | scripts/audit_pptx.py | 实际页序、对象类型、图表与内嵌 XLSX 的可支持引用对账、最低编辑对象契约 | Office 实际改数、几何重算、业务来源真实、视觉好看 |
| 带标记 SVG | scripts/verify_chart_svg.py | 指定排名点/横条与独立数据契约一致 | 未解析 CSS 的最终效果、其他图型、Office |
| 最终交付 | scripts/delivery_check.py | 必需证据齐全，当前文件/数据/检查器与证据哈希对应 | 评阅者确实看过、观点正确、审美领先 |

scripts/unified_gates.py 可将多个已完成检查的回执汇总为一份状态摘要，但它只核对证据路径与 SHA-256，不执行检查器，也不替代 delivery_check.py。盲读与视觉接受必须由真实评审者完成，并绑定实际渲染图；不能由作者自评或脚本状态代替。

使用实际存在的 Python。新工具只用标准库；SVG 文字尺寸核验另需可用字体与 Pillow。失败不恢复已归档引擎，不自动装新的生成后端。

```text
<python> <skill>/scripts/audit_pptx.py final.pptx --contract pptx-contract.json > pptx-audit.json
<python> <skill>/scripts/verify_chart_svg.py chart-source.json chart.svg --out svg-audit.json
<python> <skill>/scripts/delivery_check.py freeze delivery-plan.json --out delivery-manifest-v1.json
<python> <skill>/scripts/delivery_check.py check delivery-manifest-v1.json --out delivery-check.json
```

审计命令退出码：0=pass，2=fail，3=not_run。freeze 的0只表示快照保存成功；其验收状态仍是 not_run。不要把退出0或文件存在解释成成品通过。

## 原生数据编辑的最低契约

pptx-contract.json 仅接受这些字段；按实际请求填写，不能为了通过而降低已经答应的要求：

```json
{"schema_version":1,"expected_slide_count":3,"min_native_charts":1,"min_text_shapes":3,"min_tables":0}
```

这个例子只说明格式，不是所有报告的默认数量。原生图表、文字、表格数量不等于编辑验收。只改图片上的数字不算数据图表；手动改独立 KPI 或标题，也不能假定图表会联动。
数值对账对整数要求精确相等；非整数只接受最多2个binary64相邻数间隔的序列化微差，并逐项标warning和计数。这个技术容差不能用于修改真实业务值、补齐缺数或放宽指标口径；更大差异仍失败。
审计器对原生barChart仅识别两类精确Office扩展：合法ser/dPt位置的c16:uniqueId GUID，以及ser/dLbls位置显式为0的c15:showLeaderLines。URI、QName、完整路径、属性与子节点必须符合代码中的限定组合；只产生已知扩展warning并继续数据对账。未知、混入其他载荷或未支持值仍not_run。这个支持不评价标签显示或身份相关格式，也不影响数据不一致的fail。

脚本遇到外部工作簿、无法解析的公式/缓存或扩展图表，按实际输出保留 not_run。实际 Office 验证在专用副本中修改数据、保存整份 PPT、关闭并重开，核对数值和渲染；原文件不用于破坏性测试。原有 verify_office.ps1 只证明文字/形状修改，不当作原生图表数据验收。

## 为实际交付声明检查项

先列本次产物与必需验收。完整可编辑 PPT 通常需要：内容和源数据、PPTX结构、实际渲染、逐页视觉、承诺的编辑能力。图表缓存对账不能代替“标题是否仍由数据支持”；图片视觉稿没有原生数据编辑承诺时，不加这一项。

下面是结构示例。所有路径相对 plan/manifest 所在目录；freeze 与 plan 放同目录。换成真实产物与检查器路径后再运行。报告缺失会留下 not_run，不要填写假 pass：

```json
{
  "schema": "slide-master/delivery-v1",
  "files": {
    "data": {"path":"source.json","role":"source"},
    "pptx": {"path":"final.pptx","role":"deliverable"},
    "page01": {"path":"renders/page01.png","role":"render"},
    "audit_tool": {"path":"PATH_TO_SKILL/scripts/audit_pptx.py","role":"checker"}
  },
  "required_checks": ["content","structure","render","visual_p01","office_edit"],
  "checks": {
    "content": {"kind":"report","report":"content-check.json","bind":{"data":"hashes.data","pptx":"hashes.pptx"}},
    "structure": {"kind":"report","report":"pptx-audit.json","bind":{"pptx":"pptx_sha256","audit_tool":"checker_sha256"}},
    "render": {"kind":"report","report":"render-check.json","bind":{"pptx":"hashes.pptx","page01":"hashes.page01"}},
    "visual_p01": {"kind":"review","report":"visual-p01.json","bind":{"page01":"hashes.page01"}},
    "office_edit": {"kind":"report","report":"office-edit-check.json","bind":{"pptx":"source_sha256"}}
  }
}
```

示例只列一张渲染图，真实任务必须列全受检页，并让渲染回执绑定同一最终 PPTX 和对应图片。同时交 PDF 时，将 PDF 作为独立 deliverable 并添加对应检查；不要只验 PPTX 后默认 PDF 正确。

工具报告用明确的 status=pass/fail/not_run，或已有检查器的布尔 passed；bind 指向报告中实际记录的 SHA256。原生审计还使用了 contract 时，把该契约文件及其报告哈希也绑定到检查，防止改验收要求却沿用旧报告。检查器有其他代码/配置依赖时一并记录；单个脚本哈希不代表整个环境锁定。

人工/Agent 看图后记录的 review 须包含 schema=slide-master/review-v1、status、reviewer、method、summary 和 hashes。method 写明“作者自检”或实际独立评阅，不伪造盲读。status 只有在确实看过相应渲染后才能写 pass；自动生成快照不会填任何认可。

## 修改时保留速度，也保留证据

- 数据变：重算受影响图、标签、标题、摘要和结论；明确旧判断是否仍成立，再重建受影响产物。
- 文字/布局变：重渲染受影响页，看图后更新该页回执。
- 主题、字体、共享资产变：重查所有使用它的页。
- 页面图像字节未变且渲染映射仍有效：可以沿用该页视觉回执；新最终 PPTX 仍需新的结构与渲染回执。
- 源文件、交付物或检查器变化：旧哈希不匹配，状态 fail、原因 stale。缺回执为 not_run。任何必需项 fail/not_run，ready 都不能为 true。
- 不直接改旧回执的哈希来冒充重新检查；freeze 新快照也不能使旧检查生效。

哈希只证明版本对应。源数据真实性、因果判断和页面美感仍须实质检查。不要把本工具包装成自动审美评分器、自动改标题或已实现所有字段的数据联动。

## 技能迭代的回归

运行 test_audit_pptx.py、test_chart_svg.py、test_delivery_check.py。它们包含有意错误的合成材料，验证错误能被挡住。测试数量不作质量分数。真实稿只读检查与合成反例分别记证据；新生成/重建页面再按请求执行实际渲染、编辑与阅读验收。


## 自动检查覆盖边界（2026-11-15）
构建汇总的coverage_report指向acceptance-coverage.json。交付先核当前source_sha256、run_id及build_state，再同时看coverage和原审计status/findings。旧status=pass只表示该检查器未发现错误，不能解释为事实、图表或完整页面已检查。
not_checked表示该范围无声明/无可扫描对象；partial表示部分声明缺失；declared仅表示存在声明（可能无效），不是完整覆盖或通过。原生图元拼成的图不被chart组件扫描自动识别，rendered_geometry未做时保持not_checked。不得把零chart、零claims或零protected_facts写成验收通过。
新构建启动即刷新报告为pending，完成仍not_certified；失败记录build_failed及阶段。复用目录其他文件可能属于旧运行，失败后不得拿旧文件作本轮成果。若报告写入失败，构建抛错，不得沿用此前报告。
此报告不证明必需事实已全部声明、来源真实、保存后数量几何正确、实际渲染通过或审美达标；仍须对应专项检查与独立评审。旧版消费者必须迁移读取coverage，不能只取status。
