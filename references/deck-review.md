# 整本节奏、覆盖声明与离线反馈

运行 `scripts/deck_review.py`，用标准源 JSON 与实际 Office 导出 PNG 生成可直接打开的单文件离线审阅页。工具不联网、不调用其它制作引擎、不启动 Agent，也不代替人评审。

```powershell
python shared/skills/slide-master/scripts/deck_review.py input.json office-renders --out review/review.html
python shared/skills/slide-master/scripts/deck_review.py input.json office-renders --out review/review.html --reviews reviews.json
```

函数入口：`build_review(deck_json, render_dir, out, reviews=None)`。`deck_json` 可为 JSON 路径或字典；`out` 可为 HTML 路径或输出目录。返回 `html`、`audit_path` 与 `audit`。生成 `review.html` 和同目录 `deck-flow-audit.json`。审计有结构错误、覆盖声明遗漏或缺图时 CLI 返回 1，仍生成可检查的审阅页。只有提示时返回 0；返回 0 不代表视觉验收通过。

## 输入与绑定

- 基础格式为 `slide-master/v1`，包含 `sources` 和 `pages`。每页使用非空唯一 `id`、`title`、`source_ids`、`components`。
- 第 N 页优先绑定 `office-N.png`，其次 `page-NN.png`、`page-N.png`。不按字典序猜测页序，不使用其它页的图补缺图。PNG 内容内嵌在 HTML 中，并逐页记录 SHA-256。这里记录的是用户提供的导出文件；工具不独立认证导出来源确为 Office。
- 每页可填 `chapter` / `section`、`reading_task` / `task`、`density`、`layout` / `layout_name`、`comparison_group`、`notes`。`deck_flow.pages` 可为按 `page_id` / `id` 标识的数组，或按页面 ID 索引的字典。该层用于补充或覆盖阅读元数据。`deck_flow.chapters` 可用 `title` / `name` / `id` 加 `page_ids` 声明章节；未提供的页任务、密度和布局显示“未声明”，不会自动编造。
- `required_source_pages` 可放顶层、`deck_flow`、`reading_contract` 或 `reading_task_contract`。每页通过 `source_page` 或 `coverage_source_pages` 声明覆盖。多文档用 `{"source_id":"brief","page":2}`，防止不同文档同页码互相抵销；单一文档可用数字或字符串页码。不要混用两种引用方式。

审计只检查“要求覆盖的源页是否已声明被承接”，不能检查原文信息是否真正完整转移。输出始终标记 `semantic_completeness=not_assessed`。未声明所需源页时，`coverage.declared=false`；不能据此宣称全文覆盖。

## 阅读与反馈

审阅页显示整本缩略图、页序、章节、任务、密度、布局和标题链。点击缩略图切页，点击实际导出图看大图；左右键前后翻页，Esc 关闭大图。备注、源数据和审计可展开查看，源 JSON 可直接下载。没有固定的版式数量、深浅比例或节奏配额。

反馈可针对整页，或填写源 `components` 内声明的对象 ID。只保存实际输入的非空内容。每条含 `page_id`、`render_sha256`、`comment`、`status`（`open` / `resolved`），可选 `shape_id`；另保留记录 ID 与时间。浏览器使用 localStorage 自动保存，可导入与导出 `reviews.json`。HTML 文件本身不被浏览器写回；跨设备、清理浏览器或转交他人前要导出反馈。

重新生成审阅页后，原反馈仍绑定原图哈希。当前图缺失、改变或页面 ID 不存在时，该条 `effective_status=stale`，旧 `resolved` 不计入当前已处理数，界面禁止用旧记录直接清除当前问题。需看当前图并输入新的实际反馈。导入不会改写原反馈哈希，也不伪造人名、批准或视觉评分。没有实际评论时 `review_summary.status=not_run`。

localStorage 在浏览器禁用本地文件存储时可能不可用；界面明确提示并保留 JSON 导出途径。稳定 `deck.id` / `deck.deck_id` 可让同一册新版继续找到旧反馈；缺失时由有序页 ID 派生本机存储标识。不同项目不要复用同一个 deck ID。

## 提示与边界

连续相同 `layout` 或 `density` 只生成 `review` 提示，不能据此否决页面。相邻页属于同一非空 `comparison_group` 时允许共形对照，不生成该重复提示。内容关系可能要求连续重复，应看整本后作判断。

缺图、错误页 ID、未知 `source_ids`、缺覆盖声明分别记录。`visual_acceptance=not_run`、`approval=not_recorded` 不会因脚本运行成功或评论被标记已处理而改变。对象 ID 是源标识；实际 PPTX Shape ID 的对应关系需要制作链另行核验。

方法参考仅包括“整本缩略图总览”和“逐页反馈绑定当前渲染”的交互思路；此实现为本技能原创代码，未复用外部实现、资产或运行时。当前对象反馈按 ID 定位，不提供对图框选或 OCR 定位承诺。

定向验证：`python shared/skills/slide-master/scripts/test_deck_review.py`。测试用真实 PNG fixture 覆盖命名优先级、覆盖遗漏、重复布局提示、共形对照例外、反馈结构和渲染改变后旧反馈失效。浏览器交互与真实整本视觉结果须单独验收。

## 显式设计承诺的最终证据

顶层design_commitments以id/page_id/object_ids/statement声明本次承诺。build_review(..., final_pptx=最终PPTX)将实际PNG与最终PPTX双哈希绑定；显式review必须含commitment_id、双哈希、reviewer、reviewed_at、comment和visual_review_status。旧图或旧文件为stale；普通resolved不等于reviewed。该状态只记录实际审阅，不自动认证审阅者身份或审美达标。机器仅核页/对象存在与证据绑定，machine_refs仅声明，不冒充执行。produce在Office重开后重跑最终layer audit；没有声明的图层合同不因此自动成为已验证。
