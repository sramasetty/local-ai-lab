---
name: pr-review
description: Pre-flight check before opening a PR or finishing work. Use when the user says "review this", "ready to merge", or asks for a PR.
---

Run this checklist and report pass/fail per item with evidence:

1. Full test suite passes locally (run it, don't assume).
2. Lint and typecheck clean.
3. No TODOs, console.logs, debuggers, or commented-out code left in the diff.
4. No secrets or hardcoded credentials in the diff.
5. New code has tests covering the happy path and at least one edge case.
6. Error handling present for all I/O, network, and parsing.
7. Diff is logically scoped — flag anything unrelated that got swept in.
8. Docs/README/CLAUDE.md updated if behavior or commands changed.
