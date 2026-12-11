"""Project cards (featured + archive) with a small domain illustration each."""
import math, random, textwrap
from .theme import *

W = 880
ACC = {"cyan": CYAN, "emerald": EMERALD}


def art_atc(ax, ay, c):
    cx, cy, r = ax + 70, ay + 80, 60
    o = [f'<circle cx="{cx}" cy="{cy}" r="{r*k:.0f}" fill="none" stroke="{c}" stroke-opacity="{.4 if k==1 else .15}"/>' for k in (1, .66, .33)]
    o.append(f'<path d="M{cx-r},{cy}H{cx+r}M{cx},{cy-r}V{cy+r}" stroke="{c}" stroke-opacity=".15"/>')
    for ang, rf in ((35, .6), (140, .45), (250, .75), (310, .3)):
        a = math.radians(ang)
        o.append(f'<circle cx="{cx+r*rf*math.sin(a):.1f}" cy="{cy-r*rf*math.cos(a):.1f}" r="2.6" fill="{c}"/>')
    o.append(f'<g class="sw" style="transform-origin:{cx}px {cy}px"><line x1="{cx}" y1="{cy}" x2="{cx}" y2="{cy-r}" stroke="{c}" stroke-width="1.5"/>'
             f'<path d="M{cx},{cy} L{cx-r*.7:.0f},{cy-r*.7:.0f} A{r},{r} 0 0 1 {cx},{cy-r} Z" fill="{c}" fill-opacity=".14"/></g>')
    # priority queue bars
    qx = ax + 150
    for i, (lab, w, col) in enumerate((("EMG", 70, AMBER), ("MED", 56, c), ("VIP", 42, c), ("REG", 28, MUTED))):
        y = ay + 38 + i * 24
        o.append(f'<text class="m" x="{qx}" y="{y+9}" font-size="10" fill="{MUTED}">{lab}</text>')
        o.append(f'<rect x="{qx+30}" y="{y}" width="{w}" height="11" rx="2" fill="{col}" fill-opacity=".75"/>')
    return "\n".join(o)


def art_reid(ax, ay, c):
    rnd = random.Random(7)
    pts = [(ax + 10 + rnd.random() * 215, ay + 18 + rnd.random() * 120) for _ in range(26)]
    q = (ax + 118, ay + 78)
    near = sorted(pts, key=lambda p: (p[0]-q[0])**2 + (p[1]-q[1])**2)[:3]
    o = [f'<circle cx="{x:.0f}" cy="{y:.0f}" r="2.4" fill="{MUTED}" fill-opacity=".55"/>' for x, y in pts if (x, y) not in near]
    for x, y in near:
        o.append(f'<line x1="{q[0]}" y1="{q[1]}" x2="{x:.0f}" y2="{y:.0f}" stroke="{c}" stroke-opacity=".6" stroke-dasharray="3 3"/>')
        o.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="3.6" fill="{c}"/>')
    o.append(f'<circle class="pu" cx="{q[0]}" cy="{q[1]}" r="9" fill="none" stroke="{CYAN}" stroke-width="1.4"/><circle cx="{q[0]}" cy="{q[1]}" r="3" fill="{CYAN}"/>')
    # 70 / 20 / 10 score blend, taken from app/matcher.py
    bx, by, bw = ax + 10, ay + 160, 215
    o.append(f'<rect x="{bx}" y="{by}" width="{bw*.7:.0f}" height="8" rx="2" fill="{c}" fill-opacity=".85"/>'
             f'<rect x="{bx+bw*.7+2:.0f}" y="{by}" width="{bw*.2-2:.0f}" height="8" rx="2" fill="{CYAN}" fill-opacity=".6"/>'
             f'<rect x="{bx+bw*.9+2:.0f}" y="{by}" width="{bw*.1-2:.0f}" height="8" rx="2" fill="{MUTED}" fill-opacity=".6"/>')
    o.append(f'<text class="m" x="{bx}" y="{by+22}" font-size="10" fill="{MUTED}">VISUAL 70 . BREED 20 . GEO 10</text>')
    return "\n".join(o)


