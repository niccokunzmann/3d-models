#!/bin/sh
# REUSE compliance check (also run by the git pre-commit hook)
set -eu
cd "$(dirname "$0")/.."
exec reuse lint "$@"
