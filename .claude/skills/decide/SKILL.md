---
name: decide
description: Log a meaningful architectural or strategic decision to decisions/log.md. Use when the user says "log this decision", or when a significant architecture/tech-stack/strategy choice is finalized.
---

1. Confirm the decision with me in one sentence before logging.
2. Append an entry to `decisions/log.md` (create the file and a `decisions/` folder if missing) in this format:

   ## YYYY-MM-DD — <short title>
   - **Decision:** what was decided.
   - **Reasoning:** why (alternatives considered, trade-offs).
   - **Context:** what prompted it; any constraints.

3. Log decisions, not conversations — one entry per meaningful decision only.
4. If the decision contradicts anything in CLAUDE.md (or should become a standing rule), update CLAUDE.md too and say so.
