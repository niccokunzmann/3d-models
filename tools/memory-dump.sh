#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
# Copy Claude Code's memory for this project (~/.claude/projects/<project>/memory/) into docs/memory/,
# so another agent or machine can pick it up. Session ids are left out.
top=$(git rev-parse --show-toplevel) || exit 1
src="$HOME/.claude/projects/$(printf '%s' "$top" | sed 's/[^A-Za-z0-9]/-/g')/memory"
[ -d "$src" ] || { echo "no memory at $src"; exit 1; }
mkdir -p "$top/docs/memory"
rm -f "$top/docs/memory/"*.md
for f in "$src"/*.md; do
  grep -v -E '^  (originSessionId|node_type):' "$f" > "$top/docs/memory/$(basename "$f")"
done
ls "$top/docs/memory"
