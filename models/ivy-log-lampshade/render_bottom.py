# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""Render the bottom close-up of the lamp shade from its .blend.
   blender --background --python render_bottom.py -- <name>.blend renders/bottom.jpg"""
import bpy, os, sys
blend, out = sys.argv[sys.argv.index("--") + 1:][:2]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend))
sc = bpy.context.scene
cam = sc.camera
cam.location = (0.16, -0.16, 0.035)
e = bpy.data.objects.new("bottom target", None); sc.collection.objects.link(e); e.location = (0, 0, 0.03)
for c in list(cam.constraints):
    cam.constraints.remove(c)
c = cam.constraints.new("TRACK_TO"); c.target = e; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
cam.data.lens = 70
sc.cycles.samples = 48
sc.render.resolution_x, sc.render.resolution_y = 900, 600
tmp = os.path.abspath(out) + ".tmp.png"
sc.render.filepath = tmp
bpy.ops.render.render(write_still=True)
im = bpy.data.images.load(tmp)
im.scale(800, 533); im.file_format = "JPEG"
im.save(filepath=os.path.abspath(out), quality=82)
os.remove(tmp)
print("wrote", out)
