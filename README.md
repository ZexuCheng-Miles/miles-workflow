# Miles Workflow

**Built with Codex, for Codex.** · [中文说明](docs/README.zh-CN.md)

I’m Miles, a university student building tools with Codex. I built this experimental skill to answer a question I kept coming back to. How can two agents read the same 10,000 lines and still miss the same error?

Miles Workflow asks Codex to challenge its first answer, split independent work across agents and verify the result against the original evidence. The goal is to spend fewer tokens on repeated work. We test that goal instead of promising a fixed saving.

**Think better. Spend less. Deliver reliably.**

我是大学生开发者 Miles。我用 Codex 优化 Codex 的工作流，探索怎样减少重复阅读和 Token 消耗，让多个代理分工、交接、复核。外部委派可选，须由你指定并授权代理。想尝试时，我推荐先评估 DeepSeek Harness。

### Try it

A faster cache can serve the wrong customer’s price. A shorter log can hide the one failing check. Try this with the experimental skill installed:

```text
$miles-workflow
Should we cache prices by SKU alone if prices vary by tenant and region?
Give the smallest test that could change your recommendation. No edits.
```

Look for two collision tests, one per dimension, and a reason to hold the change. If the answer only recommends a faster cache, the review failed.

## What changes?

- The [skill](SKILL.md) asks Codex to challenge assumptions, decide whether a handoff earns its overhead and recheck primary evidence. Simple questions go straight to an answer.
- Delegation is optional. External work needs a provider chosen by the user and explicit scope and cost approval. I recommend evaluating DeepSeek Harness if you want to try external delegation. No connector is bundled and nothing is sent automatically.
- The independent [log helper](scripts/focus.py) prints overlapping matches once, with original line numbers. Python 3.10+ standard library only. No account, API key or network needed for the helper or local tests. Codex itself may require authentication and incur charges.

**Before / after, measured on synthetic data.** A 160,055-byte log contained four incidents. The default 232-byte excerpt retained three. Line 6100 was missing even though no selected lines were omitted. [Reproduce and recover the fourth](examples/README.md). This is a text comparison. Model savings and quality are unmeasured.

## Quick start

Check for existing copies first, including project and legacy directories. Install in **one** scope only.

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

For one project, substitute `.agents/skills/miles-workflow` under the project root. Start a new Codex session there, check the skill picker and try the prompt above. If absent, check the folder name, case of SKILL.md and duplicate names. See [paths, custom homes, update and removal](docs/install.md) and [OpenAI Codex Skills](https://developers.openai.com/codex/skills/). Explicit invocation is the most reproducible option. Automatic selection varies by host and available context.

For a local trial from this checkout, run the following. Substitute `python3` if needed. Expect one missed line in the comparison and a green test suite.

```sh
python -I -B benchmarks/offline.py
python -m unittest discover -s tests -v
```

## Where to go next

[Flow and evidence](docs/architecture.md) · [Three developer exercises and a retail decision](examples/README.md) · [Paired benchmark plan](docs/benchmarks.md)

Set your own acceptance thresholds, allowed tools and delegation limits in the task. The host controls permissions. Reading the skill and coordinating agents may increase cost. These instructions neither train the model nor update themselves.

Use trusted local UTF-8 logs only. Keywords can miss errors. Clipping and masking can hide context or expose secrets. See [security and reporting](SECURITY.md) before sharing output. Exit codes and recovery steps are in the examples.

[Contribute](CONTRIBUTING.md) · [Changes and limits](CHANGELOG.md) · [Roadmap](docs/architecture.md)

[MIT License](LICENSE)

By Miles.
