# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""Tidy the scan of a turned object (teapot, vase, cup, bowl) that stands upright at z = 0 (scan-ground.py):

1. smooth the scan noise away (Taubin: keeps the size),
2. find the vertical axis and the profile of the body (its radius at each height, from the parts that were
   seen: the median over all directions, so handle and spout do not count),
3. make the body exactly round along that profile: the side the camera did not see gets the same shape,
4. mirror-average what sticks out (handle, spout) across the plane through the axis and both of them:
   the hidden side of the handle copies the seen side,
5. smooth once more and scale to a real height.

    scan-revolve.py IN.stl OUT.stl [--height-mm H]
"""

import argparse

import numpy as np
import pymeshlab
from scipy.spatial import cKDTree

ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("out")
ap.add_argument("--height-mm", type=float, default=0.0)
ap.add_argument("--smooth", type=int, default=30, help="Taubin smoothing steps")
ap.add_argument("--fit", default="", help="write the measurements (profile, handle, spout) as JSON for turned-model.py")
a = ap.parse_args()

ms = pymeshlab.MeshSet()
ms.load_new_mesh(a.src)
ms.apply_coord_taubin_smoothing(stepsmoothnum=a.smooth)
m = ms.current_mesh()
v = m.vertex_matrix().copy()
f = m.face_matrix()
H = float(v[:, 2].max())
NB = 72  # directions


def slice_max(pts, c):
    """Per direction: the outermost point (radius, angle bin)."""
    d = pts[:, :2] - c
    r = np.hypot(d[:, 0], d[:, 1])
    b = ((np.arctan2(d[:, 1], d[:, 0]) + np.pi) / (2 * np.pi) * NB).astype(int) % NB
    out = np.full(NB, np.nan)
    np.fmax.at(out, b, r)
    return out


# 1. axis: circle fits of the outermost points of slices through the lower body
mid = v[(v[:, 2] > 0.15 * H) & (v[:, 2] < 0.6 * H)]
c = np.median(mid[:, :2], axis=0)
for _ in range(4):
    centres = []
    for z0 in np.linspace(0.15 * H, 0.6 * H, 16):
        s = v[np.abs(v[:, 2] - z0) < 0.01 * H]
        if len(s) < 50:
            continue
        d = s[:, :2] - c
        r = np.hypot(d[:, 0], d[:, 1])
        b = ((np.arctan2(d[:, 1], d[:, 0]) + np.pi) / (2 * np.pi) * NB).astype(int) % NB
        idx = [np.where(b == k)[0][np.argmax(r[b == k])] for k in range(NB) if (b == k).any()]
        p, rr = s[idx, :2], r[idx]
        keep = np.abs(rr - np.median(rr)) < 0.08 * np.median(rr)
        if keep.sum() < 12:
            continue
        x, y = p[keep, 0], p[keep, 1]
        A = np.c_[2 * x, 2 * y, np.ones_like(x)]
        sol = np.linalg.lstsq(A, x * x + y * y, rcond=None)[0]
        centres.append(sol[:2])
    if centres:
        c = np.median(np.array(centres), axis=0)

# 2. profile r(z): median over directions of the outermost radius
NZ = 120
zs = np.linspace(0, H, NZ)
prof = np.full(NZ, np.nan)
for i, z0 in enumerate(zs):
    s = v[np.abs(v[:, 2] - z0) < H / NZ]
    if len(s) < 20:
        continue
    mx = slice_max(s, c)
    if np.isfinite(mx).sum() >= NB * 0.6:
        prof[i] = np.nanmedian(mx)
ok = np.isfinite(prof)
prof = np.interp(zs, zs[ok], prof[ok])
prof = np.convolve(np.pad(prof, 3, mode="edge"), np.ones(7) / 7, mode="valid")

# 3. round body: move body points onto the profile, fading out towards handle and spout
d = v[:, :2] - c
r = np.hypot(d[:, 0], d[:, 1])
rz = np.interp(v[:, 2], zs, prof)
w = np.clip((1.22 * rz - r) / (0.16 * rz), 0, 1)  # 1 on the body (r <= 1.06 rz), 0 from 1.22 rz out
w[(v[:, 2] < 0.005 * H) | (r < 0.6 * rz)] = 0  # leave the bottom and inner/top faces
scale = np.where(r > 1e-9, (r + w * (rz - r)) / np.maximum(r, 1e-9), 1.0)
v[:, :2] = c + d * scale[:, None]

# 4. mirror plane: through the axis and the parts that stick out (handle and spout)
out = r > 1.3 * rz
if out.sum() > 50:
    q = d[out]
    u = np.linalg.svd(q - 0, full_matrices=False)[2][0]  # main direction handle <-> spout
    u /= np.linalg.norm(u)
    dd = v[:, :2] - c
    mir = v.copy()
    mir[:, :2] = c + 2 * (dd @ u)[:, None] * u - dd
    tree = cKDTree(mir)
    att = r > 1.08 * rz
    _, j = tree.query(v[att])
    v[att] = (v[att] + mir[j]) / 2
    print("mirror plane at %.0f deg, %d points averaged" % (np.degrees(np.arctan2(u[1], u[0])), att.sum()))

# 4b. measurements for a clean rebuild (tools/turned-model.py): centre lines of what sticks out, in the mirror plane
if a.fit and out.sum() > 50:
    import json

    dd = v[:, :2] - c
    sc = dd @ u  # along the plane (towards one attachment)
    tt = dd @ np.array([-u[1], u[0]])  # across the plane
    rz_v = np.interp(v[:, 2], zs, prof)
    parts = {}
    for side in (1, -1):
        m_ = (np.hypot(dd[:, 0], dd[:, 1]) > 1.04 * rz_v) & (np.sign(sc) == side) & (np.abs(tt) < 0.5 * prof.max())
        p = np.c_[np.abs(sc[m_]), v[m_, 2], tt[m_]]
        if len(p) < 50:
            continue
        corr = np.corrcoef(p[:, 0], p[:, 1])[0, 1]
        parts[side] = {"points": p, "corr": float(corr)}
    sides = sorted(parts, key=lambda k: parts[k]["corr"])
    fit = {"axis": [0.0, 0.0], "profile": [[float(z), float(r)] for z, r in zip(zs, prof)], "H": H, "u": u.tolist()}
    if len(sides) == 2:
        hs, ss = sides[0], sides[1]  # handle: loop (weak out/up link); spout: further out = higher
        hp = parts[hs]["points"]
        ctr = np.array([np.median(hp[:, 0]), np.median(hp[:, 1])])
        ang = np.arctan2(hp[:, 1] - ctr[1], hp[:, 0] - ctr[0])
        line = []
        for k in np.linspace(-np.pi, np.pi, 37)[:-1]:
            sel = np.abs(np.angle(np.exp(1j * (ang - k)))) < np.pi / 36
            if sel.sum() < 15:
                continue
            q = hp[sel]
            cen = np.median(q[:, :2], axis=0)
            rad = float(np.percentile(np.hypot(np.hypot(q[:, 0] - cen[0], q[:, 1] - cen[1]), q[:, 2]), 75))
            line.append([float(k), float(cen[0]), float(cen[1]), rad])
        fit["handle"] = {"side": int(hs), "centre": ctr.tolist(), "line": line}
        sp = parts[ss]["points"]
        dist = sp[:, 0] - np.interp(sp[:, 1], zs, prof)
        line = []
        for k in np.linspace(0, dist.max(), 16):
            sel = np.abs(dist - k) < dist.max() / 24
            if sel.sum() < 15:
                continue
            q = sp[sel]
            cen = np.median(q[:, :2], axis=0)
            rad = float(np.percentile(np.hypot(np.hypot(q[:, 0] - cen[0], q[:, 1] - cen[1]), q[:, 2]), 75))
            line.append([float(cen[0]), float(cen[1]), rad])
        fit["spout"] = {"side": int(ss), "line": line}
    fit["centre_xy"] = c.tolist()
    with open(a.fit, "w") as fh:
        json.dump(fit, fh, indent=1)
    print("fit: handle on side %s, spout on side %s" % (fit.get("handle", {}).get("side"), fit.get("spout", {}).get("side")))

# 5. smooth the seams, put it on z = 0, real size
ms.add_mesh(pymeshlab.Mesh(vertex_matrix=v, face_matrix=f))
ms.apply_coord_taubin_smoothing(stepsmoothnum=8)
v = ms.current_mesh().vertex_matrix().copy()
v[:, :2] -= c
v[:, 2] -= v[:, 2].min()
if a.height_mm > 0:
    v *= a.height_mm / v[:, 2].max()
ms.add_mesh(pymeshlab.Mesh(vertex_matrix=v, face_matrix=f))
ms.meshing_re_orient_faces_coherently()
bb = ms.current_mesh().bounding_box()
ms.save_current_mesh(a.out)
print(
    "axis at %.3f, %.3f; body radius %.3f..%.3f; size %.1f x %.1f x %.1f %s"
    % (c[0], c[1], prof.min(), prof.max(), bb.dim_x(), bb.dim_y(), bb.dim_z(), "mm" if a.height_mm else "scan units")
)
