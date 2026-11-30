# 安装 Jee PPT

当前主分支 Skill 名：jee-ppt。将仓库根目录装到 Agent 支持的 Skill 目录，目录名用 jee-ppt：

    git clone https://github.com/jigongxian900-dotcom/ornn-ppt.git jee-ppt

旧快照仍可按下方标签安装，目录名沿用 slide-master。旧 URL 保留，已安装的本地目录不必搬动。


把下面这段发给你的 Agent（公开仓库，无需登录 GitHub）：

> 请从 https://github.com/jigongxian900-dotcom/ornn-ppt 安装 Slide Master。先阅读 README.md 和 SKILL.md，使用仓库发布标签 `v0.34.9-snapshot.20261113`，只把这个技能装到你支持的技能目录，目录名为 `slide-master`。如果已有同名技能，先备份并告知差异，不要直接覆盖。按 requirements.txt 在隔离 Python 环境安装依赖，运行 scripts/preflight.py，再用 examples/general-transfer/input.json 构建 HTML/PPTX 验证。不要自动启用外部图片 API，不要读取或复制他人的凭据。完成后告诉我安装位置、版本、验证结果，以及是否需重启/新开会话加载技能。

## 手动获取

```sh
git clone --branch v0.34.9-snapshot.20261113 --depth 1 https://github.com/jigongxian900-dotcom/ornn-ppt.git slide-master
```

仓库根目录即技能目录：SKILL.md、agents/、scripts/、references/、examples/ 和 assets/ 应一起保留，不只复制 SKILL.md。

Codex 常见用户目录为 `$CODEX_HOME/skills/slide-master`，未配置 CODEX_HOME 时通常是 `~/.codex/skills/slide-master`；其他 Agent 以其官方安装位置为准。不要把这句话当成任意机器均已验证的路径。可使用 Agent 自带 GitHub skill installer，指定仓库根目录为技能路径。

依赖在隔离环境中安装；不要覆盖伙伴已有 Python 环境：

```sh
python -m venv .venv
# 激活：Windows PowerShell 使用 .venv/Scripts/Activate.ps1；macOS/Linux 使用 source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/preflight.py
python scripts/build.py examples/general-transfer/input.json --out output --pptx
```

该四页示例在作者的 Windows Python 3.11 环境构建通过；不保证其他设备字体和实际 Office 渲染相同。部分字体测量能力使用 Windows 字体，非 Windows 可能需要按错误说明选择字体/调整路线。可选图片服务不是安装前提。
