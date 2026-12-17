---
name: work-on-main
description: "3D repo: commit directly on main, never create feature branches; remote uses ssh"
metadata:
  type: feedback
  modified: 2026-12-17T19:39:07.960Z
---

In the 3D repo (/home/user/3D, remote git@github.com:niccokunzmann/3d-models.git, ssh), always commit on `main`; do not create feature branches.

**Why:** the user said "no, always work on main" when I had put commits on a branch (2026-12-17), and asked for the ssh remote URL instead of https.

**How to apply:** commit on main (automatically, see [[auto-commit-and-logs]]); push to origin main with plain `git push` over ssh when the user asks (they asked whether auto-push is wanted on 2026-12-17: check docs/decisions.md for the answer). Related: [[reuse-licensing-per-model]].
