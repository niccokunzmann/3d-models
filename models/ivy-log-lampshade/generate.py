"""Ivy-covered, broken-off log lamp shade: single-wall 3D print in wood PLA.

Builds the shade from a radial height field r(theta, z) plus an outline mask (broken top,
notched bottom, leaves growing past the break), limits every slope and every edge to
MAX_SLOPE_DEG (printable without supports), exports a one-line-thick wall + bottom plate
as STL for slicing, and renders the shade in Blender.

Run:  blender --background --python generate.py -- [options]
Third-party inputs (see REUSE.toml / README.md):
  sources/bark_brown_02_disp_2k.png  bark relief, Poly Haven, CC0-1.0
  sources/ivy_leaf_jonathancgi.glb   leaf outline, Sketchfab, CC-BY-4.0
"""
import argparse, json, math, os, sys, time
import numpy as np
import bpy, bmesh

HERE = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
VERSION = 2   # bump for a new version: outputs get a new name, older versions stay (README "Versions")
NAME = f"ivy-log-lampshade-v{VERSION}"

ap = argparse.ArgumentParser()
ap.add_argument("--height", type=float, default=220.0, help="mm (v1: 200)")
ap.add_argument("--width", type=float, default=110.0, help="mean outer diameter of the log above the foot, mm (v1: ~70)")
ap.add_argument("--base-width", type=float, default=90.0, help="mean outer diameter at the bed, mm")
ap.add_argument("--flare-height", type=float, default=50.0, help="the log widens from --base-width to --width up to about this height, mm")
ap.add_argument("--max-circumference", type=float, default=0.0, help="mm, hard limit; 0 = off (v1: 250)")
ap.add_argument("--radius", type=float, default=0.0, help="reference radius for sizes along the surface, mm; 0 = from the widths")
ap.add_argument("--bend", type=float, default=2.2, help="how far the trunk curves, mm")
ap.add_argument("--bulb-clearance", type=float, default=5.0, help="min gap wall to a G45 bulb, mm")
ap.add_argument("--hole", type=float, default=29.5, help="mounting hole, mm: 29.5 = UK B22 bayonet lampholder shade ring (29 mm standard + print allowance); 42 = European E27")
ap.add_argument("--bottom", type=float, default=1.6, help="bottom plate thickness, mm")
ap.add_argument("--wall", type=float, default=0.5, help="wall thickness = one printed line (0.4 mm nozzle), mm")
ap.add_argument("--wall-thick", type=float, default=1.0, help="wall in the deepest bark fissures = two printed lines, mm: they show darker with the light on (0 = one line everywhere, like v1)")
ap.add_argument("--thick-area", type=float, default=7.0, help="share of the wall printed with two lines, percent (extra filament about the same)")
ap.add_argument("--break-depth", type=float, default=24.0, help="how far the broken-off top reaches down, mm")
ap.add_argument("--headroom", type=float, default=30.0, help="room above the log for leaves growing past the break, mm")
ap.add_argument("--notches", type=int, default=9, help="broken-off notches in the bottom edge")
ap.add_argument("--notch-depth", type=float, default=14.0, help="max height of a bottom notch, mm")
ap.add_argument("--max-slope-deg", type=float, default=35.0, help="max overhang of the surface from vertical")
ap.add_argument("--edge-slope-deg", type=float, default=33.0, help="max flank angle of the bottom notches from vertical")
ap.add_argument("--n-theta", type=int, default=960)
ap.add_argument("--n-z", type=int, default=667)
ap.add_argument("--seed", type=int, default=11)
ap.add_argument("--bark", default="jolcham_oak_bark_01_disp_2k.png", help="bark relief in sources/: oak (v2) or bark_brown_02_disp_2k.png (v1)")
ap.add_argument("--decimate", type=float, default=0.35, help="fraction of triangles kept")
ap.add_argument("--edge-smooth", type=int, default=8, help="smoothing passes along the outline")
ap.add_argument("--render", default="day,night,detail", help="comma list or 'none'")
ap.add_argument("--samples", type=int, default=128)
ap.add_argument("--day-exposure", type=float, default=-0.1)
ap.add_argument("--res", default="1000x1333")
ap.add_argument("--no-save", action="store_true")
ap.add_argument("--leaf-debug", default="", help="write the leaf height map to this PNG and stop")
a = ap.parse_args(argv)
t0 = time.time()
rng = np.random.default_rng(a.seed)
H, NT, NZ = a.height, a.n_theta, a.n_z
R0 = a.radius or (a.width + a.base_width) / 4
report = {"version": VERSION}

# ---------------------------------------------------------------- helpers (tools/treelib.py)
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import treelib
from treelib import wrap, sstep, fft_blur, bilinear

# ---------------------------------------------------------------- bark (Poly Haven CC0): oak, deep fissures
bark_tex, bark_depth = treelib.prepare_bark(treelib.load_gray_image(os.path.join(HERE, "sources", a.bark)),
                                         "oak" if "oak" in a.bark else "scan")
bh, bw = bark_tex.shape
HG = H + a.headroom                                  # grid reaches above the log for the leaves
NZ = int(round(a.n_z * HG / H))
th = np.linspace(0, 2 * np.pi, NT, endpoint=False)
z = np.linspace(0, HG, NZ + 1)
TH, Z = np.meshgrid(th, z)
dz = HG / NZ
bark = treelib.bark_relief(bark_tex, bark_depth, TH, Z, R0)    # texture width once around

# ---------------------------------------------------------------- broken-off ends
# top: a slanted main break with sharp splinters and torn fibres. Upward points never overhang.
rng_brk = np.random.default_rng(a.seed + 2)
tb = rng_brk.uniform(0, 2 * np.pi)
zbreak = H - a.break_depth + 4 + 8 * (0.5 + 0.5 * np.cos(th - tb)) + 2.5 * np.sin(3 * th + rng_brk.uniform(0, 6))
spl = np.zeros(NT)
for _ in range(26):
    c = rng_brk.uniform(0, 2 * np.pi); w = rng_brk.uniform(1.5, 7.0) / R0; hgt = rng_brk.uniform(2, 12)
    spl = np.maximum(spl, hgt * np.clip(1 - np.abs(wrap(th - c)) / w, 0, 1) ** 1.6)
