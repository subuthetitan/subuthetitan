#!/usr/bin/env python3
"""Offline QA: SVG well-formedness, README image/link targets, config sanity, banned copy.
Exit code 1 on any problem. Add --online to also HEAD-check external links."""
import json, re, sys, urllib.request
from pathlib import Path
from xml.dom import minidom

ROOT = Path(__file__).resolve().parent.parent
errs = []
for f in sorted((ROOT / "assets").rglob("*.svg")):
    try:
        minidom.parse(str(f))
        t = f.read_text(encoding="utf-8")
        if "<script" in t or "javascript:" in t or "onload=" in t or "<foreignObject" in t:
            errs.append(f"{f}: scripting or foreignObject present")
    except Exception as e:
        errs.append(f"{f}: invalid XML ({e})")

readme = (ROOT / "README.md").read_text(encoding="utf-8")
for m in re.finditer(r'(?:src|srcset|href)="([^"]+)"', readme):
    u = m.group(1)
    if not u.startswith(("http", "#", "mailto:")) and not (ROOT / u).exists():
        errs.append(f"README references missing file: {u}")
for m in re.finditer(r'<img (?![^>]*alt="[^"]+")', readme):
    errs.append("README image without alt text")

for f in [ROOT / "README.md", *ROOT.glob("config/*.json"), *ROOT.glob("scripts/**/*.py"), *ROOT.glob("assets/**/*.svg")]:
    t = f.read_text(encoding="utf-8")
    if chr(0x2014) in t:
        errs.append(f"{f.name}: contains an em dash")
    for bad in ("gsoc", "google summer of code", "internship", "seeking opportunit", "aspiring"):
        if bad in t.lower() and f.name != "validate.py":
            errs.append(f"{f.name}: banned phrase '{bad}'")

P = json.loads((ROOT / "config/projects.json").read_text(encoding="utf-8"))
for p in P["projects"]:
    if p.get("demo"):
        print("note: demo link set for", p["id"], "(must be verified)")

if "--online" in sys.argv:
    urls = set(re.findall(r'https://github\.com/[\w./-]+', readme))
    for u in sorted(urls):
        try:
            req = urllib.request.Request(u, method="HEAD", headers={"User-Agent": "mt-validate"})
            urllib.request.urlopen(req, timeout=20)
        except Exception as e:
            errs.append(f"link failed: {u} ({e})")

print("\n".join(errs) if errs else "validate: OK")
sys.exit(1 if errs else 0)
