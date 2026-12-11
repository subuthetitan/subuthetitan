"""Shared palette, typography and SVG helpers."""
from xml.sax.saxutils import escape

BG = "#080E15"
PANEL = "#111B24"
PANEL_HI = "#16232E"
LINE = "#1F2F3B"
CYAN = "#4ED9E5"
EMERALD = "#44E5B4"
TEXT = "#E6F4FA"
MUTED = "#809CAE"
AMBER = "#E5B84E"  # used sparingly for warnings only

MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"
CHAR_W = 0.6  # approximate monospace advance, in em


def esc(s):
    return escape(str(s), {'"': "&quot;"})


def text_w(s, size):
    """Approximate rendered width of a monospace string."""
    return len(s) * size * CHAR_W


def svg(width, height, body, title, desc, css="", defs=""):
    """Wrap content in an accessible, self-contained SVG document."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="t d">\n'
        f"<title id=\"t\">{esc(title)}</title>\n<desc id=\"d\">{esc(desc)}</desc>\n"
        f"<style>\n.m{{font-family:{MONO}}}\n{css}\n</style>\n"
        f"<defs>{defs}</defs>\n{body}\n</svg>\n"
    )


REDUCED_MOTION = "@media (prefers-reduced-motion: reduce){*{animation:none !important}}"


def corner_brackets(x, y, w, h, size=10, color=CYAN, opacity=0.7, sw=1.5):
    """HUD corner brackets around a rectangle."""
    s = size
    d = (
        f"M{x},{y+s} V{y} H{x+s} "
        f"M{x+w-s},{y} H{x+w} V{y+s} "
        f"M{x+w},{y+h-s} V{y+h} H{x+w-s} "
        f"M{x+s},{y+h} H{x} V{y+h-s}"
    )
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-opacity="{opacity}" stroke-width="{sw}"/>'
