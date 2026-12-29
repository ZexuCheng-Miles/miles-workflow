# Contributing

Start with a narrow change and a reproducible synthetic case. Explain the failure, expected behavior and what could regress. Keep the helper standard-library only. Use a short imperative commit subject and separate unrelated changes.

From the root with Python 3.10+ run:

```sh
python -m unittest discover -s tests -v
python -I -B benchmarks/offline.py
git diff --check
git diff --cached --check
```

Include commands, platform, actual results, limitations and rollback in the PR. Check both READMEs, relative links and exit codes. Report missed events alongside reductions. Do not claim model savings from log bytes. A host trial needs separate authorization and anonymized evidence.

Inspect staged files and author email before pushing. Exclude local configs, paths, identities, credentials, real logs and conversations. Ignore rules do not protect tracked files. Report security issues [privately](SECURITY.md).