fib = 0.7 * np.abs(np.sin(th * R0 / 0.9 + 3 * np.sin(th * 7)))
ztop = np.clip(zbreak + spl + fib, H - a.break_depth, H)
# bottom: notches broken out of the edge, pointed at the top (an arch: each layer reaches a
# little further over the gap, flanks at most MAX_SLOPE from vertical). They go down to the
# bed, and the bottom plate is dented in under each one so the log doesn't sit on a disc.
# notches never overlap: two overlapping ones would leave a downward splinter between them
notch = np.full(NT, -1.0)
placed = []
for _ in range(a.notches * 20):
    if len(placed) == a.notches:
        break
    c = rng_brk.uniform(0, 2 * np.pi); dep = rng_brk.uniform(4, a.notch_depth)
    hw = dep * math.tan(math.radians(rng_brk.uniform(14, 0.85 * a.edge_slope_deg)))
    if any(abs(wrap(c - c2)) * R0 < hw + hw2 + 4 for c2, hw2 in placed):
        continue
    placed.append((c, hw))
    du = np.abs(wrap(th - c)) * R0
    notch = np.maximum(notch, np.where(du < hw, dep * (1 - du / hw), -1.0))
report["bottom_notches"] = len(placed)
notch = np.where(notch > 0, notch * (1 + 0.05 * np.sin(th * R0 / 1.1 + 2 * np.sin(th * 5))), notch)
notch = notch + np.where(notch > 0, a.bottom, 0)
notch_top = np.where(notch > 0.6, notch, -1.0)
report["top_break_mm"] = [round(float(ztop.min()), 1), round(float(ztop.max()), 1)]
report["bottom_notch_max_mm"] = round(float(notch_top.max()), 1)

def at(arr, t):
    return float(np.interp(t % (2 * np.pi), th, arr, period=2 * np.pi))

# log body: like a real trunk, the shape runs along the log (tools/treelib.py); relief goes on top
knots = treelib.make_knots(a.seed, H)

def log_body(Rb):
    return treelib.trunk_radius(TH, Z, H, Rb, a.seed, knots, base_width=a.base_width, base_adj=base_adj,
                                flare_height=a.flare_height, bend=a.bend)

# ---------------------------------------------------------------- ivy leaf outline (CC-BY-4.0)
def leaf_heightfield(N=480):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, "sources", "ivy_leaf_jonathancgi.glb"))
    new = [o for o in bpy.data.objects if o not in before]
    ob = [o for o in new if o.type == "MESH"][0]
    me = ob.data
    me.calc_loop_triangles()
    co = np.array([(ob.matrix_world @ v.co)[:] for v in me.vertices])
    tris = np.array([t.vertices[:] for t in me.loop_triangles])
    for o in new:
        bpy.data.objects.remove(o, do_unlink=True)
    c = co - co.mean(0)
    _, _, vt = np.linalg.svd(c, full_matrices=False)
    p = c @ vt[:2].T
    # petiole side = end with the narrower spread
    x = p[:, 0]; span = x.max() - x.min()
    lo_end = p[x < x.min() + 0.3 * span]; hi_end = p[x > x.max() - 0.3 * span]
    if np.ptp(lo_end[:, 1]) > np.ptp(hi_end[:, 1]):
        p[:, 0] *= -1; x = p[:, 0]
    tip = p[np.argmin(x)]
    blade = p[x > x.max() - 0.4 * (x.max() - x.min())].mean(0)
    ax = (blade - tip) / np.linalg.norm(blade - tip)
    rot = np.array([[ax[0], ax[1]], [-ax[1], ax[0]]])
    q = (p - tip) @ rot.T
    q /= q[:, 0].max()                                 # length 1 from petiole tip
    # rasterize triangles on grid x in [-0.05,1.05], y in [-0.55,0.55]
    g = (np.arange(N) + 0.5) / N * 1.1
    gx, gy = np.meshgrid(g - 0.05, g - 0.55)
    mask = np.zeros((N, N), bool)
    def side(a_, b_):
        return (gx - b_[0]) * (a_[1] - b_[1]) - (a_[0] - b_[0]) * (gy - b_[1])
    for A_, B_, C_ in q[tris]:
        d1, d2, d3 = side(A_, B_), side(B_, C_), side(C_, A_)
        mask |= ~(((d1 < 0) | (d2 < 0) | (d3 < 0)) & ((d1 > 0) | (d2 > 0) | (d3 > 0)))
    m = mask.astype(float)
    dil = m.copy()                                     # thicken the thin petiole a little
    for sh in ((0, 1), (0, -1), (1, 0), (-1, 0), (0, 2), (0, -2), (2, 0), (-2, 0)):
        dil = np.maximum(dil, np.roll(m, sh, axis=(0, 1)))
    hf = np.clip(fft_blur(dil, 4.0) * 1.7, 0, 1)
    hf *= 0.92 + 0.08 * np.clip(gx, 0, 1)              # leaf lifts slightly toward the tip
    # veins like a real ivy leaf: palmate, a main vein from the stalk junction to every lobe
    # tip (found on the real outline), side veins branching toward the margin, all tapering
    # junction = where the stalk enters the blade: follow the run of leaf pixels that contains
    # the stalk, column by column; it widens suddenly where the blade (and its basal lobes) join
    yc = N // 2
    runs = []
    for ci in range(N):
        col = mask[:, ci]
        if not col[yc]:
            on = np.nonzero(col)[0]
            if len(on) == 0:
                runs.append(0); continue
            yc = int(on[np.argmin(np.abs(on - yc))])
        lo_ = yc
        while lo_ > 0 and col[lo_ - 1]: lo_ -= 1
        hi_ = yc
        while hi_ < N - 1 and col[hi_ + 1]: hi_ += 1
        runs.append(hi_ - lo_ + 1)
        if runs[-1] < 0.06 * N:
            yc = (lo_ + hi_) // 2
    runs = np.array(runs)
    stalk_w = np.median(runs[(runs > 0)][:max(5, int(0.15 * N))])
    xb_i = int(np.argmax(runs > max(4 * stalk_w, 0.12 * N)))
    xb = gx[0, xb_i]
    # y of the stalk centre just before the junction
    prev = mask[:, max(xb_i - 3, 0)]; pon = np.nonzero(prev)[0]
    yb = float(gy[pon, 0].mean()) if len(pon) else 0.0
    rx, ry = gx - xb, gy - yb
    rad = np.hypot(rx, ry); phi = np.arctan2(ry, rx)
    nb = 180
    bins = ((phi + np.pi) / (2 * np.pi) * nb).astype(int) % nb
    rmax = np.zeros(nb)
    np.maximum.at(rmax, bins[mask], rad[mask])
    rmax[np.abs(np.linspace(-np.pi, np.pi, nb, endpoint=False)) > 2.75] = 0   # skip the stalk side
    sm = np.convolve(np.r_[rmax[-4:], rmax, rmax[:4]], np.ones(9) / 9, "valid")
    peaks = [i for i in range(nb) if sm[i] >= sm[i - 1] and sm[i] >= sm[(i + 1) % nb] and sm[i] > 0.35 * sm.max()]
    peaks = sorted(peaks, key=lambda i: -sm[i])
    tips = []
    for i in peaks:                                   # keep up to 5 well-separated lobe tips
        if all(min(abs(i - j), nb - abs(i - j)) > 14 for j in tips):
            tips.append(i)
        if len(tips) == 5:
            break
    veins = np.zeros_like(m)

    def vein(x0, y0, ang, length, w0, w1, depth):
        dx, dy = math.cos(ang), math.sin(ang)
        px, py = gx - x0, gy - y0
        along = px * dx + py * dy
        perp = np.abs(-px * dy + py * dx)
        t = np.clip(along / length, 0, 1)
        w = w0 + (w1 - w0) * t
        on = (along > -w0) & (along < length)
        return np.where(on, depth * np.exp(-(perp / w) ** 2) * (1 - 0.6 * t), 0)

    for i in tips:
        ang = -np.pi + (i + 0.5) / nb * 2 * np.pi
        L = rmax[i] * 0.9
        veins = np.maximum(veins, vein(xb, yb, ang, L, 0.016, 0.006, 1.0))
        for t, s_len in ((0.3, 0.32), (0.5, 0.26), (0.7, 0.18)):     # side veins
            bx, by = xb + math.cos(ang) * L * t, yb + math.sin(ang) * L * t
            for sgn in (-1, 1):
                veins = np.maximum(veins, vein(bx, by, ang + sgn * 0.85, L * s_len, 0.008, 0.004, 0.5))
    fade = sstep((hf - 0.35) / 0.4)                    # veins fade out toward the margin
    hf = hf - 0.15 * veins * fade
    report["leaf_lobes"] = len(tips)
    # keep only the last part of the petiole so the blade dominates
    start = max(xb - 0.16, 0.0)
    hf[gx < start] = 0
    report["leaf_blade_start"] = round(float(xb), 3)
    return np.clip(hf, 0, None), start

