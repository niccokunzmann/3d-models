# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""Upload a model to Sketchfab as a DRAFT, or update the text of an uploaded one.
   python3 tools/sketchfab-upload.py model.glb meta.json VERSION out.json          # new draft
   python3 tools/sketchfab-upload.py --update out.json meta.json VERSION            # PATCH name, description, tags...
meta.json: {"name", "description", "images": [[alt, url], ...], "tags": [...], "categories": [...],
"license": "by-sa"}; "{version}" in name, description and image URLs is replaced. The images are added
at the bottom of the description as Markdown (Sketchfab shows images from outside URLs, e.g. the
version's tag on GitHub). The token comes from BMCP_SKETCHFAB_TOKEN or the repository's .secrets.env
and is passed to curl in a temporary file, not on the command line."""
import json, os, re, subprocess, sys, tempfile

def token():
    tok = os.environ.get("BMCP_SKETCHFAB_TOKEN")
    if not tok:
        sec = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".secrets.env")
        m = re.search(r"^BMCP_SKETCHFAB_TOKEN=(\S+)", open(sec).read(), re.M) if os.path.exists(sec) else None
        tok = m and m.group(1)
    if not tok:
        sys.exit("no Sketchfab token: set BMCP_SKETCHFAB_TOKEN or put it in .secrets.env")
    return tok

def fields(meta, version):
    fill = lambda s: s.replace("{version}", str(version))
    desc = fill(meta["description"]).rstrip()
    if meta.get("images"):
        desc += "\n\n## Pictures\n\n" + "\n\n".join("![%s](%s)" % (alt, fill(url)) for alt, url in meta["images"])
    if len(desc) > 1024:                                      # Sketchfab's limit
        sys.exit("description is %d characters, Sketchfab allows 1024: shorten it or use fewer images" % len(desc))
    return {"name": fill(meta["name"]), "description": desc, "license": meta.get("license", "by-sa"),
            "tags": meta.get("tags", []), "categories": meta.get("categories", [])}

def curl(args, tok):
    """Headers, then the response body (cut), then "HTTP <code>"."""
    with tempfile.NamedTemporaryFile("w", delete=False) as h:
        h.write("Authorization: Token %s\n" % tok)
    body = h.name + ".body"
    try:
        os.chmod(h.name, 0o600)
        p = subprocess.run(["curl", "-sS", "-m", "1800", "-D", "-", "-o", body, "-w", "HTTP %{http_code}\n",
                            "-H", "@" + h.name] + args, capture_output=True, text=True)
        b = open(body, errors="replace").read(2000) if os.path.exists(body) else ""
    finally:
        os.unlink(h.name)
        if os.path.exists(body):
            os.unlink(body)
    head, _, code = p.stdout.rpartition("HTTP ")
    return (head + "\n" + b + "\nHTTP " + code + p.stderr).replace(tok, "***")

def upload(model, meta, version, out):
    tok, f = token(), fields(meta, version)
    form = [("name", f["name"]), ("description", f["description"]), ("license", f["license"]),
            ("isPublished", "false"), ("isInspectable", "true")]
    form += [("tags", t) for t in f["tags"]] + [("categories", c) for c in f["categories"]]
    args = ["-F", "modelFile=@" + os.path.abspath(model)]
    for k, v in form:
        args += ["--form-string", "%s=%s" % (k, v)]
    head = curl(args + ["https://api.sketchfab.com/v3/models"], tok)
    code, loc = re.search(r"HTTP (\d+)", head), re.search(r"^location: *(\S+)", head, re.I | re.M)
    if not code or code.group(1) not in ("201", "202") or not loc:
        sys.exit("upload failed: " + head[-800:])
    uid = loc.group(1).rstrip("/").rsplit("/", 1)[-1]
    res = {"uid": uid, "url": "https://sketchfab.com/3d-models/" + uid,
           "edit": "https://sketchfab.com/models/%s/edit" % uid, "version": version, "draft": True,
           "file": os.path.basename(model)}
    json.dump(res, open(out, "w"), indent=1)
    print("uploaded as draft:", res["url"], "(edit:", res["edit"] + ")")

def update(out, meta, version):
    tok, f = token(), fields(meta, version)
    uid = json.load(open(out))["uid"]
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as b:
        json.dump(f, b)
    try:
        head = curl(["-X", "PATCH", "-H", "Content-Type: application/json", "--data-binary", "@" + b.name,
                     "https://api.sketchfab.com/v3/models/" + uid], tok)
    finally:
        os.unlink(b.name)
    code = re.search(r"HTTP (\d+)", head)
    if not code or code.group(1) not in ("200", "204"):
        sys.exit("update failed: " + head[-800:])
    print("updated", "https://sketchfab.com/models/%s/edit" % uid)

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--update"] and len(a) == 4:
        update(a[1], json.load(open(a[2])), a[3])
    elif len(a) == 4:
        upload(a[0], json.load(open(a[1])), a[2], a[3])
    else:
        sys.exit(__doc__)
