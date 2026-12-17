# Render preview pictures of a model for its README (Blender, headless).
#   blender --background --python tools/preview.py -- models/<name> [--overhang 45]
# Uses the newest export/*.stl, else export/*.glb, else <name>.blend. Writes:
#   renders/views.jpg      three views (front, back three-quarter, top)
#   renders/overhangs.jpg  same mesh from three angles; red = faces steeper than --overhang
#                          degrees from vertical (would need support when 3D printed)
#   renders/preview.jpg    small front view for the README gallery, only if there is none yet
#                          (a nicer render can replace it)
import bpy, glob, math, os, sys
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
model = os.path.abspath(argv[0]) if argv else sys.exit("usage: ... -- models/<name> [--overhang 45]")
limit = float(argv[argv.index("--overhang") + 1]) if "--overhang" in argv else 45.0
name = os.path.basename(model.rstrip("/"))

bpy.ops.wm.read_factory_settings(use_empty=True)
newest = lambda fs: sorted(fs, key=os.path.getmtime, reverse=True)   # the latest version
stl = newest(glob.glob(os.path.join(model, "export", "*.stl")))
glb = newest(glob.glob(os.path.join(model, "export", "*.glb")))
if stl:
    bpy.ops.wm.stl_import(filepath=stl[0])
elif glb:
    bpy.ops.import_scene.gltf(filepath=glb[0])
elif os.path.exists(os.path.join(model, name + ".blend")):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(model, name + ".blend"))
else:
    sys.exit("nothing to preview in " + model)
sc = bpy.context.scene
for o in list(sc.objects):
    if o.type in ("CAMERA", "LIGHT"):
        bpy.data.objects.remove(o)
obs = [o for o in sc.objects if o.type == "MESH" and o.visible_get()]
dg = bpy.context.evaluated_depsgraph_get()

# one joined copy, evaluated, in world space
me = bpy.data.meshes.new("preview")
import bmesh
bm = bmesh.new()
for o in obs:
    m = o.evaluated_get(dg).to_mesh()
    m.transform(o.matrix_world)
    bm.from_mesh(m)
    o.evaluated_get(dg).to_mesh_clear()
bm.to_mesh(me); bm.free()
for o in list(sc.objects):
    bpy.data.objects.remove(o)
ob = bpy.data.objects.new("preview", me); sc.collection.objects.link(ob)

n = len(me.polygons)
co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
lo, hi = co.min(0), co.max(0); mid = (lo + hi) / 2; size = float((hi - lo).max())
fn = np.empty(n * 3); me.polygons.foreach_get("normal", fn); fn = fn.reshape(-1, 3)
fc = np.empty(n * 3); me.polygons.foreach_get("center", fc); fc = fc.reshape(-1, 3)
bad = (-fn[:, 2] > math.cos(math.radians(limit))) & (fc[:, 2] > lo[2] + 0.002 * (hi[2] - lo[2]))
fa = np.empty(n); me.polygons.foreach_get("area", fa)

base = bpy.data.materials.new("base"); base.diffuse_color = (0.62, 0.5, 0.36, 1)
red = bpy.data.materials.new("red"); red.diffuse_color = (0.9, 0.05, 0.05, 1)
me.materials.append(base); me.materials.append(red)

sc.render.engine = "BLENDER_WORKBENCH"
sh = sc.display.shading
sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_cavity = True; sh.cavity_type = "BOTH"
sc.render.film_transparent = False
sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.93, 0.93, 0.93)
sc.view_settings.view_transform = "Standard"
R = 700
sc.render.resolution_x = sc.render.resolution_y = R
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = "ORTHO"; cam.data.ortho_scale = size * 1.15
cam.data.clip_end = size * 20

def shot(az, el, path):
    a, e = math.radians(az), math.radians(el)
    d = size * 5
    cam.location = (mid[0] + d * math.cos(e) * math.sin(a), mid[1] - d * math.cos(e) * math.cos(a), mid[2] + d * math.sin(e))
    cam.rotation_euler = (math.radians(90) - e, 0, a)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(path)
    px = np.array(im.pixels[:]).reshape(R, R, 4)
    bpy.data.images.remove(im); os.remove(path)
    return px

def save_jpg(px, out, max_side=1000, quality=82):
    h, w = px.shape[:2]
    img = bpy.data.images.new("sheet", w, h, alpha=False)
    img.pixels = px.ravel().tolist()
    s = min(1.0, max_side / max(w, h))
    img.scale(max(1, round(w * s)), max(1, round(h * s)))
    img.file_format = "JPEG"
    img.save(filepath=out, quality=quality)
    bpy.data.images.remove(img)
    print("WROTE", out)

def sheet(views, out):
    tiles = [shot(az, el, out + ".%d.png" % i) for i, (az, el) in enumerate(views)]
    # crop empty columns left and right of each view (keep a margin)
    for i, t in enumerate(tiles):
        used = np.where((np.abs(t[:, :, :3] - t[0, 0, :3]).max(2) > 0.02).any(0))[0]
        if len(used):
            m = R // 20
            tiles[i] = t[:, max(0, used[0] - m):min(R, used[-1] + 1 + m)]
    save_jpg(np.concatenate(tiles, axis=1), out)
    return tiles

os.makedirs(os.path.join(model, "renders"), exist_ok=True)
me.polygons.foreach_set("material_index", [0] * n)
views = sheet([(0, 10), (135, 20), (0, 89.9)], os.path.join(model, "renders", "views.jpg"))
if not os.path.exists(os.path.join(model, "renders", "preview.jpg")):
    save_jpg(views[0], os.path.join(model, "renders", "preview.jpg"), 480, 80)
me.polygons.foreach_set("material_index", bad.astype(int).tolist())
sheet([(0, -20), (120, -20), (240, -20)], os.path.join(model, "renders", "overhangs.jpg"))
print("OVERHANG faces over %.0f deg: %d (%.3f %% of the area)" % (limit, int(bad.sum()), 100 * fa[bad].sum() / fa.sum()))
