# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""Reusable pieces for tree, log and bark models (numpy; image loading needs Blender).

Everything works on a cylindrical grid: TH (angle, radians) and Z (height, mm) from
np.meshgrid(theta, z); a radius field r[z_index, theta_index] in mm describes the surface.
Used by models/ivy-log-lampshade/generate.py. Import from a Blender script with
    sys.path.insert(0, "<repo>/tools"); import treelib
"""
import math
import numpy as np


# ---------------------------------------------------------------- small helpers
def wrap(x):
    """Angle difference wrapped into -pi..pi."""
    return (x + np.pi) % (2 * np.pi) - np.pi


def sstep(x):
    """Smoothstep 0..1."""
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def fft_blur(img, sigma_px, sigma_y_px=None):
    """Gaussian blur of a 2D array that wraps around (periodic); sigma_y_px for an anisotropic blur."""
    sy = sigma_px if sigma_y_px is None else sigma_y_px
    ky = np.fft.fftfreq(img.shape[0])[:, None]
    kx = np.fft.rfftfreq(img.shape[1])[None, :]
    g = np.exp(-2 * np.pi ** 2 * ((sy * ky) ** 2 + (sigma_px * kx) ** 2))
    return np.fft.irfft2(np.fft.rfft2(img) * g, s=img.shape)


def bilinear(img, x, y, wrap_x=False, wrap_y=False):
    """Sample img[row=y, col=x] at float pixel coords; outside -> 0 unless wrapped."""
    h, w = img.shape
    x0 = np.floor(x).astype(int); y0 = np.floor(y).astype(int)
    fx = x - x0; fy = y - y0
    out = 0
    for dy, wy in ((0, 1 - fy), (1, fy)):
        for dx, wx in ((0, 1 - fx), (1, fx)):
            xi = x0 + dx; yi = y0 + dy
            ok = np.ones_like(x, bool)
            if wrap_x: xi = xi % w
            else: ok &= (xi >= 0) & (xi < w)
            if wrap_y: yi = yi % h
            else: ok &= (yi >= 0) & (yi < h)
            v = img[np.clip(yi, 0, h - 1), np.clip(xi, 0, w - 1)]
            out = out + np.where(ok, v, 0) * wx * wy
    return out


def blur_grid(f, sig_mm, mm_per_col, dz):
    """Blur a (z, theta) grid by about sig_mm: Gaussian around, a few [1 2 1] passes up the grid."""
    nt = f.shape[1]
    k = np.exp(-2 * (np.pi * sig_mm / mm_per_col * np.fft.rfftfreq(nt)[None, :]) ** 2)
    f = np.fft.irfft(np.fft.rfft(f, axis=1) * k, n=nt, axis=1)
    for _ in range(max(1, int(round(sig_mm / dz)))):
        f[1:-1] = 0.25 * f[:-2] + 0.5 * f[1:-1] + 0.25 * f[2:]
    return f


# ---------------------------------------------------------------- bark
def load_gray_image(path):
    """First channel of an image as float array [row, col] (row 0 = bottom), via Blender."""
    import bpy
    img = bpy.data.images.load(path)
    w, h = img.size
    a = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, img.channels)[..., 0].astype(np.float64)
    bpy.data.images.remove(img)
    return a


def prepare_bark(tex, style="oak"):
    """Turn a bark displacement scan into relief 0..1 (1 = top of the bark). Returns (relief, depth_mm).

    oak:   long, deep fissures between flat-topped plates. Smears along the grain (removes moss
           lumps of a scan, keeps the fissures) and flattens the tops of the plates.
    other: the scan as it is (light high-pass and blur)."""
    tex = tex - fft_blur(tex, 60)                      # drop large light/dark patches, keep relief
    if style == "oak":
        tex = fft_blur(tex, 2.5, 28)
        lo, hi = np.percentile(tex, [3, 62])
        return np.clip((tex - lo) / (hi - lo), 0, 1) ** 0.7, 2.4
    tex = fft_blur(tex, 1.5)
    lo, hi = np.percentile(tex, [2, 99.7])
    return np.clip((tex - lo) / (hi - lo), 0, 1), 1.7


def bark_relief(tex, depth, TH, Z, ref_radius, z_offset_px=300):
    """Bark height in mm on the grid: the texture's width once around a log of ref_radius."""
    h, w = tex.shape
    px_per_mm = w / (2 * np.pi * ref_radius)
    return depth * bilinear(tex, TH / (2 * np.pi) * w, Z * px_per_mm + z_offset_px, wrap_x=True, wrap_y=True)


# ---------------------------------------------------------------- trunk shape
def make_knots(seed, height, n=3):
    """Knot positions (angle, height mm, size) for trunk_radius."""
    rng = np.random.default_rng(seed + 1)
    return [(rng.uniform(0, 2 * np.pi), rng.uniform(0.2, 0.85) * height, rng.uniform(0.8, 1.15)) for _ in range(n)]


