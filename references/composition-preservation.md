# 构图保真门禁

用在已有认可参考稿的可编辑重建或保真改稿，不是新稿审美评分。

`scripts/composition_guard.py` 将参考稿中的对象层级、ID、原生类型、层叠顺序、框、旋转与文字绑定到实际 PowerPoint 导出图片。检查目标 PPTX 的对象与实际图片两条证据，阻止“截图看着一样但原生对象全部丢失”，也阻止“对象仍在但排版漂移”。图像和 PPTX 都有 SHA-256，拒绝拿旧截图验新文件。

## 独立使用

```text
python scripts/composition_guard.py render reference.pptx --out reference-render
python scripts/composition_guard.py freeze reference.pptx --renders reference-render --out reference-contract
python scripts/composition_guard.py render candidate.pptx --out candidate-render
python scripts/composition_guard.py audit candidate.pptx --contract reference-contract/composition.json --renders candidate-render --out candidate-audit
```

冻结时记录的是“操作者选定参考”，不伪造用户已批准。基线目录已存在时拒绝覆盖；真实需求发生变化，应另存一份明确版本的参考，不偷改原基线让测试通过。

## 接入生产

```text
python scripts/produce.py source.json --out output --render-office --composition-reference reference-contract/composition.json
```

指定参考时必须实际 Office 渲染。`production.json` 内有 `composition_audit`；不通过时 CLI 返回非零退出码。差分 PNG 和半透明叠加 PNG 保存在 `composition-audit` 中。未传参数时不改变现有生产行为。

## 范围与限制

- 最小版本冻结整本、全部原生对象。局部授权改文案或重排不能直接拿整本旧约束硬判通过，应建立包含授权变更的新参考，或直接走原有改稿审计。不可为消除失败而删除检查项。
- 以 0.5 pt 作为几何容差；图像默认单通道差异超过 16 才计变化像素，变化面积超过 1% 报警。阈值不是审美分，字体替换或细小变化仍需目检。
- 图像差分不能解释变动好坏，不能判断数据正确、商业结论、视觉创新或语义连续。相同图像也不证明编辑行为实测通过；仍执行现有编辑保存重开测试。
- 只读打开参考和目标文件，不保存源稿、不退出用户 PowerPoint。失败不会给出通过状态。图像哈希是新鲜度约束，不是抗恶意伪造签名。
- 不运行或依赖任何外部 PPT Skill；实现为本 Skill 独立代码。
