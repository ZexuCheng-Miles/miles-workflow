# miles-workflow

A provider-neutral Codex skill for testing decisions, delegating with less context, and finding failures in long logs. No API key or external agent is required.

用一个问题检验决策，用最少的必要材料交接任务，读长日志时保留能回查的行号。

## 试一试

> 两家店每天合计有 20 单顾客排队后离开，每单毛利 12 元，每月营业 26 天。自助点单机每台月租 5,000 元，厂商称能挽回九成弃单。值得签一年吗？

如果一台能覆盖两家店，按厂商估计，每月新增毛利扣除租金后还有 616 元。若每店都要一台，结果变成每月亏 4,384 元。还有一个更便宜的验证办法。先在高峰期记录顾客究竟在等点单还是等出餐。若瓶颈在厨房，加快点单未必能留住顾客。

这个技能鼓励助手找出**会改变结论的问题**，并给出可以动手验证的方法。

## 安装

将仓库克隆到个人技能目录。已有同名技能时请先比较版本，避免覆盖。

**Windows PowerShell**

```powershell
git clone https://github.com/ZexuCheng-Miles/miles-workflow.git "$HOME/.codex/skills/miles-workflow"
```

**macOS / Linux**

```sh
git clone https://github.com/ZexuCheng-Miles/miles-workflow.git "${CODEX_HOME:-$HOME/.codex}/skills/miles-workflow"
```

如果自定义了 Codex 主目录，请使用其下的 `skills/miles-workflow`。在新会话试用 `$miles-workflow`，或直接描述任务。自动选择取决于宿主和当前指令。

## 适用场景

| 任务 | 做法 |
| --- | --- |
| 方案选择 | 写出关键假设、反证和最便宜的验证办法 |
| 多代理协作 | 只拆独立任务，交接必要原文、权限和验收条件，主代理复核 |
| 长日志排查 | 合并相邻命中，保留行号，标明截断或遮蔽 |
| 扩展工具 | 审查来源和权限，在相同样本上验证质量与成本，准备回滚 |

简单问题直接回答。工作流不更改全局配置，不安装钩子，不自动调用外部模型。外部委派完全可选，服务由使用者自行选择并授权。详见 [扩展与委派](extend.md)。

## 本地日志工具

在仓库目录运行。仅需 Python 3.10+ 标准库。把示例文件名换成自己的 UTF-8 文本日志。

```sh
python -I -B focus.py build.log --context 2
python -I -B focus.py build.log --contains "timeout"
python -I -B focus.py build.log --lines 120:145
python -I -B test_focus.py
```

退出码 `0` 表示有匹配且选中片段已完整输出，`1` 表示无匹配或读取失败，`2` 表示参数错误，`3` 表示输出不完整、已遮蔽或范围越界。原始程序是否成功仍需核对其退出码和测试总数。

测试使用临时合成数据，覆盖十万行日志、相邻错误、中文、截断和部分敏感字段。关键词可能漏检，遮蔽规则不能保证清除所有秘密。只在可信的本地文本上使用，分享前请检查输出。

## 文件

- [SKILL.md](SKILL.md) 记录按需使用的工作流程。
- [extend.md](extend.md) 说明工具审查、回滚与可选委派。
- [focus.py](focus.py) 提取带行号的日志片段。
- [test_focus.py](test_focus.py) 离线回归测试。
