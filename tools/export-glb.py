# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""Export objects of a .blend as a GLB for viewing (Sketchfab, web, AR), with a simple PBR material.
   blender --background --python tools/export-glb.py -- in.blend out.glb "Obj A,Obj B" [#RRGGBB] [roughness]
Procedural shader nodes do not survive glTF, so the objects get one Principled material in the
given colour (the filament colour). Modifiers are applied; units stay metres (glTF standard)."""
import bpy, os, sys
argv = sys.argv[sys.argv.index("--") + 1:]
blend, out, names = os.path.abspath(argv[0]), os.path.abspath(argv[1]), [n.strip() for n in argv[2].split(",")]
hexcol = argv[3] if len(argv) > 3 else "#937F5F"
rough = float(argv[4]) if len(argv) > 4 else 0.55
bpy.ops.wm.open_mainfile(filepath=blend)
srgb = [int(hexcol.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
m = bpy.data.materials.new("Print colour " + hexcol); m.use_nodes = True
b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
b.inputs["Base Color"].default_value = (*lin, 1); b.inputs["Roughness"].default_value = rough
obs = []
for n in names:
    ob = bpy.data.objects.get(n)
    if ob is None:
        sys.exit("no object named %r in %s" % (n, blend))
    ob.data.materials.clear(); ob.data.materials.append(m)
    obs.append(ob)
bpy.ops.object.select_all(action="DESELECT")
for ob in obs:
    ob.hide_set(False); ob.select_set(True)
bpy.context.view_layer.objects.active = obs[0]
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True, export_apply=True,
                          export_cameras=False, export_lights=False, export_yup=True)
print("wrote", out, round(os.path.getsize(out) / 1e6, 1), "MB")