def art_registry(ax, ay, c):
    o = []
    rnd = random.Random(3)
    for gx in range(14):
        for gy in range(9):
            x, y = ax + 14 + gx * 16 + (8 if gy % 2 else 0), ay + 16 + gy * 15
            dx, dy = (gx - 6.5) / 7, (gy - 4) / 4.6
            if dx*dx + dy*dy < 0.95 - 0.25 * rnd.random():
                o.append(f'<circle cx="{x}" cy="{y}" r="1.7" fill="{MUTED}" fill-opacity=".45"/>')
    pins = [(ax + 62, ay + 46), (ax + 128, ay + 76), (ax + 98, ay + 124), (ax + 176, ay + 54)]
    o.append(f'<path d="M{pins[0][0]},{pins[0][1]} L{pins[1][0]},{pins[1][1]} L{pins[2][0]},{pins[2][1]}" fill="none" stroke="{c}" stroke-opacity=".6" stroke-dasharray="4 4"/>')
    for i, (x, y) in enumerate(pins):
        o.append(f'<circle cx="{x}" cy="{y}" r="4.5" fill="{BG}" stroke="{c}" stroke-width="1.6"/><circle cx="{x}" cy="{y}" r="1.8" fill="{c}"/>')
    o.append(f'<text class="m" x="{ax+14}" y="{ay+170}" font-size="10" fill="{MUTED}">SRC A  !=  SRC B  :: BOTH SHOWN</text>')
    return "\n".join(o)


def art_schema(ax, ay, c, s=1.0):
    o = []
    boxes = [(0, 0), (34, 0), (68, 0), (17, 22), (51, 22)]
    for i, (x, y) in enumerate(boxes):
        o.append(f'<rect x="{ax+x*s:.0f}" y="{ay+y*s:.0f}" width="{26*s:.0f}" height="{16*s:.0f}" rx="2" fill="none" stroke="{c}" stroke-opacity=".7"/>')
    o.append(f'<path d="M{ax+26*s:.0f},{ay+8*s:.0f}H{ax+34*s:.0f}M{ax+60*s:.0f},{ay+8*s:.0f}H{ax+68*s:.0f}M{ax+30*s:.0f},{ay+16*s:.0f}V{ay+22*s:.0f}M{ax+64*s:.0f},{ay+16*s:.0f}V{ay+22*s:.0f}" stroke="{c}" stroke-opacity=".5"/>')
    return "\n".join(o)


def art_soc(ax, ay, c):
    nodes = [(ax+40, ay+50), (ax+105, ay+30), (ax+110, ay+95), (ax+175, ay+62), (ax+60, ay+130), (ax+170, ay+130)]
    edges = [(0, 1), (0, 2), (1, 3), (2, 3), (2, 4), (3, 5), (2, 5)]
    o = [f'<line x1="{nodes[a][0]}" y1="{nodes[a][1]}" x2="{nodes[b][0]}" y2="{nodes[b][1]}" stroke="{c}" stroke-opacity=".4"/>' for a, b in edges]
    for i, (x, y) in enumerate(nodes):
        hot = i == 3
        col = AMBER if hot else c
        if hot:
            o.append(f'<circle class="pu" cx="{x}" cy="{y}" r="9" fill="none" stroke="{AMBER}" stroke-width="1.4"/>')
        o.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{BG}" stroke="{col}" stroke-width="1.6"/><circle cx="{x}" cy="{y}" r="2" fill="{col}"/>')
    o.append(f'<text class="m" x="{ax+10}" y="{ay+164}" font-size="10" fill="{MUTED}">CASE GRAPH . CLAIMS CITE EVENT IDS</text>')
    o.append(f'<text class="m" x="{ax+10}" y="{ay+180}" font-size="10" fill="{c}">CONTAINMENT: DRY RUN</text>')
    return "\n".join(o)


def art_ignis(ax, ay, c):
    rnd = random.Random(11)
    o = []
    for r in range(6):
        for k in range(9):
            x, y = ax + 14 + k * 24, ay + 18 + r * 22
            gap = (r, k) in {(2, 5), (2, 6), (3, 5), (3, 6), (3, 7)}
            if gap:
                o.append(f'<rect x="{x}" y="{y}" width="18" height="15" rx="2" fill="none" stroke="{AMBER}" stroke-opacity=".8" stroke-dasharray="3 2"/>')
            else:
                o.append(f'<rect x="{x}" y="{y}" width="18" height="15" rx="2" fill="{c}" fill-opacity="{0.12 + 0.5 * rnd.random():.2f}"/>')
    o.append(f'<text class="m" x="{ax+10}" y="{ay+164}" font-size="10" fill="{MUTED}">COMPARABLE TESTS FOUND</text>')
    o.append(f'<text class="m" x="{ax+10}" y="{ay+180}" font-size="10" fill="{AMBER}">DASHED = NO EVIDENCE</text>')
    return "\n".join(o)


