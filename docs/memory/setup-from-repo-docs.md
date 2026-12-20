---
name: setup-from-repo-docs
description: "Everything installed or built must be reproducible from the repos alone: pins, install scripts, patches and SETUP docs"
metadata:
  type: feedback
  modified: 2026-12-20T13:12:39.881Z
---

Every tool set up for the user (apt packages, source builds such as OpenMVS, patches, flatpaks, MCP servers) must be documented so that someone can set it up by reading the repo alone: pin versions in setup/pins.sh, add the step to install.sh, keep patches in setup/patches/ with the reason, and explain it in SETUP.md (what, why, how to check it works). Same for the wizard and other app repos (README/CONTRIBUTING).

**Why:** the user said on 2026-12-20: "remember that one should be able to set this up by reading the repo, so document everything well" (while COLMAP/OpenMVS were being set up for scanning). CLAUDE.md already asks to update pins and SETUP.md when adding a tool.

**How to apply:** never leave a hand-run install or build undocumented; when a build needs a fix, commit the patch and the reason. Related: [[use-makefiles]], [[auto-commit-and-logs]].
