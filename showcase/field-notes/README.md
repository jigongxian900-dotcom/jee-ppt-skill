# FIELD NOTES · 原图到可编辑实稿

一页原创模拟湿地调查，三个真实渲染阶段，展示同一构图如何交成可改单页。

![原图、浏览器、PowerPoint 三联实渲](comparison-triptych.jpg)

**打开方式：**下载本目录，双击 `index.html` 看原图、浏览器和 PowerPoint 三个状态。想直接试，在 PowerPoint 打开 [reconstructed.pptx](reconstructed.pptx)。

## 我可以怎么改？

- **标题。** 选中文字框，换第一行，保存关闭重开。打开时仍保留你的修改。已做一次这种编辑，证据见 [edit-proof.json](edit-proof.json)。
- **柱形图。** 内嵌工作簿数值为 39、58、72。右击“编辑数据”，再同步更新独立的右侧数字框。[原始模拟数据](source.json) · [工作簿与缓存核验](native-audit.json)
- **纹理。** 右侧地形纹理是独立图层，可以替换。它不是量测结果，也没有任何第三方或用户的原始参考素材。

## 可核查的对照

| 阶段 | 交付与证据 |
|---|---|
| 参考 | [reference.png](reference.png) 是原创的图版 |
| 页面 | [preview.html](preview.html) 为排版源，[html.png](html.png) 是 Edge 实渲 |
| PowerPoint | [reconstructed.pptx](reconstructed.pptx) 是原生交付，[office.png](office.png) 是最终稿实渲 |
| 版本绑定 | [fidelity-manifest.json](fidelity-manifest.json) 保存两条判断与对应文件摘要；[fidelity-check.json](fidelity-check.json) 记录结果 |

柱形图左基线一致，最大中心漂移 3.5 px、最大长度差 1 px（1600 × 900）。这是单页已核对结果，不代表所有参考都能做到同样精度，也不是整套 Skill 评审。图外数字与轴的关联属于文档标注责任，而非实时联动。

要复现源件，[build.py](build.py) 在装有 Pillow、python-pptx、Playwright 和 Edge 的 Windows Python 环境中运行，参数是新输出目录。渲染 PPTX 需实际 PowerPoint；源 HTML 静态浏览不依赖脚本或网络。
