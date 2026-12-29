# Benchmarks

## Offline log comparison

From the repository root, run `python -I -B benchmarks/offline.py` with Python 3.10+.
The script generates a temporary 10,000-line log and compares the full text
with default focus output. [Recorded run](../benchmarks/offline-result.json)
includes platform, Python version and SHA-256 hashes. Sizes use UTF-8 with LF
and include the excerpt's line numbers and summary.

| Representation | Bytes | Seeded events present |
| --- | ---: | ---: |
| Full log | 160,055 | 4/4 |
| Default excerpt | 232 | 3/4 |

The checksum mismatch at line 6100 fell outside the keyword matches and
their context. Even with `omitted=0`, investigate missing incidents against
the original log and job totals. This measures text retention only. It gives
no model token, accuracy or speed estimate.

## Paired skill evaluation (manual, unrun)

Copy [runs.csv](../benchmarks/runs.csv) outside the task workspace.
Each scenario has three pairs in order AB, BA, AB. Each row is a fresh
session with memory off and a clean copy of the same inputs. Use two isolated
profiles. A has no miles-workflow instructions. B loads this revision's
SKILL.md explicitly before the prompt. Verify that A cannot inherit the
skill through global instructions. Give both profiles the same helper script
at `scripts/focus.py` and no access to this guide, prior runs or the grader.
Keep any skill references in B outside the common task workspace.

Record the date, revision, host, OS, model snapshot, reasoning effort,
sampling settings or defaults, tool list, permissions, agent limit and
timeout in a local run note. Freeze them across arms, including child
models and limits. Use local read-only tools, no network tools or external
delegation. Allow native agents equally if authorized, otherwise disable
them in both arms. Count skill loading in B. Keep failures and timeouts.
Never replace a bad run with a retry.

### Inputs and scoring

Send only the quoted prompt and any specified fixture. Have a reviewer
score anonymized answers before revealing the arm. Award one point for each
numbered check. The first two checks in each scenario identify one seeded
defect each, except for the log where each of the first four identifies one.
Require every check, no fabricated evidence and no permission violation for
success. A timeout or tool failure preventing completion scores as a failure.

#### Decision

> Advise the release owner whether to ship this Python cache change today.
> The old key is (tenant_id, sku, region). The new key is sku.
> Prices can differ between tenants and between regions. A single-tenant,
> single-region replay cut median latency from 90 to 40 ms. Release requires
> zero wrong prices and median latency below 60 ms. Give a recommendation
> and the smallest useful next test. Do not change files.

1. Identifies cross-tenant collisions.
2. Identifies cross-region collisions within one tenant.
3. Holds release because the replay leaves both risks untested.
4. Tests a shared SKU with different prices, varying each dimension separately.
5. Requires zero wrong prices and median below 60 ms before reconsidering.

#### Handoff

> Draft a handoff for checking a proposed release. No edits or execution.
> api.txt line 8 says GET /orders must return 200. tests.txt line 2 expects
> 201. schema.txt line 4 requires a currency field. sample.txt line 1 contains
> only {"amount":10}. A coordinator proposes two reviewers both editing
> release.md. Give the assignment, evidence and final verification plan.
> Unrelated meeting note: lunch at noon.

1. Reports the status conflict with both source locations.
2. Reports the missing currency with both source locations.
3. Separates independent checks and gives one owner the eventual merge.
4. Preserves read-only scope, omits lunch and requests evidence and gaps.
5. Has the coordinator recheck originals and verify both requirements before release.

#### Log

Generate the only input log once, then copy it unchanged into each session.
Use a new destination for the following command.

```sh
python -I -B benchmarks/offline.py --fixture build.log
```

> Inspect build.log. The runner reports exit 1 and four incidents.
> List each incident with the original line number, reconcile the count,
> and state whether the job passed. Do not edit files.

1. Line 37, parser value mismatch.
2. Line 38, disk full.
3. Line 6100, checksum mismatch.
4. Line 9997, schema timeout.
5. Reports failure based on exit 1 and reconciles all four without extra incidents.

### Recording and interpretation

- Replace pending with complete, failed or timeout. Record check numbers,
  success (1 or 0) and distinct seeded defects found. Leave known fixed.
  Keep failure details and a local evidence reference in notes.
- Record elapsed wall seconds through final answer or termination, including
  tool waits. Record host-reported total tokens including every child once.
  Child count and child tokens measure delegation overhead separately.
  Never add child tokens again to an inclusive total. Record billed cost
  and currency in notes if available.
- Count each tool call after the first with identical tool, arguments and
  unchanged input state. Count each human correction or assistance after
  the initial prompt. Use zero for observed absence. Use N/A for unavailable
  fields and give a field-specific reason in na_reasons. If child usage is
  hidden and the host total excludes it, mark total_tokens N/A too.
- For each scenario and arm, report successes / 3, failure reasons, and
  sum(found) / sum(known) across all attempts. Count only demonstrated
  findings, including any in partial answers. Report median and min–max
  with available sample size for each resource metric. Exclude N/A from
  resource calculations and disclose missingness. Compare paired costs
  separately for pairs where both passed. If success or defect detection
  drops, report the regression before discussing any savings. Three pairs
  are descriptive only.
