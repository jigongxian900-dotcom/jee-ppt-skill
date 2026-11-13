# Slide Master 分享候选版

版本：0.34.9 + 2026-11-13 工作快照，尚非正式稳定发行。此副本保留核心代码和虚构/合成示例，移除个人学习记录、缓存、备份与内部来源记录；运行中的技能不变。

## 一句话安装

将 [INSTALL.md](INSTALL.md) 中的安装提示词发给你的 Agent，或用支持 GitHub 的 Skill 安装器安装本仓库根目录。

## 使用

将本目录作为 slide-master 安装到你的 Agent 支持的技能位置，先读 SKILL.md。Python 3.10+；基本依赖 python-pptx、Pillow，Excel 数据绑定还需 openpyxl。字体不随包分发，须在目标设备安装或替换并复核渲染。

```sh
python scripts/preflight.py
python scripts/build.py examples/general-transfer/input.json --out output --pptx
```

## 已验证及边界

本分享副本：566 项 unittest 通过。测试成功不代表审美 9.5 分、市场领先或所有 HTML/PPTX 视觉一致。需在伙伴设备实际构建并检查字体与最终版面。

示例为合成/虚构内容，不是业务事实。现有开发记录声明示例图片为本任务 AI 生成，不随包提供第三方 PDF、字体或模板。像素图片不等于可逐元素编辑；原生文字、形状、图表支持按实际输出与编辑测试判断。

个人学习台账从空白开始，迁移通用代码而不迁移私人工作记录。学习能力本身保留。

可选 gen_background.py 会向 Agnes 服务发送提示词，仅在明确选择此服务并自行设置 APHUB_AGNES_API_KEY 后使用。不附任何凭据、不自动调用、不保证免费。可另显式设置 SLIDE_MASTER_ENV_FILE 读取自己的配置文件。

本仓库公开供伙伴获取和安装使用；尚未选择通用开源许可证，不应据公开访问推定任意再许可或素材再分发权利。第三方库和外部素材继续适用各自许可证。
