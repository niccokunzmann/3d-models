# Setting up this workspace on another machine

Everything outside git (`vendor/`, `apps/`, `.venv/`, `export/node_modules/`, Blender and its add-ons,
the Claude Code MCP server and plugin) is rebuilt by **`./install.sh`** from pinned versions:

| What | Where it comes from | Pinned by |
|---|---|---|
| Blender 5.3 | Flathub `org.blender.Blender` (user install) | commit in `setup/pins.sh` (best effort) |
| Ultimaker Cura (slicer) | Flathub `com.ultimaker.cura` (user install) | latest |
| F3D (3D viewer: STL, 3MF, GLB) | Flathub `io.github.f3d_app.f3d` (user install) | latest |
| Source checkouts in `vendor/` | GitHub | git commit per repo in `setup/pins.sh` |
| Release files in `apps/dl/` | GitHub releases | SHA-256 per file in `setup/pins.sh` |
| Python tools in `.venv/` (build123d, PyMeshLab, xatlas, tripo3d) | PyPI | `setup/requirements.txt` (full freeze) |
| glTF-Transform in `export/` | npm | `export/package-lock.json` |
| ArmorPaint | built from `vendor/armorpaint` | its commit |
| Blender add-ons: Building Tools, RetopoFlow, Tripo | release zips | SHA-256 |
| Blender MCP (Rust) server + Blender extension | release binary + bridge | SHA-256 |
| Blender Agent Skills | Claude Code plugin marketplace `EL4CTEO/blender-skills` | not pinnable (was 2.1.1) |

## Requirements

- Linux x86_64, Debian 13 / Ubuntu (other distros: install the packages in `APT_PACKAGES` yourself)
- `sudo` (only for missing system packages), Internet access, ~3 GB disk
- [uv](https://docs.astral.sh/uv/), Node.js 18+ with npm, [Claude Code](https://claude.com/claude-code)
- A GPU with Vulkan for ArmorPaint (Mesa's software renderer `lavapipe` also works, slowly)

## Steps

```sh
git clone <this repo> 3D && cd 3D
cp .secrets.env.example .secrets.env   # optional: Poly Pizza / Sketchfab keys, never committed
./install.sh                           # all steps; safe to re-run
./install.sh check                     # verify
```

Then restart Claude Code, open Blender (`blender`) and ask Claude to build something.
Single steps: `./install.sh system blender vendor downloads apps python node armorpaint addons mcp plugin hooks check`.

## Commands installed in `~/.local/bin`

`blender`, `cura` and `f3d` (flatpak wrappers), `rust-blender-mcp`, `armorpaint`, `material-maker`, `autoremesher`, `gltfpack`, `gltf-transform`.
`reuse` is installed with `uv tool`.

## Notes

- **Flatpak sandbox**: inside the flatpak, Blender's `XDG_DATA_HOME` is `~/.var/app/org.blender.Blender/data`.
  The Rust MCP bridge writes its instance files there, so the MCP server is registered with that
  `XDG_DATA_HOME`. The `blender` wrapper resets `XDG_DATA_HOME` so flatpak still finds its installation.
- **AutoRemesher** is extracted from its AppImage, so it does not need `libfuse2`.
- **Qubes OS AppVMs**: packages installed with apt are lost at reboot. Install `APT_PACKAGES` in the
  template VM; everything else lives in the home directory and persists.
- **Updating a tool**: change its pin in `setup/pins.sh` (commit / URL + SHA-256), re-run `./install.sh`,
  and commit the pin change. For Python: `uv pip install -U ...` then `uv pip freeze > setup/requirements.txt`.
- The old Python Blender MCP (ahujasid/blender-mcp) is superseded by the Rust server and not installed.
