---
name: fix-bug
description: Root-cause workflow for fixing a bug. Use when the user reports something broken or an error.
---

Do not jump to a fix. Follow this order:

1. **Reproduce** — Find or write a failing test that demonstrates the bug. If you can't reproduce, say so and ask for more details instead of guessing.
2. **Diagnose** — Trace the root cause. State it in one sentence before changing anything.
3. **Fix** — Make the smallest change that fixes the root cause (not the symptom).
4. **Check neighbors** — Look for similar bugs of the same class elsewhere; report, don't fix unasked.
5. **Verify** — Run the failing test plus the full suite. Confirm no regressions.
