# Pinned versions for install.sh. Update a pin here, then re-run ./install.sh.
# shellcheck shell=sh

BLENDER_FLATPAK_ID=org.blender.Blender
BLENDER_VERSION=5.3
# Flathub commit installed on 2026-12-16 (best effort: Flathub prunes old commits)
BLENDER_FLATPAK_COMMIT=3e510e35073011eaf3266b8eb7f88363df9e7630807c6d442b4cdfa2bd7e779c

CURA_FLATPAK_ID=com.ultimaker.cura
F3D_FLATPAK_ID=io.github.f3d_app.f3d        # 3D viewer (STL, 3MF, GLB, ...)
ORCA_FLATPAK_ID=com.orcaslicer.OrcaSlicer     # slicer (AGPL-3.0), to compare its profiles with Cura's and PrusaSlicer's

PYTHON_VERSION=3.12

# Source checkouts in vendor/: name  url  commit
VENDOR_REPOS="
blender-skills        https://github.com/EL4CTEO/blender-skills.git            164b01d081a3a45920402b527c0dddb4b02a3b14
rust-blender-mcp      https://github.com/EL4CTEO/rust-blender-mcp.git          96989a480a7423ba25dffed77ba09716590b7e31
building_tools        https://github.com/ranjian0/building_tools.git           0216534645b15b3f8aac0bd1d7e6674e2972b9b3
tripo-3d-for-blender  https://github.com/Tripo-Developer/tripo-3d-for-blender.git d65412f4877f620aa2bb5027dc8cba087b79dabd
tripo-python-sdk      https://github.com/Tripo-Developer/tripo-python-sdk.git  7785426c7febb045afa84258be730d6d631f40cd
autoremesher          https://github.com/huxingyi/autoremesher.git             1068b15b6297fe530ff4f86a403e1b1365be322e
retopoflow            https://github.com/CGCookie/retopoflow.git               ac2570c5292c1dd90190fd3641b4dbc42cf4bd63
material-maker        https://github.com/RodZill4/material-maker.git           8ab66fa760e241a125cfcacf54a204778d349f51
armorpaint            https://github.com/armory3d/armorpaint.git               b10de73907a785c2be8b8a2d41bad5abe4b8666e
meshoptimizer         https://github.com/zeux/meshoptimizer.git                67a14bf4845963b35b67f857234ab3baf62260d9
openMVS               https://github.com/cdcseacave/openMVS.git                58117204c86bbb11a0b25b26a8987676cf11274d
VCG                   https://github.com/cdcseacave/VCG.git                    658ba36d0a5666650da6e066b4794efc5a463407
"

# Release downloads into apps/dl/: file  url  sha256
DOWNLOADS="
building_tools_v1.0.13.zip      https://github.com/ranjian0/building_tools/releases/download/v1.0.13/building_tools_v1.0.13.zip                 8e805d629f87a361d0743967610322655391e3c6e86ec58dd75e26d7a4972c48
tripo-3d-for-blender-v0.7.7.zip https://github.com/Tripo-Developer/tripo-3d-for-blender/releases/download/v0.7.7/tripo-3d-for-blender-v0.7.7.zip a553e068fdb87f100f32d3a3b7a11ed7dff0d0635db661760bc2514b3012ca43
RetopoFlow_v3.4.10.zip          https://github.com/CGCookie/retopoflow/releases/download/3.4.10/RetopoFlow_v3.4.10.zip                       81f7ee3e88614115c48f17a24bcae53755e48aa714558e95f2f8ef98d8c8533c
gltfpack-ubuntu.zip             https://github.com/zeux/meshoptimizer/releases/download/v1.3/gltfpack-ubuntu.zip                             0666d9dc40d60fe5b9a45f3fc24f8e6ca87112974bd5de9ca57152aa13d06017
autoremesher-1.2.0.AppImage     https://github.com/huxingyi/autoremesher/releases/download/1.2.0/autoremesher-1.2.0.AppImage                7696394466412abef3eb06f1877bf28e7a670b99f241b384591ca04d2808e625
material_maker_1_8_linux.tar.gz https://github.com/RodZill4/material-maker/releases/download/1.8/material_maker_1_8_linux.tar.gz             8e8eb7050e75086cfafeb4ddc0b09c4fe117f529693e611d6fccca1651e913b3
rust-blender-mcp-x86_64-unknown-linux-gnu.tar.gz https://github.com/EL4CTEO/rust-blender-mcp/releases/download/v0.5.7/rust-blender-mcp-x86_64-unknown-linux-gnu.tar.gz ebb4554c7456b129c81c8772a5b4de3385120cf18be14c3be8211c6eea8e5cc9
bmcp_bridge-linux-x64.so        https://github.com/EL4CTEO/rust-blender-mcp/releases/download/v0.5.7/bmcp_bridge-linux-x64.so                7aabfb3c9f455d743186ea5046e08c2f9535447c6180e66c4ce95cd74f08a531
"

# Claude Code plugin marketplace (installed version at time of pinning: 2.1.1)
BLENDER_SKILLS_MARKETPLACE=EL4CTEO/blender-skills
BLENDER_SKILLS_PLUGIN=blender-agent-skills@blender-agent-skills

# Debian/Ubuntu packages needed to build ArmorPaint and run the tools
APT_PACKAGES="git curl unzip flatpak make clang libvulkan-dev libssl-dev libxi-dev libxrandr-dev libxcursor-dev libasound2-dev"

# 3D scanning from a phone video (make scan): ffmpeg + COLMAP (Debian package, CPU) + OpenMVS v2.4.0
# (vendor/openMVS, built by ./install.sh scan with setup/patches/openmvs-2.4.0-opencv-4.10.patch)
SCAN_APT_PACKAGES="ffmpeg colmap cmake ninja-build g++ pkg-config libeigen3-dev libboost-iostreams-dev libboost-program-options-dev libboost-system-dev libboost-serialization-dev libopencv-dev libcgal-dev libnanoflann-dev libjxl-dev libwebp-dev libzstd-dev libjpeg-dev libpng-dev libtiff-dev libglu1-mesa-dev libglew-dev libglfw3-dev"
