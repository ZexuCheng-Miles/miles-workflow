# How the workflow is meant to run

```mermaid
flowchart TD
 A[Task] --> B{Simple?}
 B -->|Yes| C[Answer directly]
 B -->|No| D[Identify assumptions and acceptance checks]
 D --> E{Independent work worth the overhead?}
 E -->|No| F[Work in current context]
 E -->|Yes and authorized| G[Optional handoff with evidence and boundaries]
 F --> H[Verify original evidence and integrated output]
 G --> H
 H --> I[Deliver findings and limitations]
```

The diagram describes instructions, not an enforced runtime. Native agents depend on host support. External delegation is optional and separately gated. The helper is independent of both.

| Claim | Implementation | Check | Limit |
| --- | --- | --- | --- |
| Review assumptions and split work | [Skill](../SKILL.md) | [Decision and handoff rubrics](benchmarks.md) | Experimental prompts, no model results |
| Screen external work | [Reference](../references/extend.md) | Try an unspecified provider with private input. Expect no transfer. | Instructions only |
| Locate incidents with line numbers | [Script](../scripts/focus.py) | [Tests](../tests/test_focus.py) and [fixture](../benchmarks/offline.py) | Keywords miss events, masking is incomplete |
| Offline use without credentials | Same script and tests | Run locally with Python only | Host inference may require authentication and payment |

## Roadmap

First evaluate missed evidence, redundant work and delivery quality in paired trials. Consider budget limits and adaptive delegation only with reliable usage data. No automated self-updates, model training or provider integrations are implemented.
