---
name: auto-commit-and-logs
description: "3D repo: commit AND push automatically on main after each finished change; keep docs/decisions.md, docs/memory/ and docs/HANDOVER.md current so another agent can pick up"
metadata:
  type: feedback
  modified: 2026-12-17T19:41:56.739Z
---

After each finished change in /home/user/3D, commit on main and push without asking: `make handover` (copies this memory to docs/memory/), `make lint`, `git commit`, `git push` (ssh). The pre-commit hook refuses API keys (tools/check-secrets.sh) and REUSE errors.

Keep a decision log: every decision that is not obvious from the code goes into docs/decisions.md (newest first, with the reason). Keep docs/HANDOVER.md (state, machine, open items) current.

No prompt log: docs/prompts.md and its hook were removed; the user said "prompts.md is not needed after a restart".

**Why:** the user said "dump the memory make sure another agent can pick things up - always keep a log of your decisions ... ai auto commit from now on" and answered "yes" to also pushing automatically (2026-12-17).

**How to apply:** at the end of each piece of work: update decisions.md / HANDOVER.md if needed, `make handover lint`, commit, push. Related: [[work-on-main]], [[use-makefiles]], [[keep-model-versions]].
