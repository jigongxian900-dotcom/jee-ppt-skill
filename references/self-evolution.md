# 自进化：以可核对的经验改善下一次制作

这是本技能内部的本地经验库。它记录方法和边界，不训练模型，不在后台联网，不安装软件，不执行任意补丁，也不改全局记忆。

## 每次制作的闭环

1. 开始前按本次场景和标签检索有效经验。当前用户指令、项目约定和被否决记录始终优先。
2. 制作时把案例观察、待验证方法、技术结果、独立读者结果和用户反馈分开。
3. 制作后保存实际输出与复核。主入口的`observe_build`只在本次输出目录保存结构和文件哈希，不复制业务正文、数值或客户资料到共享库。learning_context由制作方提供，只用抽象task_id、场景和标签；自动观测不从正文提取实体。
4. 发现可复用方法时提出candidate，写清什么时候有用、什么时候不适用。一个成功样例或一个收藏链接只能产生候选。
5. 用不同内容、不同场景复验；证据达到条件后validated，再在现有授权范围内adopt。新增支持案例会要求重新验证。
6. 出现失败时记录失效边界；可以retire经验，或回退知识快照。历史事件保留。回退后检索仍会检查证据，不会凭旧状态使用已失效证据。

没有达到验证条件时继续保留candidate，不为完成流程编造第二个案例或用户批准。重复配色、换模板、换文件名不算独立内容。

## 三类文件

默认位置是`assets/learning/registry.json`。未建立经验库时，检索返回空列表，不自行写文件。

- `registry.json`：当前案例、方法、状态与范围。
- `events.jsonl`：仅追加的事件，含前后关联哈希与当前知识状态；这是误改检查与恢复材料，不是身份签名或防恶意篡改保证。
- `snapshots/revision-XXXXXX.json`：变更前知识状态。rollback会产生新版本，不截断历史。

写入使用独占锁、临时文件和原子替换。若缓存写入中断但事件完整，`recover`只按完整事件重建缓存。事件链损坏或尾行不完整会明确失败，不悄悄跳过证据。

## 案例结构

`content_ref`必须指向实际JSON文件的`/sources`、`/content`或`/brief`及其子项。模块现算文件哈希和所选语义值哈希；不能用`/design`的换色变化凑两份内容。

```json
{
  "id": "case-finance-01",
  "scenario": "经营比较",
  "tags": ["comparison", "direct-label"],
  "source": {
    "kind": "own_task",
    "locator": "本次实际交付路径或官方案例URL",
    "license": "owned",
    "reuse": "owned"
  },
  "observation": "标题讲差额，图内直接标出对应差额后读者不再需要先做减法。",
  "conditions": ["本页主要任务是比较差额"],
  "not_for": ["不强制产品封面添加数值标注"],
  "content_ref": {"path": "案例源文件.json", "pointer": "/sources"},
  "evidence": {
    "render": {"path": "实际PowerPoint渲染.png"},
    "technical": {
      "path": "技术回执.json",
      "pass_check": {"pointer": "/status", "equals": "pass"},
      "artifact_hash_pointer": "/render_sha256"
    },
    "review": {
      "path": "独立评阅回执.json",
      "pass_check": {"pointer": "/status", "equals": "pass"},
      "artifact_hash_pointer": "/render_sha256",
      "reviewer_role_pointer": "/reviewer_role",
      "unresolved_major_pointer": "/unresolved_major"
    }
  }
}
```

证据路径可以省略输入SHA256，入库时会现算并保存；如果传入预期哈希而实际不同，入库失败。渲染文件须是有效图片。来源许可与复用边界必填；许可未知时可以仅研究方法，不能把`licensed`写成已获许可。

技术和独立评阅都必须是实际JSON回执，正向检查只接受`true`、`pass`、`passed`、`ok`或`success`。回执必须含绑定这张实际渲染的哈希。独立评阅还需声明`independent_agent`或`human`，且未解决Major为整数0。作者自评不能替代独立评阅。

原始评阅若为Markdown，可保存含其路径与哈希的结构化回执，并通过review引用的`provenance`保留原报告。模块能验证文件是否改变，不能自动认证评阅者身份、人工签名、原报告含义或用户接受。不要把结构化回执中的自述包装成外部事实。

用户反馈可单列在`feedback`中，kind为`author/independent_agent/human/user`之一，并引用实际文件。模块不会从此字段推导“用户审美已批准”；各记录的`user_acceptance`始终标为`not_authenticated_by_module`。

## 方法结构与状态

```json
{
  "id": "show-gap-directly",
  "statement": "当标题的重点是差额，直接呈现分子与分母或差额，不只提供需要心算的原值。",
  "scope": "以差额或贡献比例为主张的比较页",
  "conditions": ["读者需要立即核对标题中的比较"],
  "not_for": ["不要求所有页面采用差额图"],
  "tags": ["comparison", "direct-label"],
  "case_ids": ["case-finance-01", "case-subscription-02"]
}
```

- candidate：可验证的经验假设。
- validated：至少两份不同语义内容、不同场景、不同渲染，都有当前有效的技术与独立评阅证据，且无未处理Major。
- adopted：在上述基础上记录当前任务授权引用，供下一次检索。它仍有scope和not_for，不变成无条件通用要求。
- retired：停止推荐，保留原因与历史。

adopt会实时复验，不信任旧的validated状态或自报pass。授权引用只记录工作范围，模块不能认证它来自用户，也不把它当审美批准。新方法若需要改变用户目标、权限、外部发布或其他未授权行为，应按正常任务边界处理。

证据文件变更、缺失或出现未处理Major时，`recommendations`会withhold该方法并给出原因。即使历史状态是adopted，也不会继续推荐。修订证据用新case id；不能覆盖旧案例抹去失效历史。

## 命令与API

从技能根目录运行，路径按实际文件填写：

```powershell
python scripts/self_evolution.py add-case case.json
python scripts/self_evolution.py propose lesson.json
python scripts/self_evolution.py support show-gap-directly case-new
python scripts/self_evolution.py evaluate show-gap-directly
python scripts/self_evolution.py adopt show-gap-directly --authorization-ref "当前用户要求的技能改进范围及任务记录"
python scripts/self_evolution.py retrieve --tags comparison,direct-label
python scripts/self_evolution.py retire show-gap-directly --reason "出现新的适用边界"
python scripts/self_evolution.py rollback 4 --reason "恢复此前通过验证的知识状态"
```

需要隔离经验库时，将`--registry <路径>`放在子命令前。测试一律使用临时目录，不写正式学习库。

供生产入口调用：

```python
observe_build(deck, out_dir)              # 本次目录中的去内容观察
recommendations(registry=None, tags=[])  # 只取回当前有效adopted经验
```

其他API为`add_case`、`propose_lesson`、`support_lesson`、`evaluate_lesson`、`adopt_lesson`、`retire_lesson`、`rollback_registry`。所有状态改变都追加事件，任何一步都不会执行经验文本中的代码或指令。

## 适用边界

自进化主要改善可复用决策和失效预防。它不会自动认证因果、审美或来源真伪，也不会用通过测试的数量替代实际成品和读者结果。新案例必须实际查看，不能从网站宣传文案推定作品质量；许可只约束相应来源，不扩展为所有资产的许可。
