"""Section headers, capabilities panel, comms channels and footer."""
from .theme import *

W = 880

SECTIONS = [
    ("about", "01", "ABOUT", "cat about.txt"),
    ("projects", "02", "PROJECT DIRECTORY", "ls -l /missions"),
    ("capabilities", "03", "SYSTEM CAPABILITIES", "systemctl list-units --type=skills"),
    ("telemetry", "04", "CONTRIBUTION TELEMETRY", "tail -f /var/log/contributions"),
    ("devlog", "05", "DEVELOPMENT LOG", "git log --public --recent"),
    ("comms", "06", "COMMS CHANNEL", "open /channels"),
]


def header(num, label, cmd):
    body = f"""
<rect width="{W}" height="48" rx="8" fill="{PANEL}"/>
<rect x="0.5" y="0.5" width="{W-1}" height="47" rx="7.5" fill="none" stroke="{LINE}"/>
<rect x="0" y="10" width="3" height="28" fill="{CYAN}"/>
<text class="m" x="22" y="30" font-size="13" fill="{MUTED}">{num}</text>
<text class="m" x="52" y="31" font-size="19" font-weight="700" fill="{TEXT}" letter-spacing="2">{esc(label)}</text>
<text class="m" x="{W-20}" y="30" font-size="13" text-anchor="end"><tspan fill="{EMERALD}">$ </tspan><tspan fill="{MUTED}">{esc(cmd)}</tspan></text>
"""
    return svg(W, 48, body, f"Section {num}: {label}", f"Terminal title bar for the {label} section, showing the command {cmd}.")


GLYPH = {  # 16x16 line glyphs, stroke only
    "LNG": '<path d="M5.5,4 L1.5,8 L5.5,12 M10.5,4 L14.5,8 L10.5,12 M9.2,2.5 L6.8,13.5"/>',
    "APP": '<rect x="1.5" y="2.5" width="13" height="11" rx="1.5"/><path d="M1.5,6 H14.5"/>',
    "DAT": '<ellipse cx="8" cy="4" rx="5.5" ry="2"/><path d="M2.5,4 V12 C2.5,13.2 5,14 8,14 S13.5,13.2 13.5,12 V4 M2.5,8 C2.5,9.2 5,10 8,10 S13.5,9.2 13.5,8"/>',
    "INT": '<circle cx="3" cy="4" r="1.6"/><circle cx="3" cy="12" r="1.6"/><circle cx="8" cy="8" r="1.6"/><circle cx="13" cy="8" r="1.6"/><path d="M4.4,4.7 L6.7,7.2 M4.4,11.3 L6.7,8.8 M9.6,8 H11.4"/>',
    "DEV": '<rect x="1.5" y="2.5" width="13" height="11" rx="1.5"/><path d="M4.5,6 L7,8 L4.5,10 M8.5,10.5 H11.5"/>',
}


def capabilities(cfg):
    x0, pad, row_gap = 250, 20, 14
    rows, y = [], 20
    for gi, g in enumerate(cfg["groups"]):
        # lay out chips with wrapping
        x, line, lines = x0, 0, [[]]
        for it in g["items"]:
            w = text_w(it["n"], 14) + 26
            if x + w > W - pad and lines[-1]:
                lines.append([]); x = x0
            lines[-1].append((x, w, it["n"])); x += w + 8
        h = len(lines) * 36 - 6
        cy = y + h / 2
        o = [f'<g transform="translate(24,{cy-8:.0f})" fill="none" stroke="{CYAN}" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round">{GLYPH[g["code"]]}</g>',
             f'<text class="m" x="50" y="{cy+4.5:.1f}" font-size="12.5" font-weight="700" fill="{TEXT}" letter-spacing="1">{esc(g["key"])}</text>']
        for li, ln in enumerate(lines):
            for (cx, w, n) in ln:
                ty = y + li * 36
                o.append(f'<rect x="{cx:.0f}" y="{ty}" width="{w:.0f}" height="30" rx="4" fill="{PANEL_HI}" stroke="{EMERALD if gi % 2 else CYAN}" stroke-opacity="0.35"/>')
                o.append(f'<text class="m" x="{cx+13:.0f}" y="{ty+20}" font-size="14" fill="{TEXT}">{esc(n)}</text>')
        rows.append("\n".join(o))
        y += h + row_gap
        if gi < len(cfg["groups"]) - 1:
            rows.append(f'<line x1="24" y1="{y-row_gap/2:.0f}" x2="{W-24}" y2="{y-row_gap/2:.0f}" stroke="{LINE}"/>')
    H = y - row_gap + 20
    body = f'<rect width="{W}" height="{H:.0f}" rx="8" fill="{BG}"/><rect x="0.5" y="0.5" width="{W-1}" height="{H-1:.0f}" rx="7.5" fill="none" stroke="{LINE}"/>' + "\n".join(rows)
    summary = "; ".join(f'{g["key"]}: ' + ", ".join(i["n"] for i in g["items"]) for g in cfg["groups"])
    return svg(W, int(H), body, "System capabilities", "Technologies grouped by category. " + summary)


def comms(ch):
    body = f"""
<rect width="{W}" height="64" rx="8" fill="{PANEL}"/>
<rect x="0.5" y="0.5" width="{W-1}" height="63" rx="7.5" fill="none" stroke="{CYAN}" stroke-opacity="0.4"/>
<circle cx="30" cy="32" r="4" fill="{EMERALD}"/>
<text class="m" x="48" y="38" font-size="13" fill="{MUTED}" letter-spacing="1">CH-{esc(ch['key'])}</text>
<text class="m" x="{48+text_w('CH-'+ch['key'],13)+34:.0f}" y="38" font-size="17" fill="{TEXT}">{esc(ch['label'])}</text>
<text class="m" x="{W-24}" y="38" font-size="13" fill="{EMERALD}" text-anchor="end" letter-spacing="1">OPEN CHANNEL &gt;</text>
"""
    return svg(W, 64, body, f"Comms channel: {ch['key'].title()}", f"Link to {ch['label']}.")


def footer():
    body = f"""
<line x1="0" y1="0.5" x2="{W}" y2="0.5" stroke="{LINE}"/>
<text class="m" x="{W/2}" y="34" font-size="12" fill="{MUTED}" text-anchor="middle" letter-spacing="2">END OF TRANSMISSION // subuthetitan@mission-control:~$</text>
"""
    return svg(W, 48, body, "End of transmission", "Closing terminal line of the profile.")
