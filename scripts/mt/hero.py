"""Hero banner: terminal window + aviation radar. Pure CSS animation, no JS."""
import math
from .theme import *

W, H = 1000, 420
CX, CY, R = 800, 232, 124
SWEEP_S = 8  # seconds per radar revolution

TAGS = [["APPLIED AI", "CYBERSECURITY", "AVIATION"], ["INTELLIGENT SYSTEMS", "PRODUCT ENGINEERING"]]
BLIPS = [(38, 0.55), (112, 0.78), (203, 0.42), (287, 0.66), (333, 0.3)]


def pt(angle_deg, r):
    a = math.radians(angle_deg)
    return CX + r * math.sin(a), CY - r * math.cos(a)


def radar():
    o = []
    # range rings
    for k in (1, 0.75, 0.5, 0.25):
        o.append(f'<circle cx="{CX}" cy="{CY}" r="{R*k:.1f}" fill="none" stroke="{CYAN}" '
                 f'stroke-opacity="{0.38 if k == 1 else 0.16}" stroke-width="1"/>')
    # crosshair
    o.append(f'<path d="M{CX-R},{CY}H{CX+R}M{CX},{CY-R}V{CY+R}" stroke="{CYAN}" stroke-opacity="0.16"/>')
    # bearing ticks
    for deg in range(0, 360, 10):
        major = deg % 30 == 0
        x1, y1 = pt(deg, R)
        x2, y2 = pt(deg, R + (9 if major else 5))
        o.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{CYAN}" '
                 f'stroke-opacity="{0.7 if major else 0.35}"/>')
    # bearing labels
    lab = f'class="m" font-size="11" fill="{MUTED}"'
    o.append(f'<text {lab} x="{CX}" y="{CY-R-15}" text-anchor="middle">000</text>')
    o.append(f'<text {lab} x="{CX+R+15}" y="{CY+4}">090</text>')
    o.append(f'<text {lab} x="{CX}" y="{CY+R+24}" text-anchor="middle">180</text>')
    o.append(f'<text {lab} x="{CX-R-15}" y="{CY+4}" text-anchor="end">270</text>')
    # periodic signal pulse from the centre
    o.append(f'<circle class="ring" cx="{CX}" cy="{CY}" r="{R}" fill="none" stroke="{EMERALD}" stroke-width="1.2"/>')
    # blips: each flares as the sweep passes its bearing
    for i, (ang, rf) in enumerate(BLIPS):
        x, y = pt(ang, R * rf)
        delay = ang / 360 * SWEEP_S
        o.append(f'<g style="--d:{delay:.2f}s"><circle class="halo" cx="{x:.1f}" cy="{y:.1f}" r="9" fill="none" '
                 f'stroke="{EMERALD}" stroke-width="1"/><circle class="blip" cx="{x:.1f}" cy="{y:.1f}" r="2.8" fill="{EMERALD}"/></g>')
    # sweep wedge
    sx, sy = pt(-52, R)
    ex, ey = pt(0, R)
    o.append(
        f'<g class="sweep"><path d="M{CX},{CY} L{sx:.1f},{sy:.1f} A{R},{R} 0 0 1 {ex:.1f},{ey:.1f} Z" fill="url(#sw)"/>'
        f'<line x1="{CX}" y1="{CY}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{CYAN}" stroke-opacity="0.95" stroke-width="1.5"/></g>'
    )
    o.append(f'<circle cx="{CX}" cy="{CY}" r="2.5" fill="{CYAN}"/>')
    return "\n".join(o)


def tags():
    o, y = [], 292
    for row in TAGS:
        x = 48
        for t in row:
            w = text_w(t, 13) + 26
            o.append(f'<rect x="{x}" y="{y}" width="{w:.0f}" height="26" rx="3" fill="{PANEL}" stroke="{CYAN}" stroke-opacity="0.35"/>')
            o.append(f'<text class="m" x="{x+13}" y="{y+17.5}" font-size="13" fill="{CYAN}" letter-spacing="0.5">{esc(t)}</text>')
            x += w + 10
        y += 36
    return "\n".join(o)


