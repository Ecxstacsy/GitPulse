"""Build a self-contained HTML report from the findings."""
from collections import Counter
from html import escape

from .core import SEVERITY_ORDER

CSS = """
:root{color-scheme:light;--bg:#eef2f8;--card:#fff;--ink:#111a33;--mute:#5a6580;--line:#dfe4f0;
--high:#d92650;--medium:#b56a00;--low:#3461d9;--ok:#0f8a63}
@media(prefers-color-scheme:dark){:root{color-scheme:dark;--bg:#0c1122;--card:#151c33;--ink:#e9edfa;
--mute:#98a3c2;--line:#273052;--high:#ff6b8b;--medium:#ffbd55;--low:#7ea2ff;--ok:#4fe0ae}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 "IBM Plex Sans","Segoe UI",system-ui,sans-serif}
header{background:linear-gradient(160deg,#1a2350,#0b1028);color:#fff;padding:48px 20px 96px}
.wrap,main{max-width:880px;margin:auto}
h1{font:700 clamp(2rem,7vw,3.4rem)/1.1 "Bricolage Grotesque","Segoe UI",sans-serif;margin:0;overflow-wrap:anywhere}
header p{margin:8px 0 0;color:#b9c3e8}
svg{display:block;width:100%;height:96px;margin-top:24px}
path{fill:none;stroke:var(--c);stroke-width:2.5;stroke-linejoin:round;vector-effect:non-scaling-stroke}
header .high{--c:#ff6b8b}header .medium{--c:#ffbd55}header .low{--c:#7ea2ff}header .flat{--c:#4fe0ae}
main{padding:0 20px 56px}
.all{--c:var(--ink)}.high{--c:var(--high)}.medium{--c:var(--medium)}.low{--c:var(--low)}
nav{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-top:-56px}
nav label{padding:14px 18px;background:var(--card);border:2px solid var(--line);border-radius:16px;cursor:pointer;
box-shadow:0 12px 28px -18px #0b102880;transition:transform .15s,border-color .15s}
nav label:hover{transform:translateY(-3px)}
nav label:has(:checked){border-color:var(--c)}
nav label:has(:focus-visible){outline:3px solid var(--low);outline-offset:2px}
nav input{position:absolute;opacity:0}
nav b{display:block;font:700 2.2rem/1.1 "Bricolage Grotesque",sans-serif;color:var(--c)}
section{margin-top:28px;background:var(--card);border:1px solid var(--line);border-radius:16px;overflow:hidden}
h2{display:flex;justify-content:space-between;gap:12px;margin:0;padding:14px 20px;border-bottom:1px solid var(--line);
font:600 .95rem Consolas,monospace;overflow-wrap:anywhere}
ul{list-style:none;margin:0;padding:0}
li{display:grid;grid-template-columns:88px 1fr;gap:12px;align-items:start;padding:16px 20px}
li+li{border-top:1px solid var(--line)}
li b{justify-self:start;font-size:.8rem;color:var(--c);text-transform:capitalize;padding:2px 12px;border-radius:99px;
background:color-mix(in srgb,var(--c) 14%,transparent)}
li span{overflow-wrap:anywhere}
small{display:block;color:var(--mute);margin-top:2px}
.note{margin-top:28px;text-align:center;color:var(--mute)}
@media(max-width:560px){nav{grid-template-columns:repeat(2,1fr)}li{grid-template-columns:1fr;gap:6px}}
@media(prefers-reduced-motion:reduce){nav label{transition:none}}
"""

SPIKE = {"high": 62, "medium": 42, "low": 22}
FONTS = ("https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@700"
         "&family=IBM+Plex+Sans:wght@400;600&display=swap")


def pulse(findings):
    """Draw one heartbeat per finding; a worse severity beats higher."""
    if not findings:
        path = '<path class="flat" d="M0 70H1000"/>'
    else:
        w = 1000 / len(findings)
        path = "".join(
            f'<path class="{f.severity}" d="M{i*w:.1f} 70h{w*.3:.1f}'
            f'l{w*.15:.1f} -{SPIKE[f.severity]}l{w*.15:.1f} {SPIKE[f.severity]+14}'
            f'l{w*.1:.1f} -14h{w*.3:.1f}"/>'
            for i, f in enumerate(findings)
        )
    return f'<svg viewBox="0 0 1000 96" preserveAspectRatio="none" aria-hidden="true">{path}</svg>'


def render(findings, project):
    counts = Counter(f.severity for f in findings)
    css = CSS
    filters = ""
    for level in ("all", *SEVERITY_ORDER):
        total = len(findings) if level == "all" else counts[level]
        checked = " checked" if level == "all" else ""
        filters += (f'<label class="{level}"><input type="radio" name="s" id="f-{level}"{checked}>'
                    f"<b>{total}</b>{level.capitalize()}</label>")
        if level != "all":
            on = f"body:has(#f-{level}:checked)"
            css += f"{on} li:not(.{level}),{on} section:not(:has(li.{level})){{display:none}}\n"
            if not total:
                css += f"{on} .none-{level}{{display:block}}\n"
    css += ".empty{display:none}\n"

    files = {}
    for f in findings:
        files.setdefault(f.file, []).append(f)
    sections = ""
    for name, items in files.items():
        rows = "".join(
            f'<li class="{f.severity}"><b>{f.severity}</b><span>{escape(f.message)}'
            f"<small>Line {f.line}, {escape(f.analyzer)} check</small></span></li>"
            for f in items
        )
        sections += f"<section><h2>{escape(name)}<span>{len(items)}</span></h2><ul>{rows}</ul></section>"

    empty = "".join(f'<p class="note empty none-{s}">No {s} findings.</p>' for s in SEVERITY_ORDER)
    if findings:
        worst = min((f.severity for f in findings), key=SEVERITY_ORDER.get)
        summary = (f"{len(findings)} finding(s) in {len(files)} file(s). "
                   f"Start with the {worst} severity ones.")
        body = f"<nav>{filters}</nav>{sections}{empty}"
    else:
        summary = "No findings. All checks passed."
        body = ""
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f"<title>GitPulse report: {escape(project)}</title>"
        f'<link rel="stylesheet" href="{FONTS}"><style>{css}</style></head>'
        f'<body><header><div class="wrap"><h1>{escape(project)}</h1><p>{summary}</p>'
        f"{pulse(findings)}</div></header><main>{body}</main></body></html>"
    )
