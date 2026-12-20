#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
# Video -> 3D mesh (photogrammetry, CPU only): ffmpeg frames, COLMAP camera poses, OpenMVS dense
# point cloud and mesh, then tools/scan-clean.py (largest part, holes closed, STL + size report).
#
#   tools/scan.sh VIDEO OUTDIR [FPS]
#
# The result has no real scale: film a ruler or coin and scale it in Blender (or with a caliper value).
# Set up with ./install.sh scan (see SETUP.md). Takes 20-90 minutes for 100-200 frames on a CPU.
set -eu
VIDEO=$1 OUT=$2 FPS=${3:-2}
REPO=$(cd "$(dirname "$0")/.." && pwd)
MVS="$REPO/vendor/openMVS/build/bin"
[ -x "$MVS/DensifyPointCloud" ] || { echo "OpenMVS missing: ./install.sh scan" >&2; exit 1; }
mkdir -p "$OUT/frames" "$OUT/sparse"
cd "$OUT"
log() { printf '\n== %s (%s)\n' "$*" "$(date +%H:%M:%S)"; }

log "frames: $FPS per second, at most 1600 px"
[ -n "$(ls frames)" ] || ffmpeg -loglevel error -i "$VIDEO" -vf "fps=$FPS,scale='min(1600,iw)':-2" -q:v 2 frames/f%04d.jpg
echo "$(ls frames | wc -l) frames"

log "COLMAP: features, matches (in video order), camera poses"
colmap feature_extractor --database_path db.db --image_path frames --ImageReader.single_camera 1 \
  --ImageReader.camera_model OPENCV --SiftExtraction.use_gpu 0
colmap sequential_matcher --database_path db.db --SiftMatching.use_gpu 0 \
  --SequentialMatching.overlap 15 --SequentialMatching.loop_detection 0
colmap mapper --database_path db.db --image_path frames --output_path sparse
[ -d sparse/0 ] || { echo "COLMAP found no camera poses: film slower, with more texture" >&2; exit 1; }
colmap image_undistorter --image_path frames --input_path sparse/0 --output_path dense --output_type COLMAP

log "OpenMVS: dense point cloud and mesh"
"$MVS/InterfaceCOLMAP" -i dense -o scene.mvs --image-folder dense/images -v 1
"$MVS/DensifyPointCloud" scene.mvs --resolution-level 1 -v 1
"$MVS/ReconstructMesh" scene_dense.mvs -p scene_dense.ply -o scene_mesh.ply -v 1

log "cleanup"
"$REPO/.venv/bin/python" "$REPO/tools/scan-clean.py" scene_mesh.ply scan.stl
log "done: $OUT/scan.stl"
