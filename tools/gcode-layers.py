# Draw the toolpaths of chosen layers of a G-code file side by side (needs Pillow: .venv/bin/python).
#   .venv/bin/python tools/gcode-layers.py file.gcode renders/layers.jpg 0.3,5.1,100.1
# Brown: outer wall, orange: solid skin, grey: skirt/brim, blue: support, red: anything else;
# thin light-blue lines are travel moves.
import re, sys
from PIL import Image, ImageDraw

f, out = sys.argv[1], sys.argv[2]
want = [float(v) for v in sys.argv[3].split(",")]
COL = {"WALL-OUTER": (150, 90, 30), "WALL-INNER": (200, 120, 40), "SKIN": (230, 170, 80),
       "SKIRT": (120, 120, 120), "SUPPORT": (0, 120, 255), "SUPPORT-INTERFACE": (0, 80, 200)}
z = 0.0; typ = None; x = y = 0.0
paths = {w: [] for w in want}
for line in open(f, errors="replace"):
    if line.startswith(";TYPE:"):
        typ = line[6:].strip()
    elif line.startswith(("G0", "G1")):
        d = {k: float(v) for k, v in re.findall(r"([XYZE])([-0-9.]+)", line.split(";")[0])}
        z = d.get("Z", z); nx, ny = d.get("X", x), d.get("Y", y)
        for w in want:
            if abs(z - w) < 0.01:
                paths[w].append((x, y, nx, ny, "E" in d and line.startswith("G1"), typ))
        x, y = nx, ny
pts = [(a, b) for p in paths.values() for (a, b, c, d, e, t) in p if e] + \
      [(c, d) for p in paths.values() for (a, b, c, d, e, t) in p if e]
if not pts:
    sys.exit("no extrusion on those layers")
xs, ys = [p[0] for p in pts], [p[1] for p in pts]
cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
S = 540 / max(max(xs) - min(xs), max(ys) - min(ys), 1)
tiles = []
for w in want:
    im = Image.new("RGB", (600, 630), "white"); dr = ImageDraw.Draw(im)
    P = lambda px, py: (300 + (px - cx) * S, 330 - (py - cy) * S)
    for (x0, y0, x1, y1, ext, t) in paths[w]:
        if ext:
            dr.line([P(x0, y0), P(x1, y1)], fill=COL.get(t, (255, 0, 0)), width=3)
        else:
            dr.line([P(x0, y0), P(x1, y1)], fill=(200, 220, 255), width=1)
    dr.text((10, 8), "layer at z = %.1f mm" % w, fill="black")
    tiles.append(im)
W = Image.new("RGB", (600 * len(tiles), 630), "white")
for i, t in enumerate(tiles):
    W.paste(t, (600 * i, 0))
if W.width > 2000:
    W = W.resize((2000, round(W.height * 2000 / W.width)), Image.LANCZOS)
W.save(out, "JPEG", quality=85, optimize=True, progressive=True)
print("WROTE", out)