def build(animated=True):
    css = f"""
.p{{font-size:17px}}
.name{{font-size:72px;font-weight:700;letter-spacing:2px}}
.sweep{{transform-origin:{CX}px {CY}px}}
.ring{{transform-origin:{CX}px {CY}px;opacity:0;transform:scale(0)}}
.blip{{opacity:.85}}
.halo{{opacity:0;transform-box:fill-box;transform-origin:center}}
.cur{{opacity:1}}
.live{{transform-box:fill-box;transform-origin:center;opacity:0}}
"""
    if animated:
        css += f"""
@keyframes spin{{to{{transform:rotate(360deg)}}}}
@keyframes blink{{0%,55%{{opacity:1}}56%,100%{{opacity:0}}}}
@keyframes flare{{0%{{opacity:1}}55%{{opacity:.22}}100%{{opacity:.22}}}}
@keyframes echo{{0%{{opacity:.8;transform:scale(.3)}}30%{{opacity:0;transform:scale(2.6)}}100%{{opacity:0;transform:scale(2.6)}}}}
@keyframes sonar{{0%{{opacity:.35;transform:scale(0)}}100%{{opacity:0;transform:scale(1)}}}}
@keyframes live{{0%{{opacity:.7;transform:scale(1)}}100%{{opacity:0;transform:scale(3)}}}}
.sweep{{animation:spin {SWEEP_S}s linear infinite}}
.blip{{opacity:.22;animation:flare {SWEEP_S}s linear infinite;animation-delay:var(--d)}}
.halo{{animation:echo {SWEEP_S}s ease-out infinite;animation-delay:var(--d)}}
.ring{{animation:sonar 5s ease-out infinite;animation-delay:2s}}
.cur{{animation:blink 1.1s steps(1) infinite}}
.live{{animation:live 2.4s ease-out infinite}}
{REDUCED_MOTION}
"""
    r = lambda s: ""
    body = f"""
<rect width="{W}" height="{H}" rx="14" fill="{BG}"/>
<rect x="0" y="0" width="{W}" height="{H}" rx="14" fill="url(#grid)"/>
<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="13.5" fill="none" stroke="{LINE}"/>
<path d="M0.5,44 V14 A13.5,13.5 0 0 1 14,0.5 H{W-14} A13.5,13.5 0 0 1 {W-0.5},14 V44 Z" fill="{PANEL}"/>
<line x1="0" y1="44.5" x2="{W}" y2="44.5" stroke="{LINE}"/>
<circle cx="28" cy="22" r="5" fill="{MUTED}" fill-opacity="0.45"/><circle cx="48" cy="22" r="5" fill="{MUTED}" fill-opacity="0.45"/><circle cx="68" cy="22" r="5" fill="{MUTED}" fill-opacity="0.45"/>
<text class="m" x="96" y="27" font-size="14" fill="{MUTED}">subuthetitan@mission-control:~</text>
<circle cx="851" cy="22" r="4" fill="{EMERALD}"/><circle class="live" cx="851" cy="22" r="4" fill="none" stroke="{EMERALD}"/>
<text class="m" x="972" y="27" font-size="13" fill="{EMERALD}" text-anchor="end" letter-spacing="1">SYSTEM ONLINE</text>

<g {r(0)}><text class="m p" x="48" y="86"><tspan fill="{EMERALD}">subuthetitan@mission-control</tspan><tspan fill="{MUTED}">:~$</tspan><tspan fill="{TEXT}"> whoami</tspan></text></g>
<g {r(0.25)}><text class="m name" x="46" y="170" fill="{TEXT}">PRIYANKA</text>
<text class="m name" x="46" y="242" fill="{TEXT}">KAVIRAJ</text>
<rect x="48" y="254" width="64" height="3" fill="{CYAN}"/><rect x="118" y="254" width="22" height="3" fill="{EMERALD}"/></g>
<g {r(0.5)}><text class="m" x="48" y="280" font-size="14" fill="{MUTED}">COMPUTER SCIENCE &amp; ENGINEERING // UNDERGRADUATE</text></g>
<g {r(0.7)}>{tags()}</g>
<g {r(0.9)}><text class="m p" x="48" y="382"><tspan fill="{EMERALD}">subuthetitan@mission-control</tspan><tspan fill="{MUTED}">:~$ </tspan></text>
<rect class="cur" x="{48+text_w('subuthetitan@mission-control:~$ ',17)+2:.0f}" y="368" width="10" height="18" fill="{CYAN}"/></g>

<g {r(0.3)}>
{corner_brackets(656, 62, 288, 322)}
<text class="m" x="668" y="80" font-size="11" fill="{MUTED}" letter-spacing="1">RNG 40NM</text>
<text class="m" x="932" y="80" font-size="11" fill="{MUTED}" text-anchor="end" letter-spacing="1">SECTOR 07</text>
{radar()}
<text class="m" x="668" y="376" font-size="11" fill="{MUTED}" letter-spacing="1">SIG LOCKED</text>
<text class="m" x="932" y="376" font-size="11" fill="{EMERALD}" text-anchor="end" letter-spacing="1">LNK NOMINAL</text>
</g>
<g class="m" font-size="11" fill="{MUTED}" letter-spacing="1" opacity="0.8">
<text x="48" y="408">MODE BUILD // GRID 07-N</text>
<text x="952" y="408" text-anchor="end">APPLIED AI . SECURITY . AVIATION</text>
</g>
"""
    defs = f"""
<pattern id="grid" width="25" height="25" patternUnits="userSpaceOnUse"><path d="M25,0H0V25" fill="none" stroke="{CYAN}" stroke-opacity="0.055"/></pattern>
<linearGradient id="sw" gradientUnits="userSpaceOnUse" x1="{pt(-52, R)[0]:.1f}" y1="0" x2="{CX}" y2="0"><stop offset="0" stop-color="{CYAN}" stop-opacity="0"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0.42"/></linearGradient>
"""
    return svg(W, H, body,
               "Mission Terminal: Priyanka Kaviraj",
               "Terminal window showing the command whoami on subuthetitan@mission-control, followed by the name Priyanka Kaviraj, "
               "Computer Science and Engineering undergraduate, with interests in applied AI, cybersecurity, aviation, intelligent systems "
               "and product engineering. A radar display with a rotating sweep sits on the right. Status: system online.",
               css, defs)
