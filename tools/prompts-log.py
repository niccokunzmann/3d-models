# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""Write docs/prompts.md: every prompt the user gave Claude Code in this repository, oldest first.

Reads all session transcripts of this project (~/.claude/projects/<project>/*.jsonl), including
messages sent while Claude was working. API keys are redacted: every value in .secrets.env and
any 32-character hex string. Run by the UserPromptSubmit hook in .claude/settings.json and by
`make prompts`. Never fails the hook: errors go to stderr and it exits 0.
   python3 tools/prompts-log.py [< hook-input.json]"""
import glob, json, os, re, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
OUT = os.path.join(ROOT, "docs", "prompts.md")
SKIP = ("<", "This session is being continued", "[Request interrupted", "Caveat:")

def secrets():
    vals = []
    p = os.path.join(ROOT, ".secrets.env")
    if os.path.exists(p):
        for line in open(p):
            m = re.match(r"\s*[A-Za-z_][A-Za-z0-9_]*=['\"]?([^'\"\s]+)", line)
            if m and len(m.group(1)) >= 8:
                vals.append(m.group(1))
    return vals

def redact(s, vals):
    for v in vals:
        s = s.replace(v, "[API key, redacted]")
    return re.sub(r"\b[0-9a-fA-F]{32}\b", "[API key, redacted]", s)

def prompts(path):
    for line in open(path, errors="replace"):
        try:
            d = json.loads(line)
        except ValueError:
            continue
        t = d.get("timestamp", "")[:16].replace("T", " ")
        if d.get("type") == "attachment":
            a = d.get("attachment", {})
            if a.get("type") != "queued_command":                # only messages the user typed
                continue
            p = a.get("prompt")
            if isinstance(p, list):
                p = " ".join(x.get("text", "") for x in p if isinstance(x, dict))
            if isinstance(p, str) and p.strip():
                yield t, p.strip(), True
            continue
        if d.get("type") != "user" or d.get("isMeta") or d.get("isCompactSummary"):
            continue
        c = d.get("message", {}).get("content")
        if isinstance(c, list):
            c = "\n".join(x.get("text", "") for x in c if isinstance(x, dict) and x.get("type") == "text")
        if isinstance(c, str) and c.strip():
            yield t, c.strip(), False

def main():
    try:
        hook = json.load(sys.stdin) if not sys.stdin.isatty() else {}
    except ValueError:
        hook = {}
    tp = hook.get("transcript_path") if isinstance(hook, dict) else None
    slug = re.sub(r"[^A-Za-z0-9]", "-", ROOT)
    d = os.path.dirname(tp) if tp else os.path.expanduser("~/.claude/projects/" + slug)
    rows, seen = [], set()
    for f in sorted(glob.glob(os.path.join(d, "*.jsonl"))):
        for t, p, mid in prompts(f):
            if p.startswith(SKIP) or (t, p) in seen:
                continue
            seen.add((t, p)); rows.append((t, p, mid))
    if isinstance(hook, dict) and hook.get("prompt"):            # the prompt being submitted now
        from datetime import datetime, timezone
        t = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
        if not any(p == hook["prompt"].strip() for _, p, _ in rows[-3:]):
            rows.append((t, hook["prompt"].strip(), False))
    rows.sort(key=lambda r: r[0])
    vals = secrets()
    L = ["<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->", "<!-- SPDX-FileCopyrightText: 2026 Nicco Kunzmann -->", "",
         "# Prompts", "",
         "Everything the user asked Claude Code in this repository, oldest first (UTC), written by",
         "`tools/prompts-log.py` (hook on every prompt, or `make prompts`). *(while working)* marks a",
         "message sent while Claude was busy. API keys are redacted. Decisions: [decisions.md](decisions.md).", ""]
    day = None
    for t, p, mid in rows:
        if t[:10] != day:
            day = t[:10]; L += ["## " + day, ""]
        body = redact(p, vals).replace("\n", "\n  ")
        L.append("- %s%s: %s" % (t[11:], " *(while working)*" if mid else "", body))
    L.append("")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w").write("\n".join(L))

if __name__ == "__main__":
    try:
        main()
    except Exception as e:                                       # never block the user's prompt
        print("prompts-log: %s" % e, file=sys.stderr)
    sys.exit(0)
