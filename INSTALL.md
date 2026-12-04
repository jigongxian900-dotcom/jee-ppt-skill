# 安装 Jee PPT

当前主分支为 Jee PPT 公开版 0.34.10。将完整仓库装到 Agent 支持的 Skill 目录，目录名用 jee-ppt：

    git clone https://github.com/jigongxian900-dotcom/ornn-ppt.git jee-ppt

旧快照仍可按下方标签安装，目录名沿用 slide-master。旧 URL 保留，已安装的本地目录不必搬动。


把下面这段发给你的 Agent（公开仓库，无需登录 GitHub）：

> 请从 https://github.com/jigongxian900-dotcom/ornn-ppt 主分支安装 Jee PPT。读取 README.md 和 SKILL.md，查看现有安装后更新。按 requirements.txt 配置 Python 环境。用 examples/general-transfer/input.json 构建 HTML 和 PPTX 验证，并告诉我安装位置、版本和实测结果。

## 手动获取

```sh
git clone --depth 1 https://github.com/jigongxian900-dotcom/ornn-ppt.git jee-ppt
```

仓库根目录即技能目录：SKILL.md、agents/、scripts/、references/、examples/ 和 assets/ 应一起保留，不只复制 SKILL.md。

把完整目录放到当前 Agent 支持的技能位置。早期版仍可从 [0.34.9 快照](https://github.com/jigongxian900-dotcom/ornn-ppt/releases/tag/v0.34.9-snapshot.20261113) 获取。

依赖在隔离环境中安装；不要覆盖伙伴已有 Python 环境：

```sh
python -m venv .venv
# 激活：Windows PowerShell 使用 .venv/Scripts/Activate.ps1；macOS/Linux 使用 source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/preflight.py
python scripts/build.py examples/general-transfer/input.json --out output --pptx
```

该四页示例在作者的 Windows Python 3.11 环境构建通过；不保证其他设备字体和实际 Office 渲染相同。部分字体测量能力使用 Windows 字体，非 Windows 可能需要按错误说明选择字体/调整路线。可选图片服务不是安装前提。
