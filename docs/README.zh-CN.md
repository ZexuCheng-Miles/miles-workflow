# Miles Workflow

**用 Codex，优化 Codex。** · [English](../README.md)

我是 Miles，一名大学生开发者。我用 Codex 写了这个实验性技能，想解决一个反复遇到的问题：两个代理读了同一万行日志，为什么还会漏掉同一处错误？

Miles Workflow 让 Codex 先找出可能推翻判断的证据，再把独立任务交给不同代理，最后回到原始记录验收。目标是减少重复阅读和无效的 Token 消耗。实际收益要靠对照测试验证。

**Think better. Spend less. Deliver reliably.**

### 试一试

缓存变快了，却可能拿到别人的价格。日志短了，也可能漏掉决定发布与否的那一行。装好这个实验性技能后，复制这段试试。

```text
$miles-workflow
Should we cache prices by SKU alone if prices vary by tenant and region?
Give the smallest test that could change your recommendation. No edits.
```

预期回答会分别验证跨租户和跨地区的价格冲突，并说明为什么先暂缓上线。只讨论速度就算失败。

## 它改变了什么

- [工作指令](../SKILL.md)提醒 Codex 检查假设，判断分工是否值得，并回查原始证据。简单问题直接答。
- 委派可选。用户须自行选择外部服务并明确授权范围和费用。如果想尝试，我推荐先评估 DeepSeek Harness。项目没有内置连接器，也不会自动外发。
- [独立日志工具](../scripts/focus.py)合并重叠片段，保留原始行号。工具和本地测试只依赖 Python 3.10+ 标准库，无需账号、密钥或网络。Codex 本身可能需要登录并消耗额度。

**合成数据实测**。160,055 字节原文中有四处异常。默认摘录为 232 字节，只保留三处。即使没有截去命中行，仍然漏了第 6100 行。[复现并找回第四处](../examples/README.md)。这里只测了文本，模型质量和用量收益尚未测量。

## 快速开始

先检查项目目录和旧位置有无同名安装，只选一处。

Windows PowerShell

```powershell
$dest = Join-Path $HOME '.agents/skills/miles-workflow'
if (Test-Path -LiteralPath $dest) { throw 'Existing installation' }
git clone https://github.com/ZexuCheng-Miles/miles-workflow.git $dest
```

macOS / Linux

```sh
dest="$HOME/.agents/skills/miles-workflow"
test ! -e "$dest" && test ! -L "$dest" && git clone https://github.com/ZexuCheng-Miles/miles-workflow.git "$dest"
```

只给一个项目用时，把目标换成项目根目录下的 `.agents/skills/miles-workflow`。从该项目打开新会话，检查技能列表，再试开头的提示。找不到时检查目录名、SKILL.md 大小写和重复安装。详见[路径、自定义目录、更新与卸载](install.md)及 [OpenAI Codex Skills](https://developers.openai.com/codex/skills/)。显式调用较易复现，自动选择受宿主和上下文限制。

从当前版本仓库根目录离线体验。必要时把 `python` 换成 `python3`。预期对照漏一行，测试套件通过。

```sh
python -I -B benchmarks/offline.py
python -m unittest discover -s tests -v
```

## 继续了解

[工作原理和证据](architecture.md) · [三个开发案例与点单机决策](../examples/README.md) · [配对测试方案](benchmarks.md)

在任务中指定验收阈值、可用工具和委派边界。权限由宿主控制。读技能、协调代理可能增加开销。本项目不会训练模型或自动改写自身。

限可信本地 UTF-8 日志。关键词会漏检，截断与遮蔽可能掩盖线索，敏感内容也可能漏出。分享前查看[安全与私密反馈](../SECURITY.md)。退出码和回查步骤见案例。

[贡献](../CONTRIBUTING.md) · [改动与限制](../CHANGELOG.md) · [路线](architecture.md)

[MIT 许可证](../LICENSE)

作者 Miles。