leaf_hf, leaf_start = leaf_heightfield()
if a.leaf_debug:
    im = bpy.data.images.new("leaf", leaf_hf.shape[1], leaf_hf.shape[0])
    v = np.clip(leaf_hf / leaf_hf.max(), 0, 1)
    im.pixels[:] = np.dstack([v, v, v, np.ones_like(v)]).ravel().tolist()
    im.filepath_raw = a.leaf_debug; im.file_format = "PNG"; im.save()
    print("REPORT", json.dumps(report)); raise SystemExit(0)
LN = leaf_hf.shape[0]

# ---------------------------------------------------------------- vines and leaves
U = TH * R0
ivy = np.zeros_like(Z)
vines, cand = [], []
NV = 3
for k in range(NV):
    th0 = k * 2 * np.pi / NV + rng.uniform(-0.3, 0.3)
    turns = rng.uniform(0.45, 0.7)
    ph = rng.uniform(0, 2 * np.pi)
    vt = lambda zz, th0=th0, turns=turns, ph=ph: th0 + 2 * np.pi * turns * zz / H + 0.22 * np.sin(zz / 26 + ph)
    dvt = lambda zz, turns=turns, ph=ph: 2 * np.pi * turns / H + 0.22 / 26 * np.cos(zz / 26 + ph)
    dudz = R0 * dvt(Z)
    d = wrap(TH - vt(Z)) * R0 / np.sqrt(1 + dudz ** 2)
    amp = 2.0 - 0.6 * np.minimum(Z, H) / H
    sig = 1.5 - 0.4 * np.minimum(Z, H) / H
    ivy = np.maximum(ivy, amp * np.exp(-(d / sig) ** 2))
    vines.append((d, sig))
    zl = 6.0 + rng.uniform(0, 8)
    side = 1 if k % 2 == 0 else -1
    while zl < H - 4:
        du = R0 * dvt(zl)
        up = math.atan2(1.0, du)                       # direction the vine grows in (u, z)
        alpha = up - side * math.radians(rng.uniform(25, 60))   # stalk and blade point up and out
        cand.append(dict(vine=k, th=vt(zl), z=zl, alpha=alpha, L=rng.uniform(20, 28),
                         flip=rng.choice([-1, 1]), A=rng.uniform(2.2, 2.6)))
        side = -side
        zl += rng.uniform(8.5, 12.5)

leaf_h = np.zeros_like(Z)
leaf_mask = np.zeros(Z.shape, bool)
leaves, skipped = [], 0
for lf in cand:
    if lf["z"] > at(ztop, lf["th"]) - 3:              # stalk must sit on the wood
        skipped += 1; continue
    rows = np.abs(z - lf["z"]) < lf["L"] * 1.1
    du = wrap(TH[rows] - lf["th"]) * R0
    dzz = Z[rows] - lf["z"]
    ca, sa = math.cos(lf["alpha"]), math.sin(lf["alpha"])
    span = 1 - leaf_start                              # L = visible length (short petiole + blade)
    lx = leaf_start + (du * ca + dzz * sa) / lf["L"] * span
    ly = (-du * sa + dzz * ca) / lf["L"] * span * lf["flip"]
    h = lf["A"] * bilinear(leaf_hf, (lx + 0.05) / 1.1 * LN - 0.5, (ly + 0.55) / 1.1 * LN - 0.5)
    m = h > 0.3
    if (m & (Z[rows] < notch_top[None, :] + 2.0)).any():   # never cut a leaf at the bottom
        skipped += 1; continue
    leaf_h[rows] = np.maximum(leaf_h[rows], h)
    leaf_mask[rows] |= m
    leaves.append(lf)