def trunk_radius(TH, Z, height, radius, seed, knots=(), base_width=None, base_adj=0.0, flare_height=50.0,
                 bend=2.2, foot_seed=None):
    """Radius (mm) of a log like a real trunk: nothing waves up and down, the shape runs along it.

    Spiral grain twists everything a little (~20 deg over the log); an eccentric, lobed
    cross-section changes slowly; flutes (long grooves) follow the grain; the trunk bends gently;
    knots add a branch collar with a scar. With base_width the foot starts at that width
    (+ base_adj mm on the radius) and widens unevenly to 2 * radius at about flare_height, and
    the foot is far from round."""
    p = np.random.default_rng(seed + 1).uniform(0, 2 * np.pi, 8)
    zz = Z / height
    tw = TH - 0.35 * zz
    swell = 0.5 * np.sin(np.pi * zz + p[0])
    oval = (1.8 + 0.4 * zz) * np.cos(2 * (tw - p[3]))
    lobes = 0.9 * np.cos(3 * (tw - p[4])) + 0.5 * np.cos(5 * (tw - p[5]))
    flutes = np.zeros_like(Z)
    for i in range(5):
        c = p[6] + i * 1.3 + 0.4 * np.sin(i * 2.1); w = 0.10 + 0.04 * np.cos(i * 1.7)
        amp = 1.1 * (0.6 + 0.4 * np.sin(np.pi * zz * (0.6 + 0.15 * i) + i))
        flutes = flutes - amp * np.exp(-(wrap(tw - c) / w) ** 2)
    if base_width is None:
        prof, foot = radius, 0.0
    else:
        q = np.random.default_rng(seed + 7 if foot_seed is None else foot_seed).uniform(0, 2 * np.pi, 6)
        fh = flare_height * (1 + 0.22 * np.sin(tw - q[0]) + 0.1 * np.sin(3 * tw + q[1]))
        t = sstep(Z / fh)
        prof = base_width / 2 + base_adj + (radius - base_width / 2) * t
        foot = (1 - t) * (5.0 * np.cos(2 * (TH - q[3])) + 3.0 * np.cos(3 * (TH - q[4])) + 1.4 * np.cos(5 * (TH - q[5])))
    bend_x = bend * np.sin(np.pi * zz * 0.9)
    bend_y = 0.6 * bend * np.sin(np.pi * zz * 0.7 + p[1])
    body = prof + foot + swell + oval + lobes + flutes + bend_x * np.cos(TH) + bend_y * np.sin(TH)
    for kth, kz, ks in knots:
        du = wrap(TH - kth) * radius; dzz = Z - kz
        d = np.sqrt((du / (6 * ks)) ** 2 + (dzz / (8 * ks)) ** 2)
        body = body + 2.4 * ks * np.exp(-1.3 * d ** 2) - 1.3 * ks * np.exp(-(d / 0.38) ** 2)
    return body


# ---------------------------------------------------------------- plants
def reached_from(mask, seeds, wrap_cols=True):
    """Cells of a boolean (rows, cols) mask connected to any seed cell (row, col), 8-neighbourhood;
    columns wrap around (an unrolled cylinder)."""
    from collections import deque
    R_, C_ = mask.shape
    seen = np.zeros_like(mask, dtype=bool)
    q = deque()
    for r_, c_ in seeds:
        r_, c_ = int(r_), int(c_) % C_
        if 0 <= r_ < R_ and mask[r_, c_] and not seen[r_, c_]:
            seen[r_, c_] = True; q.append((r_, c_))
    while q:
        r_, c_ = q.popleft()
        for dr in (-1, 0, 1):
            rr = r_ + dr
            if rr < 0 or rr >= R_:
                continue
            for dc in (-1, 0, 1):
                cc = c_ + dc
                if wrap_cols:
                    cc %= C_
                elif cc < 0 or cc >= C_:
                    continue
                if mask[rr, cc] and not seen[rr, cc]:
                    seen[rr, cc] = True; q.append((rr, cc))
    return seen


def unattached_parts(parts, plant_mask, seeds):
    """Plant rule: every leaf (and branch) must be joined to the plant, through its stalk, back to
    where the plant starts. parts: list of (row_selector, part_mask) with part_mask = mask[row_selector];
    plant_mask: stems + stalks + leaves; seeds: (row, col) cells where the plant starts.
    Returns the indices of parts that are not connected."""
    reached = reached_from(plant_mask, seeds)
    return [i for i, (rows, m) in enumerate(parts) if not (reached[rows] & m).any()]


# ---------------------------------------------------------------- 3D printing
def limit_slope(r, slope, K, dz):
    """Fill the radius field so no surface leans more than atan(slope) from vertical (no supports)."""
    out = r.copy()
    for k in range(1, K + 1):
        dd = slope * k * dz
        out[k:] = np.maximum(out[k:], r[:-k] - dd)
        out[:-k] = np.maximum(out[:-k], r[k:] - dd)
    return out


def fissure_thickness(bark, wall, wall_thick, share_pct, mm_per_col, dz, exclude=None):
    """Wall thickness (mm) per grid cell: wall_thick in the deepest share_pct % of the bark
    (they show darker with a light inside and cost little filament), wall elsewhere."""
    bs = blur_grid(bark, 0.5, mm_per_col, dz)
    deep = bs < np.percentile(bs, share_pct * 1.6)
    if exclude is not None:
        deep &= ~exclude
    thick = blur_grid(deep.astype(float), 0.4, mm_per_col, dz) > 0.5
    tk = np.where(thick, wall_thick, wall)
    tk[0] = wall                                       # one line where the wall meets a bottom plate
    return tk


def limit_thickness_growth(tk, r, dz, slope_deg, wall):
    """The wall may only get thicker upward as far as its inner surface (r - tk) stays within the
    overhang limit: the inner radius must not shrink faster than tan(slope) per mm of height."""
    grow = dz * math.tan(math.radians(slope_deg))
    out = tk.copy()
    for i in range(1, out.shape[0]):
        out[i] = np.minimum(out[i], np.maximum(wall, out[i - 1] + np.maximum(0.0, r[i] - r[i - 1] + grow)))
    return out
