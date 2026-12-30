---
name: handoff
description: Write a session handoff document so a fresh session can continue seamlessly. Use when the user says "handoff", "wrap up", "save state for next session", or before /clear.
---

Create `handoff.md` in the project root (overwrite the previous one — one live handoff, not a log). Summarize this conversation succinctly, covering:

1. **Where we started** — the original request/goal.
2. **Decisions locked in** — with brief reasoning.
3. **What shipped** — files created/changed, features completed.
4. **Key files for next session** — the exact paths a new agent should read first.
5. **Running state** — how to build/run/test right now, any in-progress or known-broken state.
6. **What's left** — next tasks in priority order.
7. **Open questions** — anything unresolved.

Write it so a new agent (or you, after /clear) could pick up exactly where we left off without re-reading the conversation. After writing it, tell me it's ready and that I can /clear and start fresh from that file.
