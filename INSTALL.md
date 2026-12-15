# 安装 jee-ppt

安装或更新前请核对[自有技能源码许可](LICENSE)与[商业使用范围](COMMERCIAL.md)。请保留仓库随附的许可和[上游声明](THIRD-PARTY-NOTICES.md)。

当前为 [Jee PPT 0.119.2-public.1](PUBLIC-RELEASE.md) 公开发行版。将仓库根目录装到 Agent 支持的 Skill 目录，目录名用 jee-ppt。

    git clone https://github.com/jigongxian900-dotcom/jee-ppt-skill.git jee-ppt

把下面这段发给你的 Agent 即可安装。

> 请从 https://github.com/jigongxian900-dotcom/jee-ppt-skill 安装 jee-ppt。读取主分支的 README.md 和 SKILL.md，将技能安装到当前 Agent 的技能目录，命名为 jee-ppt。检查现有安装后再更新。按 requirements.txt 配置 Python 环境，用 examples/general-transfer/input.json 实测生成 HTML 和 PPTX，并告诉我版本和安装位置。

## 手动获取

```sh
git clone --depth 1 https://github.com/jigongxian900-dotcom/jee-ppt-skill.git jee-ppt
```

仓库根目录即技能目录：SKILL.md、agents/、scripts/、references/、examples/ 和 assets/ 应一起保留，不只复制 SKILL.md。

将完整目录放在当前 Agent 支持的技能位置，也可在支持 GitHub 的技能安装器中指定仓库根目录。

依赖在隔离环境中安装；不要覆盖伙伴已有 Python 环境：

```sh
python -m venv .venv
# 激活：Windows PowerShell 使用 .venv/Scripts/Activate.ps1；macOS/Linux 使用 source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/preflight.py
python scripts/build.py examples/general-transfer/input.json --out output --pptx
```

四页示例在 Windows 上验证。正式验收时在使用者的 PowerPoint 中复核字体、裁切和编辑效果。本地导出无需图片服务。若主动选择第三方图片服务，该服务接收图片提示词。

早期版本可从 [v0.34.9 快照](https://github.com/jigongxian900-dotcom/jee-ppt-skill/releases/tag/v0.34.9-snapshot.20261113) 获取。

可选的浏览器排版检查需要 Node.js、Playwright 和本地 Chromium。只对可信的本地文件运行。使用已有浏览器时，设置 CHROMIUM_PATH 为浏览器程序路径；未安装可选项不影响离线示例构建。