report["leaves"] = len(leaves); report["leaves_skipped"] = skipped

vine_mask = np.zeros(Z.shape, bool)                  # vines end a little above their last leaf
for k, (d, sig) in enumerate(vines):
    zs = [lf["z"] for lf in leaves if lf["vine"] == k]
    vend = (max(zs) if zs else H - a.break_depth) + 5
    taper = np.clip((vend - Z) / 4, 0, 1)
    vine_mask |= np.abs(d) < sig * 1.15 * taper

# ivy lies on top of the bark plates: lift vines and leaves by the extra bark depth
lift = max(0.0, bark_depth - 1.7) + 0.6 * (bark_depth > 1.7)
relief = np.maximum(bark, np.maximum(np.where(ivy > 0.05, ivy + lift, 0), np.where(leaf_h > 0.05, leaf_h + lift, 0)))

# wall thickness: one line, two lines in the deepest bark fissures (darker with the light on)
mm_per_col = 2 * np.pi * R0 / NT
if a.wall_thick > a.wall:
    tk_wanted = treelib.fissure_thickness(bark, a.wall, a.wall_thick, a.thick_area, mm_per_col, dz,
                                          exclude=leaf_mask | vine_mask)
    tk = tk_wanted
else:
    tk = np.full(Z.shape, a.wall)
report["two_line_area_pct"] = round(float((tk > (a.wall + a.wall_thick) / 2).mean() * 100), 1)

# ---------------------------------------------------------------- printability
def slope_stats(r):
    rz = np.diff(r, axis=0) / dz
    rth = (np.roll(r, -1, axis=1) - r)[:-1] / (r[:-1] * (2 * np.pi / NT))
    nz = np.abs(rz) / np.sqrt(1 + rth ** 2 + rz ** 2)
    ang = np.degrees(np.arcsin(nz))
    return float(ang.max()), float((ang > a.max_slope_deg + 0.5).mean() * 100)

def limit_slope(r, s, K):
    return treelib.limit_slope(r, s, K, dz)

s = math.tan(math.radians(a.max_slope_deg))
kth = np.fft.rfftfreq(NT)[None, :]

def build(Rb):
    r_raw = log_body(Rb) + relief
    r = limit_slope(r_raw, s, int(math.ceil((r_raw.max() - r_raw.min()) / (s * dz))) + 1)
    # soften column-wise steps around the circumference; averaging slope-limited columns keeps the limit
    r = np.fft.irfft(np.fft.rfft(r, axis=1) * np.exp(-2 * (np.pi * 1.3 * kth) ** 2), n=NT, axis=1)
    X = r * np.cos(TH); Y = r * np.sin(TH)
    per = np.hypot(np.diff(np.c_[X, X[:, :1]], axis=1), np.diff(np.c_[Y, Y[:, :1]], axis=1)).sum(1)
    return r_raw, r, per

relief_mean = float(relief[Z <= H].mean())       # the bark relief adds to the widths: aim at the given widths
base_adj = -2 * relief_mean
Rb = a.width / 2
for _ in range(8 if a.max_circumference > 0 else 0):                         # shrink the log until every slice is short enough
    r_raw, r, per = build(Rb)
    excess = per[z <= H].max() - (a.max_circumference - 1.0)
    if excess <= 0:
        break
    Rb -= excess / (2 * np.pi) + 0.05
else:
    if a.max_circumference > 0:
        raise SystemExit("could not fit the circumference limit")
if a.max_circumference <= 0:
    r_raw, r, per = build(Rb)
    # calibrate: the slope limit and smoothing take a little off; aim the mean width above the foot at --width
    rows_w = (z > a.flare_height + 10) & (z < H - a.break_depth - 5)
    for _ in range(2):
        Rb += (a.width - 2 * float(r[rows_w].mean())) / 2
        base_adj += (a.base_width - 2 * float(r[0].mean())) / 2
        r_raw, r, per = build(Rb)
report["log_radius_mm"] = round(float(Rb), 2)
report["overhang_before_deg"], _ = slope_stats(r_raw)
report["overhang_max_deg"], report["faces_over_limit_pct"] = slope_stats(r)
X = r * np.cos(TH); Y = r * np.sin(TH)
report["max_circumference_mm"] = round(float(per[z <= H].max()), 1)      # wall path of the longest slice
report["max_width_mm"] = round(float(max(np.ptp(X, axis=1).max(), np.ptp(Y, axis=1).max())), 1)
report["max_radius_mm"] = round(float(r.max()), 2)
mw = 2 * r.mean(1)
report["mean_width_bed_mm"] = round(float(mw[0]), 1)
report["mean_width_at_25_50_100_150_mm"] = [round(float(np.interp(h, z, mw)), 1) for h in (25, 50, 100, 150)]
report["min_inner_radius_mm"] = round(float(r.min() - a.wall), 2)
bulb_rows = (z > 40) & (z < 92)                                  # G45 bulb, radius 22.5 mm
report["bulb_gap_mm"] = round(float((r[bulb_rows] - a.wall).min() - 22.5), 2)
if report["bulb_gap_mm"] < a.bulb_clearance:
    raise SystemExit(f"bulb too close to the wall: {report['bulb_gap_mm']} mm")

# thickness may grow upward only as far as the inner surface stays within the overhang limit:
# inner radius r - tk must not shrink faster than tan(limit) per mm of height
if a.wall_thick > a.wall:
    tk = treelib.limit_thickness_growth(tk_wanted, r, dz, a.max_slope_deg - 2, a.wall)
    report["two_line_area_pct"] = round(float((tk > (a.wall + a.wall_thick) / 2).mean() * 100), 1)

