# Setting up this workspace on another machine

Everything outside git (`vendor/`, `apps/`, `.venv/`, `export/node_modules/`, Blender and its add-ons,
the Claude Code MCP server and plugin) is rebuilt by **`./install.sh`** from pinned versions:

| What | Where it comes from | Pinned by |
|---|---|---|
| Blender 5.3 | Flathub `org.blender.Blender` (user install) | commit in `setup/pins.sh` (best effort) |
| Ultimaker Cura (slicer) | Flathub `com.ultimaker.cura` (user install) | latest |
| OrcaSlicer (slicer, AGPL-3.0) | Flathub `com.orcaslicer.OrcaSlicer` (user install, launcher `orca-slicer`) | latest (2.5.4 on 2026-12-20) |
| F3D (3D viewer: STL, 3MF, GLB) | Flathub `io.github.f3d_app.f3d` (user install) | latest |
| Source checkouts in `vendor/` | GitHub | git commit per repo in `setup/pins.sh` |
| Release files in `apps/dl/` | GitHub releases | SHA-256 per file in `setup/pins.sh` |
| Python tools in `.venv/` (build123d, PyMeshLab, xatlas, tripo3d) | PyPI | `setup/requirements.txt` (full freeze) |
| glTF-Transform in `export/` | npm | `export/package-lock.json` |
| ArmorPaint | built from `vendor/armorpaint` | its commit |
| Blender add-ons: Building Tools, RetopoFlow, Tripo | release zips | SHA-256 |
| Blender MCP (Rust) server + Blender extension | release binary + bridge | SHA-256 |
| Blender Agent Skills | Claude Code plugin marketplace `EL4CTEO/blender-skills` | not pinnable (was 2.1.1) |
| 3D scanning: ffmpeg, COLMAP 3.10 (CPU) | Debian packages (`SCAN_APT_PACKAGES`) | Debian 13 version |
| 3D scanning: OpenMVS 2.4.0 + VCG | built from `vendor/openMVS` (CPU only) by `./install.sh scan` | commits in `setup/pins.sh`, patch in `setup/patches/` |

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
Single steps: `./install.sh system blender vendor downloads apps python node armorpaint scan addons mcp plugin hooks check`.

## 3D scanning from a phone video

`make scan VIDEO=<video> OUT=<dir> [FPS=2]` (`tools/scan.sh`) turns a short phone video into a mesh:

1. **ffmpeg** takes 2×FPS frames per second (at most 1600 px wide); `tools/scan-frames.py` keeps the
   sharpest of every 2 (default FPS=5, so about 110 frames for a 22 s video). Fewer frames lose camera
   positions (68 frames: 29 placed, 136 frames: 121 placed in a test); more frames cost time, because
   matching grows with the square of the number of frames.
2. **COLMAP** finds 4096 features in each frame, matches every frame with every other one (a hand-held
   video swings back and forth, so frames far apart in time show the same side; matching only the 20
   nearest frames placed 50 of 136) and works out where the camera was; of several partial models it
   takes the largest. Then it undistorts every second placed frame for the dense step.
3. **OpenMVS** builds a dense point cloud (`DensifyPointCloud`, half resolution, one geometric pass)
   and a closed mesh (`ReconstructMesh`). This is the slow part: about 15-20 s per frame on 13 cores.

Black, shiny or plain surfaces (a scooter's handlebar, rubber grips) give COLMAP and OpenMVS almost
nothing to match: the first scooter video rebuilt the brick wall behind it, not the scooter. Cover such
parts with masking tape or draw on it, or put textured paper behind them; parts that must fit still take
their sizes from a caliper.
4. **tools/scan-clean.py** (PyMeshLab) keeps the largest part, closes small holes and writes `scan.stl`.

After the scan:

- `make scan-object OUT=<dir> [HEIGHT=mm]` (`tools/scan-ground.py`): finds the table (RANSAC plane), stands the
  object on z = 0, cuts the table away and closes the object (Poisson) into `object.stl`.
- `make scan-turned OUT=<dir> [HEIGHT=mm]` for turned objects (teapot, vase, cup, bowl):
  - `tools/scan-revolve.py` smooths the scan (Taubin), finds the axis and the profile (median radius over all
    directions, so handle and spout do not count), makes the body exactly round and averages what sticks out with
    its mirror image (plane through the axis and handle/spout): the sides the camera missed copy the seen side.
    Writes `object-smooth.stl` (still the scan's surface) and the measurements `fit.json`.
  - `tools/turned-model.py` (Blender) rebuilds a clean model from `fit.json`: the body turned from the profile,
    the handle as a tube along its measured centre line, the spout as a tapered tube, joined by a voxel remesh
    into one closed mesh: `object-clean.stl`.
  - Give HEIGHT (the real height in mm): a scan has no scale.

Everything runs on the CPU (no graphics card is needed or used: Qubes AppVMs have none); 100-200 frames
take 20-90 minutes. The mesh has no real scale: film a ruler or coin and scale it in Blender, or use
`tools/scan-clean.py --scale` with a factor from one caliper measurement. A phone scan is off by about
1-2 mm, so parts that must fit (clamps) take their key sizes from caliper measurements, not the scan.

Filming: matte, textured surfaces (tape or pencil marks on black or shiny parts), even light, slow
circles at two or three heights, 20-40 cm away, no zoom.

Setup: `./install.sh scan` installs `SCAN_APT_PACKAGES` (ffmpeg, COLMAP and the OpenMVS build
dependencies), applies `setup/patches/openmvs-2.4.0-opencv-4.10.patch` (Debian 13 has OpenCV 4.10,
which lacks the JPEG XL writer flag that OpenMVS 2.4 uses) and builds OpenMVS into
`vendor/openMVS/build/bin`. `./install.sh check` tests colmap, ffmpeg and OpenMVS. OpenMVS is
AGPL-3.0 and COLMAP BSD-3-Clause; they are only used as tools, so scans are not affected by their licenses.

## Commands installed in `~/.local/bin`

`blender`, `cura`, `orca-slicer` and `f3d` (flatpak wrappers), `rust-blender-mcp`, `armorpaint`, `material-maker`, `autoremesher`, `gltfpack`, `gltf-transform`.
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
