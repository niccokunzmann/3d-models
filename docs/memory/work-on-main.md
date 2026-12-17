---
name: work-on-main
description: "3D repo: commit directly on main, never create feature branches; remote uses ssh; commit and push automatically"
metadata:
  type: feedback
  modified: 2026-12-17T19:41:56.741Z
---

In the 3D repo (/home/user/3D, remote git@github.com:niccokunzmann/3d-models.git, ssh), always commit on `main`; do not create feature branches.

**Why:** the user said "no, always work on main" when I had put commits on a branch (2026-12-17), and asked for the ssh remote URL instead of https.

**How to apply:** commit on main and push with plain `git push` over ssh, automatically after each finished change (see [[auto-commit-and-logs]]). Related: [[reuse-licensing-per-model]].
