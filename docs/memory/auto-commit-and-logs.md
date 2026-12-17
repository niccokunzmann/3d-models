---
name: auto-commit-and-logs
description: "3D repo: commit automatically on main after each finished change; keep docs/decisions.md, docs/prompts.md, docs/memory/ and docs/HANDOVER.md current so another agent can pick up"
metadata:
  type: feedback
  modified: 2026-12-17T19:39:07.922Z
---

After each finished change in /home/user/3D, commit on main without asking: run `make handover` (regenerates docs/prompts.md from the transcripts with keys redacted, copies this memory to docs/memory/), `make lint`, then commit. The pre-commit hook refuses API keys (tools/check-secrets.sh) and REUSE errors.

Keep a decision log: every decision that is not obvious from the code goes into docs/decisions.md (newest first, with the reason). Keep docs/HANDOVER.md (state, machine, open items) current. Prompts are also logged by a UserPromptSubmit hook in .claude/settings.json.

**Why:** the user said "dump the memory make sure another agent can pick things up - always keep a log of your decisions and also remember the promts - ai auto commit from now on" (2026-12-17).

**How to apply:** at the end of each piece of work: update decisions.md/HANDOVER.md if needed, `make handover lint`, commit. Pushing: see [[work-on-main]]. Related: [[use-makefiles]], [[keep-model-versions]].
