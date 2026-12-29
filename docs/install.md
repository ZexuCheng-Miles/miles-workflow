# Installation and rollback / 安装与回滚

Follow [Codex discovery rules](https://developers.openai.com/codex/skills/). Pick one location. 同名技能可能并列出现，先检查用户目录、项目及父级、旧目录，只保留一个加载位置。

| Scope | Directory ending in miles-workflow |
| --- | --- |
| User 用户 | `$HOME/.agents/skills/miles-workflow` |
| Project 项目 | `<repo>/.agents/skills/miles-workflow` |
| Custom Codex home 兼容路径 | `$CODEX_HOME/skills/miles-workflow` |
| Default Codex home 旧路径 | `$HOME/.codex/skills/miles-workflow` |

The first two are the documented choices. Windows CLI 0.180.0-alpha.5.1 exposed the project and Codex-home copies in isolated prompt inspection. Redirecting HOME and USERPROFILE did not reproduce user-wide discovery on this Windows host. With a custom CODEX_HOME, the old default directory was not discovered. Check your host before relying on compatibility paths. No live model invocation was tested.

官方推荐前两种。Windows 隔离测试识别了项目和 Codex 主目录，重定向 HOME 未复现用户级加载。自定义主目录时旧默认位置未加载。请用新会话核对。这里只测了提示清单。

To choose a custom home already set in your shell, substitute the following destination in the README before the conflict check. 自定义主目录须先设置变量，再替换目标并执行重名检查。

```powershell
if (!$env:CODEX_HOME) { throw 'Set CODEX_HOME first' }
$dest = Join-Path $env:CODEX_HOME 'skills/miles-workflow'
```

```sh
dest="${CODEX_HOME:?Set CODEX_HOME first}/skills/miles-workflow"
```

### Reversible update / 可逆更新

1. Inspect `git status --short` and record `git rev-parse HEAD` in the installed copy. If changed, keep the complete directory including ignored files. Never reset it. 记录版本，有改动时连隐藏文件一并保留。
2. Stage the new version outside all skill roots, verify its revision and run the local checks. Use a fresh clone and check the commit against the selected release before switching. 在加载范围外检验新副本，不直接覆盖。
3. Close sessions. Move the old folder to a unique backup outside every scanned directory, then move the tested copy into its exact place. Reopen and check the picker. 关闭会话，将旧版移出扫描范围，再放入新版本，重开核对。
4. To uninstall, move the installed folder outside discovery and restart. To roll back, restore the backup to the vacant path and verify the recorded revision and edits. 卸载时移出扫描范围，回滚时原位恢复备份，核对版本与本地改动。
