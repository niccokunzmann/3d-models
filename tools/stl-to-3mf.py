# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""Convert a binary STL (mm) to a 3MF file (units in the file, vertices shared).
   .venv/bin/python tools/stl-to-3mf.py in.stl out.3mf ["Object name"]"""
import sys, zipfile
import numpy as np
src, out = sys.argv[1], sys.argv[2]
name = sys.argv[3] if len(sys.argv) > 3 else src.rsplit("/", 1)[-1].rsplit(".", 1)[0]
data = open(src, "rb").read()
n = int(np.frombuffer(data, "<u4", 1, 80)[0])
rec = np.frombuffer(data, np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), n, 84)
v = rec["v"].reshape(-1, 3).astype(np.float64)
uniq, idx = np.unique(np.round(v, 5), axis=0, return_inverse=True)
tri = idx.reshape(-1, 3)
tri = tri[(tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2])]
verts = "\n".join('<vertex x="%.4f" y="%.4f" z="%.4f"/>' % tuple(p) for p in uniq)
tris = "\n".join('<triangle v1="%d" v2="%d" v3="%d"/>' % tuple(t) for t in tri)
model = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" '
         'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">\n'
         '<metadata name="Title">%s</metadata>\n<resources>\n<object id="1" name="%s" type="model">\n<mesh>\n'
         '<vertices>\n%s\n</vertices>\n<triangles>\n%s\n</triangles>\n</mesh>\n</object>\n</resources>\n'
         '<build>\n<item objectid="1"/>\n</build>\n</model>\n') % (name, name, verts, tris)
types = ('<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
         '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
         '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>\n')
rels = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>\n')
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("[Content_Types].xml", types); z.writestr("_rels/.rels", rels); z.writestr("3D/3dmodel.model", model)
print("wrote", out, len(uniq), "vertices", len(tri), "triangles")