# ---------------------------------------------------------------- wall outline (what gets printed)
MM = 0.001
wood = (Z <= ztop[None, :]) & (Z >= notch_top[None, :])
# vines and leaves end where the wood is broken out at the bottom (nothing hangs into a notch)
M = wood | ((leaf_mask | vine_mask) & (Z >= notch_top[None, :] + 0.5))

def dil(row, k):
    out = row.copy()
    for s_ in range(1, k + 1):
        out |= np.roll(row, s_) | np.roll(row, -s_)
    return out

def ero(row, k):
    out = row.copy()
    for s_ in range(1, k + 1):
        out &= np.roll(row, s_) & np.roll(row, -s_)
    return out

# printable without supports: going down from the top, every wall cell needs wall in the layer
# below within tan(MAX_SLOPE) * dz along the circumference; where it has none, add the least
# wall that tapers down at that angle (thin bridges under leaf lobes that stick out sideways)
arc = float(r[z <= H].max()) * 2 * np.pi / NT
kk = 1                                               # one cell per layer: atan(arc / dz) ~ 41 deg
filled = 0
for i in range(NZ, 0, -1):
    cur, below = M[i], M[i - 1]
    unsup = cur & ~dil(below, kk)
    if unsup.any():
        add = ero(unsup, kk)
        add |= unsup & ~dil(below | add, kk)
        filled += int((add & ~below).sum())
        M[i - 1] = below | add
report["support_fill_mm2"] = round(filled * arc * dz, 1)
# one cell wider on each side so no strip is too thin to become quads (keeps the support relation)
M = np.array([dil(row, 1) for row in M])
# two-line wall only away from the broken edges: the edges stay one line wide (no wide ledges)
if a.wall_thick > a.wall:
    ke = int(math.ceil(2.5 / (2 * np.pi * R0 / NT))); kz_ = int(math.ceil(2.5 / dz))
    inner_ok = M.copy()
    for s_ in range(1, ke + 1):
        inner_ok &= np.roll(M, s_, 1) & np.roll(M, -s_, 1)
    for s_ in range(1, kz_ + 1):
        inner_ok[s_:] &= M[:-s_]; inner_ok[:-s_] &= M[s_:]
        inner_ok[:s_] &= True
    inner_ok[-kz_:] = False
    tk = np.where(inner_ok, tk, a.wall)
    report["two_line_area_pct"] = round(float((tk > (a.wall + a.wall_thick) / 2)[M].mean() * 100), 1)
report["edge_overhang_deg"] = round(math.degrees(math.atan(kk * arc / dz)), 1)

# quads where all four corners are wall; boundary vertices slide onto the smooth outline
Q = M[:-1] & np.roll(M[:-1], -1, 1) & M[1:] & np.roll(M[1:], -1, 1)
Fs = M.astype(float)
Fs = np.fft.irfft(np.fft.rfft(Fs, axis=1) * np.exp(-2 * (np.pi * 0.9 * np.fft.rfftfreq(NT)[None, :]) ** 2), n=NT, axis=1)
Fs[1:-1] = 0.25 * Fs[:-2] + 0.5 * Fs[1:-1] + 0.25 * Fs[2:]
Fs -= 0.5
gi = np.gradient(Fs, axis=0)
gj = (np.roll(Fs, -1, 1) - np.roll(Fs, 1, 1)) / 2
used = np.zeros(M.shape, bool); full = np.zeros(M.shape, int)
for di, dj in ((0, 0), (0, 1), (1, 0), (1, 1)):
    qq = np.zeros(M.shape, bool); qq[di:NZ + di] = np.roll(Q, dj, 1)
    used |= qq; full += qq
bnd = used & (full < 4)
bnd[0] = False                                         # z = 0 stays on the bed
g2 = gi ** 2 + gj ** 2 + 1e-9
oi = np.where(bnd, np.clip(-Fs * gi / g2, -0.7, 0.7), 0)
oj = np.where(bnd, np.clip(-Fs * gj / g2, -0.7, 0.7), 0)
II, JJ = np.meshgrid(np.arange(NZ + 1), np.arange(NT), indexing="ij")
pi_, pj = np.clip(II + oi, 0, NZ), JJ + oj
rr = bilinear(r, pj, pi_, wrap_x=True)
tt = pj * 2 * np.pi / NT
X = rr * np.cos(tt); Y = rr * np.sin(tt); Zv = pi_ * dz
idx = -np.ones(M.shape, int); idx[used] = np.arange(used.sum())
side_v = np.stack([X[used], Y[used], Zv[used]], -1) * MM
qi, qj = np.nonzero(Q)
qj1 = (qj + 1) % NT
side_f = np.stack([idx[qi, qj], idx[qi, qj1], idx[qi + 1, qj1], idx[qi + 1, qj]], -1).tolist()
report["print_height_mm"] = round(float(Zv[used].max()), 1)

def make_obj(name, verts, faces, smooth=True, coll=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts.tolist() if hasattr(verts, "tolist") else verts, [], faces)
    me.update()
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    ob = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(ob)
    return ob

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system = "METRIC"; sc.unit_settings.length_unit = "MILLIMETERS"

shell = make_obj("Lampshade", side_v, side_f)
bm = bmesh.new(); bm.from_mesh(shell.data)             # drop slivers from the outline snapping
bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6)
loose = [v for v in bm.verts if not v.link_faces]
bmesh.ops.delete(bm, geom=loose, context="VERTS")
# smooth the outline along itself: grid stair steps become straight slopes (no tiny ceilings)
bv = [v for v in bm.verts if v.is_boundary and v.co.z > 1e-7]
nbr = {v: [e.other_vert(v) for e in v.link_edges if e.is_boundary] for v in bv}
for _ in range(a.edge_smooth):
    new = {}
    for v, ns in nbr.items():
        if len(ns) == 2:
            new[v] = v.co * 0.5 + (ns[0].co + ns[1].co) * 0.25
    for v, c in new.items():
        v.co = c
