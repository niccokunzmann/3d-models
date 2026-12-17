# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""Save the settings of Cura's last slice (from cura.log) as JSON for tools/cura-slice.py.
   python3 tools/cura-settings-from-log.py [cura.log] out.json
Default log: ~/.var/app/com.ultimaker.cura/data/cura/<version>/cura.log (newest)."""

import re, sys, shlex, json
import glob, os
if len(sys.argv) == 2:
    logs = sorted(glob.glob(os.path.expanduser("~/.var/app/com.ultimaker.cura/data/cura/*/cura.log")), key=os.path.getmtime)
    sys.argv[1:] = [logs[-1], sys.argv[1]]
log = open(sys.argv[1], encoding="utf-8", errors="replace").read().split("\n")
start = max(i for i, l in enumerate(log) if "All settings:" in l)
pref = re.compile(r"^\d{4}-\d\d-\d\d [\d:,]+ - \w+ - \[EngineOutputThread\] UM.Backend.Backend._backendLog \[\d+\]: \[Backend\] ?")
parts = [log[start].split("All settings:", 1)[1]]
for l in log[start + 1:]:
    m = pref.match(l)
    if not m:
        break
    rest = l[m.end():]
    if rest.startswith("[20") :      # next engine log message
        break
    parts.append(rest)
text = "\n".join(parts)
toks = shlex.split(text, posix=True)
glob, ext, cur = {}, {}, None
i = 0
while i < len(toks):
    t = toks[i]
    if t == "-s":
        k, v = toks[i + 1].split("=", 1)
        (glob if cur is None else ext.setdefault(cur, {}))[k] = v
        i += 2; continue
    if re.fullmatch(r"-e\d+", t):
        cur = int(t[2:])
    i += 1
json.dump({"global": glob, "extruders": ext}, open(sys.argv[2], "w"), indent=1, sort_keys=True)
print("global", len(glob), "extruders", {k: len(v) for k, v in ext.items()}, "tail:", toks[-6:])
