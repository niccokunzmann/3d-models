# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""Upload a model to Sketchfab as a DRAFT (not published) with title, description, tags and license.
   python3 tools/sketchfab-upload.py model.glb meta.json VERSION out.json
meta.json: {"name", "description", "tags": [...], "categories": [...], "license": "by-sa"};
"{version}" in name/description is replaced. The token comes from BMCP_SKETCHFAB_TOKEN (environment)
or the repository's .secrets.env. Prints the model URL and writes {"uid", "url", ...} to out.json."""
import json, os, re, subprocess, sys
model, meta_f, version, out = sys.argv[1:5]
meta = json.load(open(meta_f))
tok = os.environ.get("BMCP_SKETCHFAB_TOKEN")
if not tok:
    sec = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".secrets.env")
    m = re.search(r"^BMCP_SKETCHFAB_TOKEN=(\S+)", open(sec).read(), re.M) if os.path.exists(sec) else None
    tok = m and m.group(1)
if not tok:
    sys.exit("no Sketchfab token: set BMCP_SKETCHFAB_TOKEN or put it in .secrets.env")
fill = lambda s: s.replace("{version}", str(version))
form = [("name", fill(meta["name"])), ("description", fill(meta["description"])), ("license", meta.get("license", "by-sa")),
        ("isPublished", "false"), ("isInspectable", "true")]
form += [("tags", t) for t in meta.get("tags", [])] + [("categories", c) for c in meta.get("categories", [])]
args = ["curl", "-sS", "-m", "1800", "-D", "-", "-o", "/dev/null", "-w", "HTTP %{http_code}\n",
        "-H", "Authorization: Token " + tok, "-F", "modelFile=@" + os.path.abspath(model)]
for k, v in form:
    args += ["--form-string", "%s=%s" % (k, v)]
args.append("https://api.sketchfab.com/v3/models")
p = subprocess.run(args, capture_output=True, text=True)
head = p.stdout
code = re.search(r"HTTP (\d+)", head)
loc = re.search(r"^location: *(\S+)", head, re.I | re.M)
if not code or code.group(1) not in ("201", "202") or not loc:
    sys.exit("upload failed: " + (head[-800:] + p.stderr[-400:]).replace(tok, "***"))
uid = loc.group(1).rstrip("/").rsplit("/", 1)[-1]
res = {"uid": uid, "url": "https://sketchfab.com/3d-models/" + uid, "edit": "https://sketchfab.com/models/%s/edit" % uid,
       "version": version, "draft": True, "file": os.path.basename(model)}
json.dump(res, open(out, "w"), indent=1)
print("uploaded as draft:", res["url"], "(edit:", res["edit"] + ")")