bm.to_mesh(shell.data); bm.free()
shell.data.polygons.foreach_set("use_smooth", [True] * len(shell.data.polygons))
dec = shell.modifiers.new("Reduce", "DECIMATE")       # keeps the STL a sensible size
dec.ratio = a.decimate
# wall: the inner surface is set back horizontally by the wall thickness (what the slicer sees),
# not along the normals: in deep fissures a normal offset folds and makes small overhangs
dg0 = bpy.context.evaluated_depsgraph_get()
me_d = bpy.data.meshes.new_from_object(shell.evaluated_get(dg0))
shell.modifiers.clear()
old_me = shell.data; shell.data = me_d; bpy.data.meshes.remove(old_me)
bm = bmesh.new(); bm.from_mesh(me_d)
bm.verts.ensure_lookup_table()
outer = list(bm.verts)
co = np.array([v.co[:] for v in outer]) / MM
ang = np.arctan2(co[:, 1], co[:, 0]) % (2 * np.pi)
tkv = bilinear(tk, ang / (2 * np.pi) * NT, np.clip(co[:, 2] / dz, 0, NZ), wrap_x=True)
# direction: the vertex normal made horizontal and smoothed over the neighbours (a radial set-back
# would run along the side walls of the fissures and leave them paper-thin and twisted)
bm.normal_update()
nrm = np.array([v.normal[:] for v in outer]); nrm[:, 2] = 0
radial = co[:, :2] / np.maximum(np.hypot(co[:, 0], co[:, 1]), 1e-6)[:, None]
nh = nrm[:, :2]
nb = [[e.other_vert(v).index for e in v.link_edges] for v in outer]
for _ in range(6):
    nh = np.array([nh[i] + nh[js].sum(0) for i, js in enumerate(nb)])
    nh /= np.maximum(np.linalg.norm(nh, axis=1), 1e-9)[:, None]
weak = (nh * radial).sum(1) < 0.3                      # point the set-back inward, never sideways
nh[weak] = radial[weak]
inner = [bm.verts.new((v.co.x - d[0] * t * MM, v.co.y - d[1] * t * MM, v.co.z)) for v, d, t in zip(outer, nh, tkv)]
iof = {v: w for v, w in zip(outer, inner)}
outer_faces = list(bm.faces)
bnd_edges = [e for e in bm.edges if e.is_boundary]
for f in outer_faces:
    bm.faces.new([iof[v] for v in reversed(f.verts)])
for e in bnd_edges:
    f = e.link_faces[0]
    lv = list(f.verts); i = lv.index(e.verts[0])
    a_, b_ = (e.verts[0], e.verts[1]) if lv[(i + 1) % len(lv)] is e.verts[1] else (e.verts[1], e.verts[0])
    bm.faces.new([b_, a_, iof[a_], iof[b_]])
bm.normal_update()
bm.to_mesh(me_d); bm.free()
me_d.polygons.foreach_set("use_smooth", [True] * len(me_d.polygons))
# "thick" weights for the material: 0 = one line, 1 = two lines
wv = np.clip((np.concatenate([tkv, tkv]) - a.wall) / max(a.wall_thick - a.wall, 1e-6), 0, 1)
shell.vertex_groups.clear()
vg = shell.vertex_groups.new(name="thick")
for lvl in np.unique(np.round(wv, 2)):
    vg.add(np.nonzero(np.round(wv, 2) == lvl)[0].tolist(), float(lvl), "REPLACE")
jj = np.arange(NT)
rh = a.hole / 2
# plate edge follows the wall, dented in under the notches (smooth V, never closer than 3 mm to the hole)
dent = np.clip(np.where(notch > 0, notch, 0) * 0.55, 0, None)
dent = np.fft.irfft(np.fft.rfft(dent) * np.exp(-2 * (np.pi * 3 * np.fft.rfftfreq(NT)) ** 2), n=NT)
ro_mm = np.maximum(r[0] - a.wall * 0.5 - dent, rh + 3)
report["plate_dent_max_mm"] = round(float((r[0] - a.wall * 0.5 - ro_mm).max()), 1)
ro = ro_mm * MM
pl_v = np.concatenate([
    np.stack([ro * np.cos(th), ro * np.sin(th), np.zeros(NT)], -1),
    np.stack([ro * np.cos(th), ro * np.sin(th), np.full(NT, a.bottom * MM)], -1),
    np.stack([rh * MM * np.cos(th), rh * MM * np.sin(th), np.zeros(NT)], -1),
    np.stack([rh * MM * np.cos(th), rh * MM * np.sin(th), np.full(NT, a.bottom * MM)], -1)])
OB, OT, IB, IT = 0, NT, 2 * NT, 3 * NT
nx = lambda j: (j + 1) % NT
pl_f = ([(OB + j, OB + nx(j), OT + nx(j), OT + j) for j in jj] + [(OT + j, OT + nx(j), IT + nx(j), IT + j) for j in jj]
        + [(IT + j, IT + nx(j), IB + nx(j), IB + j) for j in jj] + [(IB + j, IB + nx(j), OB + nx(j), OB + j) for j in jj])
plate = make_obj("Lampshade bottom", pl_v, pl_f, smooth=False)

# print file: the thin shell (wall = one line) + bottom plate with the lampholder hole
dg = bpy.context.evaluated_depsgraph_get()
nonman = 0
for ob in (shell, plate):
    bm = bmesh.new(); bm.from_object(ob, dg)
    nonman += sum(1 for e in bm.edges if not e.is_manifold)
    tris_ = sum(len(f.verts) - 2 for f in bm.faces)
    report["print_triangles"] = report.get("print_triangles", 0) + tris_
    bm.free()
report["print_nonmanifold_edges"] = nonman
bm = bmesh.new(); bm.from_mesh(shell.data); bm.faces.ensure_lookup_table()
seen = set(); parts = []
for f0 in bm.faces:
    if f0.index in seen: continue
    stack = [f0]; seen.add(f0.index); cnt = 0; zmin = 1e9
    while stack:
        f = stack.pop(); cnt += 1
        zmin = min(zmin, min(v.co.z for v in f.verts))
        for e in f.edges:
            for g in e.link_faces:
                if g.index not in seen:
                    seen.add(g.index); stack.append(g)
    parts.append((cnt, round(zmin / MM, 2)))
