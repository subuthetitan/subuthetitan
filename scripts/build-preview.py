#!/usr/bin/env python3
"""Render README.md into preview/index.html, approximating GitHub's profile layout.

Local-only helper (needs `pip install markdown`). Not used by CI.
The page has dark/light and desktop/mobile toggles, and resolves assets relative
to the repository root exactly as the profile README does.
"""
from pathlib import Path
import markdown

ROOT = Path(__file__).resolve().parent.parent
body = markdown.markdown((ROOT / "README.md").read_text(encoding="utf-8"), extensions=["tables", "fenced_code"])

PAGE = """<!doctype html>
<html lang="en" data-theme="dark"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Mission Terminal preview</title>
<base href="../">
<style>
:root{--bg:#0d1117;--fg:#e6edf3;--mut:#8b949e;--bd:#30363d;--code:#151b23;--link:#4493f8;--bar:#161b22}
[data-theme=light]{--bg:#fff;--fg:#1f2328;--mut:#59636e;--bd:#d1d9e0;--code:#f6f8fa;--link:#0969da;--bar:#f6f8fa}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.5 -apple-system,"Segoe UI",Helvetica,Arial,sans-serif}
#bar{position:sticky;top:0;z-index:5;display:flex;gap:8px;flex-wrap:wrap;align-items:center;padding:8px 14px;background:var(--bar);border-bottom:1px solid var(--bd);font-size:13px}
#bar b{margin-right:8px}
#bar button{background:transparent;color:var(--fg);border:1px solid var(--bd);border-radius:6px;padding:4px 10px;cursor:pointer}
#bar button.on{background:var(--link);border-color:var(--link);color:#fff}
#wrap{margin:24px auto;width:var(--w,830px);max-width:100%;border:1px solid var(--bd);border-radius:6px;padding:24px 32px}
[data-w=mobile] #wrap{--w:390px;padding:16px}
[data-w=narrow] #wrap{--w:700px}
.md img{max-width:100%}
.md a{color:var(--link)}
.md p{margin:0 0 16px}
.md pre{background:var(--code);border-radius:6px;padding:16px;overflow:auto;font:85% ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;line-height:1.45;margin:0 0 16px}
.md code{background:color-mix(in srgb,var(--mut) 20%,transparent);border-radius:6px;padding:.2em .4em;font:85% ui-monospace,Consolas,monospace}
.md pre code{background:none;padding:0}
.md table{border-collapse:collapse;display:block;overflow:auto;margin:0 0 16px}
.md th,.md td{padding:6px 13px;border:1px solid var(--bd);font-size:90%}
.md tr:nth-child(2n){background:var(--code)}
.md sub{color:var(--mut)}
</style></head><body data-w="desktop">
<div id="bar"><b>Mission Terminal preview</b>
<button data-t="dark" class="on">Dark</button><button data-t="light">Light</button>
<button data-w="desktop" class="on">Desktop</button><button data-w="narrow">Narrow</button><button data-w="mobile">Mobile</button></div>
<div id="wrap"><div class="md">__BODY__</div></div>
<script>
const q=new URLSearchParams(location.search);
function set(k,v){ if(k==='t')document.documentElement.dataset.theme=v; else document.body.dataset.w=v;
 document.querySelectorAll('#bar button[data-'+k+']').forEach(b=>b.classList.toggle('on',b.dataset[k]===v)); }
document.querySelectorAll('#bar button').forEach(b=>b.onclick=()=>set(b.dataset.t?'t':'w',b.dataset.t||b.dataset.w));
if(q.get('t'))set('t',q.get('t')); if(q.get('w'))set('w',q.get('w'));
</script></body></html>"""

out = ROOT / "preview" / "index.html"
out.parent.mkdir(exist_ok=True)
out.write_text(PAGE.replace("__BODY__", body), encoding="utf-8", newline="\n")
print("wrote", out)
