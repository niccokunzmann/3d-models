#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
# Video -> 3D mesh (photogrammetry, CPU only): ffmpeg frames, COLMAP camera poses, OpenMVS dense
# point cloud and mesh, then tools/scan-clean.py (largest part, holes closed, STL + size report).
#
#   tools/scan.sh VIDEO OUTDIR [FPS]
#
# FPS frames per second are kept (default 5): ffmpeg samples twice as many and tools/scan-frames.py keeps
# the sharpest of each 2. Close frames help COLMAP find the camera positions (22 s test video: 68 frames,
# 29 placed; 136 frames, 121 placed); only every second placed frame goes into the slow dense step.
# About 20-25 minutes for a 20-25 s video on 13 CPU cores.
#
# The result has no real scale: film a ruler or coin and scale it in Blender (or with a caliper value).
# Set up with ./install.sh scan (see SETUP.md). Takes 20-90 minutes for 100-200 frames on a CPU.
set -eu
VIDEO=$1 OUT=$2 FPS=${3:-5}
REPO=$(cd "$(dirname "$0")/.." && pwd)
MVS="$REPO/vendor/openMVS/build/bin"
[ -x "$MVS/DensifyPointCloud" ] || { echo "OpenMVS missing: ./install.sh scan" >&2; exit 1; }
mkdir -p "$OUT/frames" "$OUT/sparse"
cd "$OUT"
log() { printf '\n== %s (%s)\n' "$*" "$(date +%H:%M:%S)"; }

log "frames: the sharpest $FPS per second, at most 1600 px"
if [ -z "$(ls frames)" ]; then
  mkdir -p all
  ffmpeg -loglevel error -i "$VIDEO" -vf "fps=$((FPS * 2)),scale='min(1600,iw)':-2" -q:v 2 all/f%04d.jpg
  "$REPO/.venv/bin/python" "$REPO/tools/scan-frames.py" all frames 2
  rm -rf all
fi

log "COLMAP: features, matches, camera positions"
# 4096 features per frame are enough and halve the matching time. Every frame is matched with every
# other one: a hand-held video swings back and forth, so frames far apart in time show the same side
# (test: matching the 20 nearest frames placed 50 of 136, all pairs 121 of 136). The cost grows with the
# square of the frame count, which is why FPS stays at 5.
colmap feature_extractor --database_path db.db --image_path frames --ImageReader.single_camera 1 \
  --ImageReader.camera_model OPENCV --SiftExtraction.use_gpu 0 --SiftExtraction.max_num_features 4096
colmap exhaustive_matcher --database_path db.db --SiftMatching.use_gpu 0
colmap mapper --database_path db.db --image_path frames --output_path sparse
# COLMAP may split the video into several models: use the one with the most frames
best=$(for d in sparse/*; do printf '%s %s\n' "$(colmap model_analyzer --path "$d" 2>&1 | sed -n 's/.*Registered images: //p')" "$d"; done | sort -n | tail -1)
[ -n "$best" ] || { echo "COLMAP found no camera poses: film slower, with more texture" >&2; exit 1; }
echo "camera positions found for $best of $(ls frames | wc -l) frames"
# the dense step takes about 15 s per frame: give it every second placed frame
mkdir -p txt half
colmap model_converter --input_path "${best#* }" --output_path txt --output_type TXT
awk '!/^#/ && NF >= 10 {print $10}' txt/images.txt | sort | awk 'NR % 2 == 0' > drop.txt
colmap image_deleter --input_path "${best#* }" --output_path half --image_names_path drop.txt
colmap image_undistorter --image_path frames --input_path half --output_path dense --output_type COLMAP

log "OpenMVS: dense point cloud and mesh"
"$MVS/InterfaceCOLMAP" -i dense -o scene.mvs --image-folder "$PWD/dense/images" -v 1
# half resolution, one geometric pass instead of two: about half the time, enough for a scan to design around
"$MVS/DensifyPointCloud" scene.mvs --resolution-level 1 --number-views 4 --geometric-iters 1 -v 1
"$MVS/ReconstructMesh" scene_dense.mvs -p scene_dense.ply -o scene_mesh.ply -v 1

log "cleanup"
"$REPO/.venv/bin/python" "$REPO/tools/scan-clean.py" scene_mesh.ply scan.stl
log "done: $OUT/scan.stl"
rm -f ./*-[0-9]*.log  # OpenMVS's own log files