bm.free()
report["wall_pieces"] = len(parts)
report["floating_pieces"] = [p for p in parts if p[1] > 0.01]
ev = shell.evaluated_get(dg).data
co_ = np.empty(len(ev.vertices) * 3); ev.vertices.foreach_get("co", co_); co_ = co_.reshape(-1, 3) / MM
rad_ = np.hypot(co_[:, 0], co_[:, 1])
report["eval_max_radius_mm"] = round(float(rad_.max()), 2)
report["eval_spikes"] = int((rad_ > r.max() + 1).sum())
fn = np.empty(len(ev.polygons) * 3); ev.polygons.foreach_get("normal", fn); fn = fn.reshape(-1, 3)
fa = np.empty(len(ev.polygons)); ev.polygons.foreach_get("area", fa)
fc = np.empty(len(ev.polygons) * 3); ev.polygons.foreach_get("center", fc); fc = fc.reshape(-1, 3) / MM
down = (fn[:, 2] < 0) & (fc[:, 2] > a.bottom + 0.3)
tilt = np.degrees(np.arcsin(np.clip(-fn[:, 2], 0, 1)))
report["mesh_overhang_area_over_45deg_pct"] = round(float(fa[down & (tilt > 45)].sum() / fa.sum() * 100), 3)
report["mesh_overhang_area_over_60deg_pct"] = round(float(fa[down & (tilt > 60)].sum() / fa.sum() * 100), 3)
co0 = np.empty(len(shell.data.vertices) * 3); shell.data.vertices.foreach_get("co", co0); co0 = co0.reshape(-1, 3) / MM
report["base_max_radius_mm"] = round(float(np.hypot(co0[:, 0], co0[:, 1]).max()), 2)
os.makedirs(os.path.join(HERE, "export"), exist_ok=True)
stl = os.path.join(HERE, "export", NAME + ".stl")
# export copy: modifiers applied, nothing below the bed (the thickened wall edge can dip a
# fraction of a mm below z = 0, and the slicer would then lift the whole part off the bed)
exp_me = bpy.data.meshes.new_from_object(shell.evaluated_get(dg))
co_e = np.empty(len(exp_me.vertices) * 3); exp_me.vertices.foreach_get("co", co_e); co_e = co_e.reshape(-1, 3)
report["below_bed_mm"] = round(float(-min(co_e[:, 2].min(), 0)) / MM, 3)
co_e[:, 2] = np.maximum(co_e[:, 2], 0); exp_me.vertices.foreach_set("co", co_e.ravel()); exp_me.update()
exp_ob = bpy.data.objects.new("Lampshade export", exp_me); sc.collection.objects.link(exp_ob)
bpy.ops.object.select_all(action="DESELECT"); exp_ob.select_set(True); plate.select_set(True)
bpy.context.view_layer.objects.active = exp_ob
bpy.ops.wm.stl_export(filepath=stl, export_selected_objects=True, apply_modifiers=True, global_scale=1000.0, ascii_format=False)
bpy.data.objects.remove(exp_ob, do_unlink=True); bpy.data.meshes.remove(exp_me)
report["stl_mb"] = round(os.path.getsize(stl) / 1e6, 1)

