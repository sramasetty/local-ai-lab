---
paths:
  - "src/db/**"
---

Database rule: never modify files under src/db/migrations by hand — generate migrations with the ORM's migrate command instead. Never run destructive SQL (DROP, TRUNCATE, DELETE without WHERE) without explicit user approval.
