#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
# Refuse a commit that contains an API key: any value from .secrets.env or a 32-character hex string
# in the staged changes. Used by the git pre-commit hook (install.sh hooks).
top=$(git rev-parse --show-toplevel) || exit 1
diff=$(git -C "$top" diff --cached -U0 --no-color | grep '^+' | grep -v '^+++')
bad=0
if [ -f "$top/.secrets.env" ]; then
  for v in $(sed -n 's/^[A-Za-z_][A-Za-z0-9_]*=["'"'"']\{0,1\}\([^"'"'"' ]\{8,\}\).*/\1/p' "$top/.secrets.env"); do
    printf '%s\n' "$diff" | grep -qF -- "$v" && { echo "secret from .secrets.env in the staged changes" >&2; bad=1; }
  done
fi
printf '%s\n' "$diff" | grep -qE '(^|[^0-9a-fA-F])[0-9a-fA-F]{32}([^0-9a-fA-F]|$)' && {
  printf '%s\n' "$diff" | grep -nE '(^|[^0-9a-fA-F])[0-9a-fA-F]{32}([^0-9a-fA-F]|$)' | grep -v -E 'sketchfab\.com/(3d-models|models)/|"uid"|"url"|"edit"|ivy-leaf-' | grep -q . &&
    { echo "a 32-character hex string (API key?) is in the staged changes" >&2; bad=1; }
}
exit $bad
