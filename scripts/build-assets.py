#!/usr/bin/env python3
"""Build every static asset (hero, section headers, project cards, capabilities,
comms) from config/*.json and refresh the generated blocks inside README.md.

Usage: python scripts/build-assets.py
Deterministic and offline. Re-running with unchanged config changes no bytes.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from mt import hero, sections, projects  # noqa: E402


def write(rel, content):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists() or p.read_text(encoding="utf-8") != content:
        p.write_text(content, encoding="utf-8", newline="\n")
        print("wrote", rel)


def replace_block(text, name, new):
    pat = re.compile(rf"(<!-- {name}:START -->).*?(<!-- {name}:END -->)", re.S)
    if not pat.search(text):
        raise SystemExit(f"README is missing markers for {name}")
    return pat.sub(lambda m: f"{m.group(1)}\n{new}\n{m.group(2)}", text)


def main():
    cfg = lambda n: json.loads((ROOT / "config" / n).read_text(encoding="utf-8"))
    P, C, M = cfg("projects.json"), cfg("capabilities.json"), cfg("comms.json")

    write("assets/hero/banner.svg", hero.build(True))
    write("assets/hero/banner-static.svg", hero.build(False))
    for key, num, label, cmd in sections.SECTIONS:
        write(f"assets/sections/{key}.svg", sections.header(num, label, cmd))
    write("assets/sections/footer.svg", sections.footer())
    write("assets/icons/capabilities.svg", sections.capabilities(C))

    blocks = []
    for p in P["projects"]:
        url = f"https://github.com/{p['repo']}"
        write(f"assets/projects/{p['id']}.svg", (projects.featured if p["tier"] == "featured" else projects.archive)(p))
        alt = f"{p['name']}, {p['mission']}: {p['description']} Stack: {', '.join(p['stack'])}."
        line = f'<a href="{url}"><img src="assets/projects/{p["id"]}.svg" alt="{alt}" width="100%"></a>'
        extra = f'<sub>source: <a href="{url}">{p["repo"]}</a>'
        if p.get("demo"):
            extra += f' | demo: <a href="{p["demo"]}">live</a>'
        if p.get("team"):
            extra += f" | {p['team']}"
        blocks.append(f"{line}\n<br>\n{extra}</sub>\n")
    comms = []
    for ch in M["channels"]:
        write(f"assets/icons/comm-{ch['key'].lower()}.svg", sections.comms(ch))
        comms.append(f'<a href="{ch["url"]}"><img src="assets/icons/comm-{ch["key"].lower()}.svg" alt="{ch["label"]}" width="100%"></a>')

    readme = ROOT / "README.md"
    t = readme.read_text(encoding="utf-8")
    t = replace_block(t, "PROJECTS", "\n".join(blocks))
    t = replace_block(t, "COMMS", "\n".join(comms))
    if t != readme.read_text(encoding="utf-8"):
        readme.write_text(t, encoding="utf-8", newline="\n")
        print("updated README.md")


if __name__ == "__main__":
    main()
