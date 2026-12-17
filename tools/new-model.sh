#!/bin/sh
# Create models/<name>/ from models/_template
set -eu
name=${1:?usage: tools/new-model.sh <model-name>}
case "$name" in *[!a-z0-9-]*|-*|"") echo "use lowercase letters, digits and hyphens" >&2; exit 2;; esac
cd "$(dirname "$0")/.."
dest="models/$name"
[ -e "$dest" ] && { echo "$dest already exists" >&2; exit 1; }
cp -r models/_template "$dest"
sed -i "s/MODEL_NAME/$name/g" "$dest/README.md" "$dest/VERSIONS.md" "$dest/export/README.md"
for d in sources export renders; do touch "$dest/$d/.gitkeep"; done
echo "created $dest"
