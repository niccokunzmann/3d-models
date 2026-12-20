#!/usr/bin/env bash
# Reproducible setup of the Blender + Claude 3D workspace. See SETUP.md.
# Idempotent: safe to re-run; it verifies pins and skips finished steps.
#
#   ./install.sh            everything
#   ./install.sh STEP...    only some steps (see "steps" below)
#   ./install.sh check      verify the installation
set -euo pipefail

REPO="$(cd "$(dirname "$0")" && pwd)"
cd "$REPO"
. setup/pins.sh

BIN="$HOME/.local/bin"
APPS="$REPO/apps"
DL="$APPS/dl"
VENDOR="$REPO/vendor"
FLATPAK_DATA="$HOME/.var/app/$BLENDER_FLATPAK_ID/data"   # Blender's sandboxed XDG_DATA_HOME
RBM_HOME="$FLATPAK_DATA/rust-blender-mcp/bin"
# Optional API keys (never commit them): environment or git-ignored .secrets.env
[ -f "$REPO/.secrets.env" ] && . "$REPO/.secrets.env"

say() { printf '\n\033[1m== %s\033[0m\n' "$*"; }
need() { command -v "$1" >/dev/null || { echo "missing command: $1 ($2)" >&2; exit 1; }; }

step_system() {
  say "System packages"
  local missing=()
  for p in $APT_PACKAGES; do dpkg -s "$p" >/dev/null 2>&1 || missing+=("$p"); done
  if [ ${#missing[@]} -gt 0 ]; then
    echo "installing: ${missing[*]}"
    sudo apt-get install -y "${missing[@]}"
  else
    echo "all present"
  fi
  need uv   "https://docs.astral.sh/uv/getting-started/installation/"
  need npm  "Node.js 18+"
  need claude "Claude Code: https://claude.com/claude-code"
  flatpak --user remote-add --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
  uv tool install --quiet reuse || true
}

step_blender() {
  say "Blender $BLENDER_VERSION (flatpak)"
  flatpak --user install --noninteractive -y --or-update flathub "$BLENDER_FLATPAK_ID"
  local cur; cur=$(flatpak --user info "$BLENDER_FLATPAK_ID" | awk '/Commit:/{print $2}')
  if [ "$cur" != "$BLENDER_FLATPAK_COMMIT" ]; then
    flatpak --user update --noninteractive -y --commit="$BLENDER_FLATPAK_COMMIT" "$BLENDER_FLATPAK_ID" \
      || echo "WARNING: pinned Blender commit not available on Flathub; using $cur"
  fi
  mkdir -p "$BIN"
  # "blender" command for tools that look for it on PATH (blender-skills runner, rust-blender-mcp).
  # flatpak finds its user installation via XDG_DATA_HOME, so pin it.
  cat > "$BIN/blender" <<EOF
#!/bin/sh
XDG_DATA_HOME="\$HOME/.local/share" exec flatpak run --user --filesystem=/tmp $BLENDER_FLATPAK_ID "\$@"
EOF
  chmod +x "$BIN/blender"
}

step_cura() {
  say "Ultimaker Cura and OrcaSlicer (flatpak, slicers) and F3D (flatpak, 3D viewer)"
  flatpak --user install --noninteractive -y --or-update flathub "$CURA_FLATPAK_ID"
  flatpak --user install --noninteractive -y --or-update flathub "$ORCA_FLATPAK_ID"
  flatpak --user install --noninteractive -y --or-update flathub "$F3D_FLATPAK_ID"
}

step_vendor() {
  say "Source checkouts (vendor/)"
  mkdir -p "$VENDOR"
  echo "$VENDOR_REPOS" | while read -r name url commit; do
    [ -z "$name" ] && continue
    local d="$VENDOR/$name"
    if [ "$(git -C "$d" rev-parse HEAD 2>/dev/null || true)" = "$commit" ]; then echo "ok   $name"; continue; fi
    [ -d "$d/.git" ] || git init -q "$d"
    git -C "$d" remote remove origin 2>/dev/null || true
    git -C "$d" remote add origin "$url"
    git -C "$d" fetch -q --depth 1 origin "$commit"
    git -C "$d" checkout -q --detach FETCH_HEAD
    echo "set  $name @ $commit"
  done
}

step_downloads() {
  say "Release downloads (apps/dl/, SHA-256 verified)"
  mkdir -p "$DL"
  echo "$DOWNLOADS" | while read -r file url sha; do
    [ -z "$file" ] && continue
    if ! echo "$sha  $DL/$file" | sha256sum -c --quiet - 2>/dev/null; then
      curl -fsSL --retry 3 -o "$DL/$file.part" "$url"
      echo "$sha  $DL/$file.part" | sha256sum -c --quiet - || { echo "CHECKSUM MISMATCH: $file" >&2; rm -f "$DL/$file.part"; exit 1; }
      mv "$DL/$file.part" "$DL/$file"
    fi
    echo "ok   $file"
  done
}

step_apps() {
  say "Apps (apps/) and launchers ($BIN)"
  mkdir -p "$BIN"
  cd "$APPS"
  [ -x gltfpack/gltfpack ] || { unzip -o -q dl/gltfpack-ubuntu.zip -d gltfpack; chmod +x gltfpack/gltfpack; }
  [ -x material_maker_1_8_linux/material_maker.x86_64 ] || tar xzf dl/material_maker_1_8_linux.tar.gz
  if [ ! -x autoremesher/squashfs-root/AppRun ]; then   # extracted: works without libfuse2
    mkdir -p autoremesher && cp dl/autoremesher-1.2.0.AppImage autoremesher/ && chmod +x autoremesher/*.AppImage
    (cd autoremesher && ./autoremesher-1.2.0.AppImage --appimage-extract >/dev/null)
  fi
  cd "$REPO"
  launcher() { printf '#!/bin/sh\n%s\n' "$2" > "$BIN/$1"; chmod +x "$BIN/$1"; }
  launcher gltfpack       "exec \"$APPS/gltfpack/gltfpack\" \"\$@\""
  launcher material-maker "cd \"$APPS/material_maker_1_8_linux\" && exec ./material_maker.x86_64 \"\$@\""
  launcher autoremesher   "exec \"$APPS/autoremesher/squashfs-root/AppRun\" \"\$@\""
  launcher armorpaint     "cd \"$VENDOR/armorpaint/paint/build/out\" && exec ./ArmorPaint \"\$@\""
  launcher gltf-transform "exec \"$REPO/export/node_modules/.bin/gltf-transform\" \"\$@\""
  launcher cura          "XDG_DATA_HOME=\"\$HOME/.local/share\" exec flatpak run --user --filesystem=home $CURA_FLATPAK_ID \"\$@\""
  launcher f3d           "exec flatpak run --user --filesystem=home $F3D_FLATPAK_ID \"\$@\""
  launcher orca-slicer   "exec flatpak run --user $ORCA_FLATPAK_ID \"\$@\""
  launcher rust-blender-mcp "XDG_DATA_HOME=\"$FLATPAK_DATA\" exec \"$RBM_HOME/rust-blender-mcp\" \"\$@\""
}

step_armorpaint() {
  say "ArmorPaint (build from vendor/armorpaint)"
  local stamp="$VENDOR/armorpaint/paint/build/.built-from"
  local head; head=$(git -C "$VENDOR/armorpaint" rev-parse HEAD)
  if [ -x "$VENDOR/armorpaint/paint/build/out/ArmorPaint" ] && [ "$(cat "$stamp" 2>/dev/null)" = "$head" ]; then
    echo "up to date"; return
  fi
  (cd "$VENDOR/armorpaint/paint" && ../base/make --compile)
  [ -x "$VENDOR/armorpaint/paint/build/out/ArmorPaint" ] || cp "$VENDOR/armorpaint/paint/build/Release/ArmorPaint" "$VENDOR/armorpaint/paint/build/out/"
  echo "$head" > "$stamp"
}

step_scan() {
  say "3D scanning: COLMAP + ffmpeg (apt), OpenMVS (build from vendor/openMVS, CPU only)"
  local missing=()
  for p in $SCAN_APT_PACKAGES; do dpkg -s "$p" >/dev/null 2>&1 || missing+=("$p"); done
  [ ${#missing[@]} -gt 0 ] && sudo apt-get install -y "${missing[@]}"
  local src="$VENDOR/openMVS" patch="$REPO/setup/patches/openmvs-2.4.0-opencv-4.10.patch"
  # Debian 13 ships OpenCV 4.10, which has no JPEG XL writer flag (OpenMVS 2.4 expects 4.11+)
  if ! git -C "$src" apply -R --check "$patch" 2>/dev/null; then git -C "$src" apply "$patch"; fi
  local stamp="$src/build/.built-from" head; head=$(git -C "$src" rev-parse HEAD)
  if [ -x "$src/build/bin/DensifyPointCloud" ] && [ "$(cat "$stamp" 2>/dev/null)" = "$head" ]; then
    echo "up to date"; return
  fi
  cmake -S "$src" -B "$src/build" -G Ninja -DCMAKE_BUILD_TYPE=Release -DVCG_ROOT="$VENDOR/VCG" \
    -DOpenMVS_USE_CUDA=OFF -DOpenMVS_USE_PYTHON=OFF
  cmake --build "$src/build" -j "$(nproc)"
  echo "$head" > "$stamp"
}

step_python() {
  say "Python venv (.venv) from setup/requirements.txt"
  uv venv --allow-existing --python "$PYTHON_VERSION" .venv
  uv pip install --python .venv/bin/python -r setup/requirements.txt
}

step_node() {
  say "glTF-Transform (export/, from package-lock.json)"
  npm ci --prefix "$REPO/export" --no-audit --no-fund
}

step_addons() {
  say "Blender add-ons"
  "$BIN/blender" --background --python-exit-code 1 --python "$REPO/setup/blender_addons.py" -- "$DL" 2>&1 \
    | grep -E '^(installed|FAILED|enabled)'
}

step_mcp() {
  say "Rust Blender MCP + Claude Code registration"
  local tmp="$APPS/rust-blender-mcp"
  mkdir -p "$tmp"
  tar xzf "$DL/rust-blender-mcp-x86_64-unknown-linux-gnu.tar.gz" -C "$tmp" --strip-components=1
  cp "$DL/bmcp_bridge-linux-x64.so" "$tmp/libbmcp_bridge.so"
  # Copies itself + bridge to $RBM_HOME and installs the Blender extension
  XDG_DATA_HOME="$FLATPAK_DATA" "$tmp/rust-blender-mcp" install --blender "$BIN/blender"
  local envs=(-e "XDG_DATA_HOME=$FLATPAK_DATA" -e "BLENDER_PATH=$BIN/blender")
  [ -n "${BMCP_POLYPIZZA_KEY:-}" ]   && envs+=(-e "BMCP_POLYPIZZA_KEY=$BMCP_POLYPIZZA_KEY")
  [ -n "${BMCP_SKETCHFAB_TOKEN:-}" ] && envs+=(-e "BMCP_SKETCHFAB_TOKEN=$BMCP_SKETCHFAB_TOKEN")
  claude mcp remove blender -s user >/dev/null 2>&1 || true
  claude mcp add blender -s user "${envs[@]}" -- "$RBM_HOME/rust-blender-mcp"
}

step_plugin() {
  say "Claude Code plugin: Blender Agent Skills"
  claude plugin marketplace add "$BLENDER_SKILLS_MARKETPLACE" || true
  claude plugin install "$BLENDER_SKILLS_PLUGIN" || true
}

step_hooks() {
  say "Git pre-commit hook (REUSE check, no API keys)"
  [ -d .git ] || { echo "not a git checkout; skipped"; return; }
  printf '#!/bin/sh\ntop="$(git rev-parse --show-toplevel)"\n"$top/tools/check-secrets.sh" || exit 1\nexec "$top/tools/check-licenses.sh" --quiet || { echo "REUSE check failed: run tools/check-licenses.sh" >&2; exit 1; }\n' > .git/hooks/pre-commit
  chmod +x .git/hooks/pre-commit
}

step_check() {
  say "Check"
  local bad=0
  t() { if eval "$2" >/dev/null 2>&1; then echo "ok   $1"; else echo "FAIL $1"; bad=1; fi; }
  t "blender $BLENDER_VERSION"   "'$BIN/blender' --version | grep -q 'Blender $BLENDER_VERSION'"
  t "python tools"               ".venv/bin/python -c 'import build123d, pymeshlab, xatlas, tripo3d'"
  t "gltf-transform"             "'$BIN/gltf-transform' --version"
  t "gltfpack"                   "'$BIN/gltfpack' -v; true"
  t "cura"                      "flatpak --user info $CURA_FLATPAK_ID"
  t "f3d"                       "flatpak --user info $F3D_FLATPAK_ID"
  t "orcaslicer"                "flatpak --user info $ORCA_FLATPAK_ID"
  t "armorpaint binary"          "test -x '$VENDOR/armorpaint/paint/build/out/ArmorPaint'"
  t "material-maker"             "test -x '$APPS/material_maker_1_8_linux/material_maker.x86_64'"
  t "autoremesher"               "test -x '$APPS/autoremesher/squashfs-root/AppRun'"
  t "rust-blender-mcp doctor"    "'$BIN/rust-blender-mcp' doctor --blender '$BIN/blender' | grep -q 'extension: installed'"
  t "claude mcp blender"         "claude mcp get blender | grep -q Connected"
  t "blender-skills plugin"      "claude plugin list | grep -q blender-agent-skills"
  t "colmap (scan)"              "colmap help | grep -q COLMAP"
  t "ffmpeg (scan)"              "ffmpeg -version"
  t "openmvs (scan)"             "test -x '$VENDOR/openMVS/build/bin/DensifyPointCloud'"
  t "REUSE compliant"            "reuse lint --quiet"
  return $bad
}

ALL=(system blender cura vendor downloads apps python node armorpaint scan addons mcp plugin hooks check)
steps=("$@"); [ ${#steps[@]} -eq 0 ] && steps=("${ALL[@]}")
for s in "${steps[@]}"; do
  declare -F "step_$s" >/dev/null || { echo "unknown step: $s (steps: ${ALL[*]})" >&2; exit 2; }
  "step_$s"
done
