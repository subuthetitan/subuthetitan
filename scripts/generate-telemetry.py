#!/usr/bin/env python3
"""Fetch public GitHub data and render the telemetry SVGs.

  python scripts/generate-telemetry.py              fetch + render
  python scripts/generate-telemetry.py --from-cache render from data/telemetry.json only

Every figure comes from the GitHub API. If the API fails for any reason the
existing assets are left untouched (exit 0) so a bad run never degrades the
profile. No timestamps are written, so unchanged data yields identical bytes.
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from mt.theme import *  # noqa: E402,F401,F403
from mt import ghapi  # noqa: E402

OWNER = "subuthetitan"
CACHE = ROOT / "data" / "telemetry.json"
W = 880
Q = """query($login:String!){user(login:$login){
 repositories(privacy:PUBLIC, ownerAffiliations:OWNER, isFork:false){totalCount}
 contributionsCollection{totalCommitContributions totalPullRequestContributions
  contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""


def fetch():
    u = ghapi.graphql(Q, {"login": OWNER})["user"]
    cc = u["contributionsCollection"]
    days = [(d["date"], d["contributionCount"]) for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    repos = ghapi.request(f"/users/{OWNER}/repos?type=owner&per_page=100")
    langs = {}
    for r in repos:
        if r["fork"] or r["name"] == OWNER:  # the profile repo holds generated assets, not projects
            continue
        for k, v in ghapi.request(f"/repos/{OWNER}/{r['name']}/languages").items():
            langs[k] = langs.get(k, 0) + v
    return {
        "calendar": days,
        "contributions": cc["contributionCalendar"]["totalContributions"],
        "commits": cc["totalCommitContributions"],
        "pull_requests": cc["totalPullRequestContributions"],
        "public_repos": sum(1 for r in repos if not r["fork"] and r["name"] != OWNER),
        "languages": dict(sorted(langs.items())),
    }


# ---------------------------------------------------------------- rendering
LEVELS = ["#14222d", "#12353d", "#1b6a73", "#36b9c4", EMERALD]


def levels(counts):
    nz = sorted(c for c in counts if c > 0)
    if not nz:
        return lambda c: 0
    q = [nz[min(len(nz) - 1, int(len(nz) * f))] for f in (0.25, 0.5, 0.75)]
    return lambda c: 0 if c == 0 else 1 if c <= q[0] else 2 if c <= q[1] else 3 if c <= q[2] else 4


def heatmap(d, animated):
    days = d["calendar"]
    lv = levels([c for _, c in days])
    weeks = [days[i:i + 7] for i in range(0, len(days), 7)]
    x0, y0, step, cell = 46, 64, 15.4, 12
    gw, gh = len(weeks) * step, 7 * step
    o = [f'<rect width="{W}" height="214" rx="8" fill="{BG}"/><rect x="0.5" y="0.5" width="{W-1}" height="213" rx="7.5" fill="none" stroke="{LINE}"/>',
         f'<text class="m" x="24" y="30" font-size="12" fill="{MUTED}" letter-spacing="1">CONTRIBUTION GRID // LAST 12 MONTHS</text>',
         f'<text class="m" x="{W-24}" y="30" font-size="12" fill="{EMERALD}" text-anchor="end" letter-spacing="1">{d["contributions"]} SIGNALS LOGGED</text>']
    for i, lab in ((1, "MON"), (3, "WED"), (5, "FRI")):
        o.append(f'<text class="m" x="24" y="{y0+i*step+10:.0f}" font-size="9" fill="{MUTED}">{lab}</text>')
    last_month, last_active = None, None
    for wi, wk in enumerate(weeks):
        x = x0 + wi * step
        m = wk[0][0][5:7]
        if m != last_month and wi < len(weeks) - 2:
            o.append(f'<text class="m" x="{x:.0f}" y="{y0-10}" font-size="9" fill="{MUTED}">{MONTHS[int(m)-1]}</text>')
            last_month = m
        for di, (date, c) in enumerate(wk):
            y = y0 + di * step
            o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="2" fill="{LEVELS[lv(c)]}"/>')
            if c > 0:
                last_active = (x, y)
    if animated:
        o.append(f'<g clip-path="url(#gc)"><g class="scan"><rect x="-70" y="{y0-4}" width="70" height="{gh+4}" fill="url(#sg)"/>'
                 f'<rect x="-1.5" y="{y0-4}" width="1.5" height="{gh+4}" fill="{CYAN}" fill-opacity=".8"/></g></g>')
    if last_active:
        x, y = last_active
        o.append(f'<rect class="lp" x="{x-2:.1f}" y="{y-2:.1f}" width="{cell+4}" height="{cell+4}" rx="3" fill="none" stroke="{EMERALD}"/>')
    # legend
    ly = y0 + gh + 18
    o.append(f'<text class="m" x="{x0}" y="{ly+9}" font-size="9" fill="{MUTED}">PUBLIC PROFILE CALENDAR. LEVELS ARE QUARTILES OF ACTIVE DAYS.</text>')
    lx = W - 24 - 5 * 16 - 60
    o.append(f'<text class="m" x="{lx}" y="{ly+9}" font-size="9" fill="{MUTED}" text-anchor="end">LOW</text>')
    for i in range(5):
        o.append(f'<rect x="{lx+8+i*16}" y="{ly}" width="12" height="12" rx="2" fill="{LEVELS[i]}"/>')
    o.append(f'<text class="m" x="{lx+8+5*16+4}" y="{ly+9}" font-size="9" fill="{MUTED}">HIGH</text>')
    css = ".lp{opacity:.9}"
    if animated:
        css += f"""
.scan{{animation:scan 9s linear infinite}}
@keyframes scan{{from{{transform:translateX({x0}px)}}to{{transform:translateX({x0+gw+70:.0f}px)}}}}
.lp{{animation:lp 2.4s ease-in-out infinite}}
@keyframes lp{{0%,100%{{opacity:.95}}50%{{opacity:.25}}}}
{REDUCED_MOTION}"""
    defs = (f'<clipPath id="gc"><rect x="{x0}" y="{y0-4}" width="{gw:.0f}" height="{gh+4:.0f}"/></clipPath>'
            f'<linearGradient id="sg" x1="0" x2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity="0"/><stop offset="1" stop-color="{CYAN}" stop-opacity=".22"/></linearGradient>')
    active = sum(1 for _, c in days if c)
    return svg(W, 214, "\n".join(o), "Contribution grid",
               f"Contribution heatmap for the last 12 months from the public profile calendar: {d['contributions']} contributions across {active} active days.",
               css, defs)


MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]


def stats(d):
    active = sum(1 for _, c in d["calendar"] if c)
    tiles = [("PUBLIC REPOSITORIES", d["public_repos"], "owned, non-fork"),
             ("CONTRIBUTIONS", d["contributions"], "last 12 months"),
             ("COMMITS", d["commits"], "last 12 months"),
             ("PULL REQUESTS", d["pull_requests"], "last 12 months"),
             ("ACTIVE DAYS", active, "last 12 months")]
    tw, gap, o = (W - 4 * 12) / 5, 12, []
    for i, (lab, val, sub) in enumerate(tiles):
        x = i * (tw + gap)
        c = CYAN if i % 2 == 0 else EMERALD
        o.append(f'<rect x="{x:.0f}" y="0" width="{tw:.0f}" height="96" rx="8" fill="{PANEL}" stroke="{LINE}"/>'
                 f'<rect x="{x:.0f}" y="14" width="3" height="68" fill="{c}"/>'
                 f'<text class="m" x="{x+20:.0f}" y="28" font-size="10" fill="{MUTED}" letter-spacing="1">{lab}</text>'
                 f'<text class="m" x="{x+20:.0f}" y="64" font-size="34" font-weight="700" fill="{TEXT}">{val}</text>'
                 f'<text class="m" x="{x+20:.0f}" y="84" font-size="10" fill="{c}">{sub}</text>')
    desc = "; ".join(f"{l.title()}: {v} ({s})" for l, v, s in tiles)
    return svg(W, 96, "\n".join(o), "Public activity statistics", "Public GitHub statistics. " + desc)


def languages(d):
    langs = sorted(d["languages"].items(), key=lambda kv: (-kv[1], kv[0]))
    total = sum(v for _, v in langs) or 1
    top, rest = langs[:5], sum(v for _, v in langs[5:])
    if rest:
        top.append(("Other", rest))
    cols = [CYAN, EMERALD, "#2FA3AE", "#5FB8D0", "#809CAE", "#3A5566"]
    o = [f'<rect width="{W}" height="112" rx="8" fill="{BG}"/><rect x="0.5" y="0.5" width="{W-1}" height="111" rx="7.5" fill="none" stroke="{LINE}"/>',
         f'<text class="m" x="24" y="30" font-size="12" fill="{MUTED}" letter-spacing="1">LANGUAGE DISTRIBUTION // SOURCE BYTES IN OWNED PUBLIC REPOSITORIES</text>']
    x, bw, parts = 24, W - 48, []
    for i, (n, v) in enumerate(top):
        w = max(2, bw * v / total)
        o.append(f'<rect x="{x:.1f}" y="46" width="{w-2:.1f}" height="12" rx="2" fill="{cols[i]}"/>')
        x += w
    lx = 24
    for i, (n, v) in enumerate(top):
        pct = f"{100*v/total:.1f}%"
        o.append(f'<rect x="{lx}" y="78" width="10" height="10" rx="2" fill="{cols[i]}"/>'
                 f'<text class="m" x="{lx+16}" y="87" font-size="12" fill="{TEXT}">{esc(n)} <tspan fill="{MUTED}">{pct}</tspan></text>')
        lx += 16 + text_w(f"{n} {pct}", 12) + 22
        parts.append(f"{n} {pct}")
    return svg(W, 112, "\n".join(o), "Language distribution",
               "Share of source bytes across owned public repositories, as measured by GitHub linguist: " + ", ".join(parts) + ".")


def render(d):
    out = {"assets/telemetry/stats.svg": stats(d),
           "assets/telemetry/heatmap.svg": heatmap(d, True),
           "assets/telemetry/heatmap-static.svg": heatmap(d, False),
           "assets/telemetry/languages.svg": languages(d)}
    for rel, content in out.items():
        p = ROOT / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        if not p.exists() or p.read_text(encoding="utf-8") != content:
            p.write_text(content, encoding="utf-8", newline="\n")
            print("wrote", rel)


def main():
    if "--from-cache" in sys.argv:
        d = json.loads(CACHE.read_text(encoding="utf-8"))
    else:
        try:
            d = fetch()
        except (ghapi.ApiError, KeyError, TypeError) as e:
            print(f"WARNING: telemetry fetch failed ({e}); keeping existing assets.")
            return 0
        CACHE.parent.mkdir(exist_ok=True)
        text = json.dumps(d, indent=1, sort_keys=True) + "\n"
        if not CACHE.exists() or CACHE.read_text(encoding="utf-8") != text:
            CACHE.write_text(text, encoding="utf-8", newline="\n")
    render(d)
    return 0


if __name__ == "__main__":
    sys.exit(main())