def mat(name, base, rough=0.5, metal=0.0, emit=None, translucent=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nodes = nt.nodes
    bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    out = next(n for n in nodes if n.type == "OUTPUT_MATERIAL")
    bsdf.inputs["Base Color"].default_value = (*base, 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emit:
        bsdf.inputs["Emission Color"].default_value = (*emit[0], 1)
        bsdf.inputs["Emission Strength"].default_value = emit[1]
    return m, nt, bsdf, out

def wood_pla():
    # Geeetech Wood PLA "Black Walnut": spool colour measured ~ sRGB #937F5F; smooth satin
    # surface with only very faint fibre specks; vase-mode layer lines every 0.25 mm
    m, nt, bsdf, out = mat("Wood PLA (Geeetech Black Walnut)", (0.29, 0.215, 0.113), rough=0.55)
    n = nt.nodes; l = nt.links
    tc = n.new("ShaderNodeTexCoord")
    speck = n.new("ShaderNodeTexNoise"); speck.inputs["Scale"].default_value = 1500; speck.inputs["Detail"].default_value = 1
    blotch = n.new("ShaderNodeTexNoise"); blotch.inputs["Scale"].default_value = 18
    r1 = n.new("ShaderNodeValToRGB"); r1.color_ramp.elements[0].position = 0.66; r1.color_ramp.elements[1].position = 0.74
    r1.color_ramp.elements[0].color = (1, 1, 1, 1); r1.color_ramp.elements[1].color = (0.86, 0.84, 0.8, 1)
    r2 = n.new("ShaderNodeValToRGB")
    r2.color_ramp.elements[0].color = (0.272, 0.2, 0.104, 1); r2.color_ramp.elements[1].color = (0.305, 0.228, 0.12, 1)
    mix = n.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = 1
    l.new(tc.outputs["Object"], speck.inputs["Vector"]); l.new(tc.outputs["Object"], blotch.inputs["Vector"])
    l.new(speck.outputs["Fac"], r1.inputs["Fac"]); l.new(blotch.outputs["Fac"], r2.inputs["Fac"])
    l.new(r2.outputs["Color"], mix.inputs["A"]); l.new(r1.outputs["Color"], mix.inputs["B"])
    l.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    # layer lines: bands along Z with 0.25 mm period (coordinates in metres)
    wave = n.new("ShaderNodeTexWave"); wave.wave_type = "BANDS"; wave.bands_direction = "Z"
    wave.inputs["Scale"].default_value = 2 * math.pi / (10 * 0.00025); wave.inputs["Distortion"].default_value = 0
    bump = n.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.12; bump.inputs["Distance"].default_value = 0.00005
    l.new(tc.outputs["Object"], wave.inputs["Vector"]); l.new(wave.outputs["Fac"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    tr = n.new("ShaderNodeBsdfTranslucent"); tr.inputs["Color"].default_value = (0.7, 0.45, 0.2, 1)
    ms = n.new("ShaderNodeMixShader"); ms.inputs["Fac"].default_value = 0.18
    # two-line wall lets through less light: translucency from the "thick" vertex group
    at_ = n.new("ShaderNodeAttribute"); at_.attribute_name = "thick"
    mr = n.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = 0.30; mr.inputs["To Max"].default_value = 0.06
    l.new(at_.outputs["Fac"], mr.inputs["Value"]); l.new(mr.outputs["Result"], ms.inputs["Fac"])
    l.new(bsdf.outputs["BSDF"], ms.inputs[1]); l.new(tr.outputs["BSDF"], ms.inputs[2])
    l.new(ms.outputs["Shader"], out.inputs["Surface"])
    return m

wood = wood_pla()
shell.data.materials.append(wood); plate.data.materials.append(wood)
brass, *_ = mat("Brass", (0.78, 0.58, 0.32), rough=0.28, metal=1.0)
black, *_ = mat("Bakelite", (0.015, 0.015, 0.015), rough=0.35)
glass, _, glass_bsdf, _ = mat("Bulb", (0.95, 0.95, 0.93), rough=0.4, emit=((1.0, 0.72, 0.42), 0.0))

def cyl(name, r_mm, z0, z1, m, verts=96):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r_mm * MM, depth=(z1 - z0) * MM,
                                        location=(0, 0, (z0 + z1) / 2 * MM))
    ob = bpy.context.object; ob.name = name; ob.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return ob

cyl("Pole", 8, -900, -28, brass)
cyl("Lampholder body", 17, -30, 0, black)                         # UK B22 bayonet lampholder
cyl("Lampholder skirt", 14.2, 0, 22, black)
cyl("Shade ring", 19.5, a.bottom, a.bottom + 4, black)
cyl("Bulb cap B22", 11, 22, 34, brass)
cyl("Bulb neck", 13, 34, 46, glass)
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=22.5 * MM, location=(0, 0, 66 * MM))
bulb = bpy.context.object; bulb.name = "Bulb G45 LED"; bulb.data.materials.append(glass); bpy.ops.object.shade_smooth()

world = bpy.data.worlds.new("World"); sc.world = world; world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")

def area(name, loc, size, energy, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, "AREA"); ld.size = size; ld.energy = energy; ld.color = color
    ob = bpy.data.objects.new(name, ld); sc.collection.objects.link(ob); ob.location = loc
    c = ob.constraints.new("TRACK_TO"); c.target = target; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    return ld

target = bpy.data.objects.new("Target", None); sc.collection.objects.link(target)
target.location = (0, 0, H / 2 * MM - 0.005)
key = area("Key", (-0.55, -0.4, 0.32), 0.35, 40)
rim = area("Rim", (0.45, 0.55, 0.35), 0.4, 30, (1.0, 0.97, 0.92))
fill = area("Fill", (0.6, -0.5, 0.05), 0.6, 8)
pd = bpy.data.lights.new("Bulb light", "POINT"); pd.shadow_soft_size = 0.012; pd.color = (1.0, 0.72, 0.42)
pob2 = bpy.data.objects.new("Bulb light", pd); sc.collection.objects.link(pob2); pob2.location = (0, 0, 66 * MM)

cam_d = bpy.data.cameras.new("Camera"); cam_d.lens = 85
cam = bpy.data.objects.new("Camera", cam_d); sc.collection.objects.link(cam); sc.camera = cam
cc = cam.constraints.new("TRACK_TO"); cc.target = target; cc.track_axis = "TRACK_NEGATIVE_Z"; cc.up_axis = "UP_Y"

def place_cam(dist, az, el, tz):
    target.location = (0, 0, tz * MM)
    cam.location = (dist * math.cos(math.radians(el)) * math.cos(math.radians(az)),
                    dist * math.cos(math.radians(el)) * math.sin(math.radians(az)),
                    tz * MM + dist * math.sin(math.radians(el)))

def setup(mode):
    if mode in ("day", "detail"):
        bg.inputs["Color"].default_value = (0.62, 0.63, 0.65, 1); bg.inputs["Strength"].default_value = 0.42
        key.energy, rim.energy, fill.energy, pd.energy = 30, 24, 6, 0
        sc.view_settings.exposure = a.day_exposure
        glass_bsdf.inputs["Emission Strength"].default_value = 0
    else:
        bg.inputs["Color"].default_value = (0.05, 0.055, 0.07, 1); bg.inputs["Strength"].default_value = 0.25
        key.energy, rim.energy, fill.energy, pd.energy = 0, 1.2, 0, 5.0
        sc.view_settings.exposure = 1.0
        glass_bsdf.inputs["Emission Strength"].default_value = 25
    if mode == "detail":
        place_cam(0.36, -70, 8, 120)
    else:
        place_cam(0.8, -55, 17, 95)

w, h = (int(v) for v in a.res.split("x"))
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = a.samples
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = w, h
sc.render.image_settings.file_format = "PNG"   # rendered to a temp PNG, saved as small JPGs below
sc.view_settings.view_transform = "AgX"
try:
    sc.view_settings.look = "AgX - Punchy"
except TypeError:
    pass
os.makedirs(os.path.join(HERE, "renders"), exist_ok=True)


def web_jpg(src, dst, max_side, quality=82):
    """Save a render as a small JPG for the README (longest side max_side px)."""
    im = bpy.data.images.load(src)
    w0, h0 = im.size
    s = min(1.0, max_side / max(w0, h0))
    im.scale(max(1, round(w0 * s)), max(1, round(h0 * s)))
    im.file_format = "JPEG"
    im.save(filepath=dst, quality=quality)
    bpy.data.images.remove(im)


modes = [] if a.render == "none" else a.render.split(",")
for mode in modes:
    setup(mode)
    t1 = time.time()
    tmp = os.path.join(HERE, "renders", f"{mode}.tmp.png")
    sc.render.filepath = tmp
    bpy.ops.render.render(write_still=True)
    web_jpg(tmp, os.path.join(HERE, "renders", f"{mode}.jpg"), 800)
    if mode == "day":     # small picture for the README gallery
        web_jpg(tmp, os.path.join(HERE, "renders", "preview.jpg"), 480, 80)
    os.remove(tmp)
    report[f"render_{mode}_s"] = round(time.time() - t1)
setup("day")
if not a.no_save:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, NAME + ".blend"), compress=True)
report["total_s"] = round(time.time() - t0)
print("REPORT " + json.dumps(report))