ART = {"atc": art_atc, "reid": art_reid, "registry": art_registry, "soc": art_soc, "ignis": art_ignis}

CSS = """
.sw{animation:spin 9s linear infinite}
.pu{transform-box:fill-box;transform-origin:center;animation:pu 3s ease-out infinite}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes pu{0%{opacity:.9;transform:scale(.6)}100%{opacity:0;transform:scale(2)}}
""" + REDUCED_MOTION


def chips(stack, x0, y0, maxx, c):
    o, x, y = [], x0, y0
    for s in stack:
        w = text_w(s, 13) + 22
        if x + w > maxx:
            x, y = x0, y + 30
        o.append(f'<rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="24" rx="3" fill="{PANEL_HI}" stroke="{c}" stroke-opacity=".4"/>'
                 f'<text class="m" x="{x+11:.0f}" y="{y+16.5}" font-size="13" fill="{TEXT}">{esc(s)}</text>')
        x += w + 8
    return "\n".join(o)


def featured(p):
    c, H = ACC[p["accent"]], 240
    lines = textwrap.wrap(p["description"], 60)[:4]
    desc = "".join(f'<text class="m" x="36" y="{122+i*20}" font-size="14" fill="{MUTED}">{esc(l)}</text>' for i, l in enumerate(lines))
    body = f"""
<rect width="{W}" height="{H}" rx="10" fill="{PANEL}"/>
<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="9.5" fill="none" stroke="{LINE}"/>
<rect x="0" y="16" width="4" height="{H-32}" fill="{c}"/>
<rect x="590" y="20" width="270" height="{H-40}" rx="6" fill="{BG}" stroke="{LINE}"/>
{corner_brackets(590, 20, 270, H-40, 8, c, .6, 1.2)}
<text class="m" x="36" y="38" font-size="12" fill="{c}" letter-spacing="1.5">{esc(p['mission'])}</text>
<text class="m" x="36" y="58" font-size="11" fill="{MUTED}" letter-spacing="1">{esc(p['domain'])}</text>
<text class="m" x="36" y="94" font-size="30" font-weight="700" fill="{TEXT}">{esc(p['name'])}</text>
{desc}
{chips(p['stack'], 36, 198, 570, c)}
{ART[p['art']](600, 24, c)}
"""
    return svg(W, H, body, f"{p['name']} ({p['mission']})",
               f"{p['name']}, mission {p['mission']}. {p['description']} Stack: {', '.join(p['stack'])}.", CSS)


def archive(p):
    c, H = ACC[p["accent"]], 84
    body = f"""
<rect width="{W}" height="{H}" rx="10" fill="{PANEL}"/>
<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="9.5" fill="none" stroke="{LINE}"/>
<rect x="0" y="14" width="4" height="{H-28}" fill="{c}"/>
<text class="m" x="36" y="30" font-size="12" fill="{c}" letter-spacing="1.5">{esc(p['mission'])}</text>
<text class="m" x="{36+text_w(p['mission'],12)+40:.0f}" y="30" font-size="11" fill="{MUTED}" letter-spacing="1">{esc(p['domain'])}</text>
<text class="m" x="36" y="58" font-size="20" font-weight="700" fill="{TEXT}">{esc(p['name'])}</text>
<text class="m" x="{36+text_w(p['name'],20)+24:.0f}" y="57" font-size="14" fill="{MUTED}">{esc(' . '.join(p['stack']))}</text>
<g transform="translate(748,26)">{art_schema(0, 0, c, 1.0)}</g>
"""
    return svg(W, H, body, f"{p['name']} ({p['mission']})", f"{p['name']}, mission {p['mission']}. {p['description']} Stack: {', '.join(p['stack'])}.", CSS)
