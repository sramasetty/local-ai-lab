---
name: new-feature
description: End-to-end workflow for adding a new feature. Use when the user asks to add or build a feature.
---

Follow these steps in order and check in with me between steps 3 and 4:

1. **Understand** — Read the relevant code paths and CLAUDE.md. Summarize in 3–5 sentences how this feature fits the existing architecture.
2. **Plan** — Propose the change set: files to create/modify, data model impact, migration needs. Ask before proceeding.
3. **Test first** — Write the failing tests that describe the expected behavior.
4. **Implement** — Write the minimal code that passes the tests. Match existing patterns in the codebase.
5. **Verify** — Run the full test suite, lint, and typecheck. Fix everything that fails.
6. **Summarize** — Report what changed, what you deliberately did NOT do, and any follow-ups.
