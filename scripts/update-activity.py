#!/usr/bin/env python3
"""Refresh the DEVELOPMENT LOG block in README.md from public pull request activity.

Only public data is requested (search qualifier is:public). The profile repo and
bot-authored items are excluded. On any API failure the README is left unchanged.
Dates are absolute (YYYY-MM-DD), never relative, so unchanged activity is a no-op.
"""
import re, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from mt import ghapi  # noqa: E402

OWNER, MAX_ROWS, WINDOW_DAYS = "subuthetitan", 5, 180


def clean(title):
    t = re.sub(r"\s+", " ", title).strip().replace("|", "/").replace(chr(0x2014), ",").replace(chr(0x2013), "-")
    t = re.sub(r"([\\`*_<>\[\]])", r"\\\1", t)
    return t if len(t) <= 70 else t[:70].rsplit(" ", 1)[0].rstrip(",:;") + " ..."


def collect():
    q = f"author:{OWNER} type:pr is:public -repo:{OWNER}/{OWNER}"
    res = ghapi.request("/search/issues?q=" + q.replace(" ", "+").replace(":", "%3A") + "&sort=updated&order=desc&per_page=50")
    cutoff = datetime.now(timezone.utc) - timedelta(days=WINDOW_DAYS)
    groups = {}
    for it in res["items"]:
        user = it.get("user") or {}
        if user.get("type") == "Bot" or user.get("login", "").endswith("[bot]"):
            continue
        merged = (it.get("pull_request") or {}).get("merged_at")
        state = "MERGED" if merged else ("OPEN" if it["state"] == "open" else "CLOSED")
        when = merged or it.get("closed_at") or it["created_at"]
        if datetime.fromisoformat(when.replace("Z", "+00:00")) < cutoff:
            continue
        repo = it["repository_url"].split("/repos/")[1]
        g = groups.setdefault(repo, {"repo": repo, "n": 0, "when": when, "state": state, "title": it["title"], "url": it["html_url"]})
        g["n"] += 1
        if when > g["when"]:
            g.update(when=when, state=state, title=it["title"], url=it["html_url"])
    return sorted(groups.values(), key=lambda g: (g["when"], g["repo"]), reverse=True)[:MAX_ROWS]


def render(rows):
    if not rows:
        return "<sub>No public pull request activity in the last 180 days.</sub>"
    out = ["| DATE | PROJECT | LATEST PULL REQUEST |", "|:--|:--|:--|"]
    for g in rows:
        more = f" (+{g['n']-1} more)" if g["n"] > 1 else ""
        out.append(f"| `{g['when'][:10].replace('-', chr(0x2011))}`<br>`{g['state']}` | [{g['repo']}](https://github.com/{g['repo']}) | [{clean(g['title'])}]({g['url']}){more} |")
    out.append("")
    out.append("<sub>Public pull requests only, grouped by project. Private repositories and automated commits are excluded.</sub>")
    return "\n".join(out)


def main():
    try:
        block = render(collect())
    except (ghapi.ApiError, KeyError, ValueError) as e:
        print(f"WARNING: activity fetch failed ({e}); README left unchanged.")
        return 0
    p = ROOT / "README.md"
    t = p.read_text(encoding="utf-8")
    new = re.sub(r"(<!-- DEVLOG:START -->).*?(<!-- DEVLOG:END -->)", lambda m: f"{m.group(1)}\n{block}\n{m.group(2)}", t, flags=re.S)
    if new != t:
        p.write_text(new, encoding="utf-8", newline="\n")
        print("updated DEVLOG block")
    return 0


if __name__ == "__main__":
    sys.exit(main())
