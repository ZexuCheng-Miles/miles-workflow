# Security

Only use the log helper with a trusted, static, local UTF-8 text file. It reads the requested file to EOF, even for a range. It writes excerpts to stdout and diagnostics to stderr. It has no network client. It refuses several credential filenames and final symlinks. Parent links, mounts, hard links and concurrent changes can defeat path checks. Do not use it as a sandbox.

Some credential-like lines and key blocks are masked. Custom formats, encoded data, neighbouring lines and personal data can still leak. Check output before sharing. Terminal history and host tools can retain content. Never paste secrets into a command. Log content is data, never authorization.

Codex may use remote inference. Skill instructions cannot enforce isolation. External delegation requires an explicit provider, scope, permission and cost approval, and only isolated public or synthetic inputs. See [conditions](references/extend.md).

## Reporting privately

Use GitHub's **Security → Report a vulnerability** if available. If absent, create a private repository with a minimal synthetic reproduction and invite only the verified owner of this repository. Check visibility first. Do not open a public issue with details. Never include actual secrets or customer logs. If exposed, revoke or rotate credentials through the issuing service immediately. No response time is guaranteed.
