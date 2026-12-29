# Changelog

## Unreleased

## v0.1.0

- Document explicit invocation, reversible installation and independent handoffs in English and Chinese.
- Move the helper to `scripts/focus.py`, tests to `tests/` and delegation guidance to `references/`. Update existing script paths before switching.
- Reject empty searches and overlong lines. Report out-of-range selections with exit 3. Improve credential masking.
- Add an offline log comparison with a documented miss, a paired evaluation plan and a CI matrix.

Known limits and rollback appear in [the guide](README.md).
