"""'What I Work With' sticker sheet for the profile README (assets/skills.svg).

Usage:  python3 assets/gen_skills.py
Five craft stickers with flat, screen-print style icons, then a strip of tool labels.
Same palette, fonts and sticker language as the banner (see poster.py).
"""
import math
import pathlib
from poster import *  # noqa: F401,F403

OUT = pathlib.Path(__file__).resolve().parent / "skills.svg"
W = 1200
TW, TH, GAP = 206, 236, 25
X0 = (W - (5 * TW + 4 * GAP)) / 2
TOP = 22
ART_H = 150   # coloured icon area; the cream label band sits below it

CRAFTS = [  # title, subtitle, card colour, icon
    ("SHADERS", "STYLISED SURFACES", VIOLET, "shader"),
    ("REAL-TIME VFX", "PARTICLES · TRAILS · HITS", ACID, "vfx"),
    ("EDITOR TOOLING", "UNITY TOOLS FOR ARTISTS", LILAC, "tool"),
    ("3D", "ASSETS & SCENES", PINK, "cube"),
    ("BREAKDOWNS", "HOW IT'S BUILT", VIOLET, "layers"),
]
TOOLS = ["UNITY", "C#", "PYTHON", "JAVASCRIPT", "HTML/CSS", "REACT", "REACT NATIVE", "NEXT.JS"]
TILTS = [-3, 2.2, -1.6, 2.8, -2.4]


def esc(t):
    return t.replace("&", "&amp;")


# ---------- icons (centred on 0,0, roughly 110px across) ----------

def icon_shader():
    # cel-shaded sphere: the terminator band sweeps round as the light orbits
    return f'''
<clipPath id="ballClip"><circle r="46"/></clipPath>
<circle r="46" fill="{PAPER}"/>
<g clip-path="url(#ballClip)">
  <g class="spinSlow"><circle cx="30" cy="22" r="58" fill="{LILAC}"/><circle cx="44" cy="34" r="52" fill="{DEEP}"/>
  <circle cx="44" cy="34" r="52" fill="url(#dotInk)" opacity="0.55"/></g>
</g>
<circle r="46" fill="none" stroke="{INK}" stroke-width="4"/>
<path d="M-26,-22 Q-18,-32 -6,-34" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" class="spinSlow"/>'''


def icon_vfx():
    burst = []
    for i in range(10):
        a = math.radians(i * 36 + 8)
        burst.append(f"{math.cos(a) * 52:.1f},{math.sin(a) * 52:.1f}")
        a2 = math.radians(i * 36 + 26)
        burst.append(f"{math.cos(a2) * 26:.1f},{math.sin(a2) * 26:.1f}")
    sparks = []
    for i in range(8):
        a = math.radians(i * 45 + 20)
        dx, dy = math.cos(a), math.sin(a)
        d = (i % 4) * 0.2
        sparks.append(
            f'<circle r="5" fill="{PAPER if i % 2 else PINK}" stroke="{INK}" stroke-width="2.5">'
            f'<animate attributeName="cx" values="{dx * 20:.1f};{dx * 66:.1f}" dur="1.4s" begin="{d}s" repeatCount="indefinite"/>'
            f'<animate attributeName="cy" values="{dy * 20:.1f};{dy * 66:.1f}" dur="1.4s" begin="{d}s" repeatCount="indefinite"/>'
            f'<animate attributeName="r" values="6;0" dur="1.4s" begin="{d}s" repeatCount="indefinite"/></circle>')
    return (f'<g class="pulse"><polygon points="{" ".join(burst)}" fill="{VIOLET}" stroke="{INK}" stroke-width="4" '
            f'stroke-linejoin="round"/><circle r="15" fill="{PAPER}" stroke="{INK}" stroke-width="3.5"/></g>' + "".join(sparks))


def icon_tool():
    # a tiny inspector window: two sliders and a toggle that tweak themselves
    def slider(y, vals, dur):
        return (f'<rect x="-36" y="{y - 3}" width="72" height="6" rx="3" fill="{INK}"/>'
                f'<circle cy="{y}" r="8" fill="{ACID}" stroke="{INK}" stroke-width="3">'
                f'<animate attributeName="cx" values="{vals}" dur="{dur}s" repeatCount="indefinite" calcMode="spline" '
                f'keySplines=".5 0 .5 1;.5 0 .5 1"/></circle>')
    return f'''
<rect x="-56" y="-46" width="118" height="98" rx="8" fill="{INK}"/>
<rect x="-60" y="-50" width="118" height="98" rx="8" fill="{PAPER}" stroke="{INK}" stroke-width="4"/>
<rect x="-60" y="-50" width="118" height="20" rx="8" fill="{VIOLET}" stroke="{INK}" stroke-width="4"/>
<circle cx="-48" cy="-40" r="3.5" fill="{PAPER}"/><circle cx="-38" cy="-40" r="3.5" fill="{PAPER}"/>
<g transform="translate(-1 0)">{slider(-10, "-24;22;-24", 3.2)}{slider(12, "18;-26;18", 2.6)}</g>
<rect x="-22" y="27" width="40" height="15" rx="7.5" fill="{INK}"/>
<circle cy="34.5" r="6" fill="{ACID}"><animate attributeName="cx" values="-14;10;10;-14;-14" keyTimes="0;.15;.5;.65;1" dur="2.4s" repeatCount="indefinite"/></circle>'''


def icon_cube():
    s = 40
    top = f"0,{-s} {s * .87:.1f},{-s / 2} 0,0 {-s * .87:.1f},{-s / 2}"
    left = f"{-s * .87:.1f},{-s / 2} 0,0 0,{s} {-s * .87:.1f},{s / 2}"
    right = f"0,0 {s * .87:.1f},{-s / 2} {s * .87:.1f},{s / 2} 0,{s}"
    return f'''
<ellipse cy="56" rx="38" ry="7" fill="{INK}" opacity="0.35" class="shadowPulse"/>
<g class="bob"><g transform="translate(0 -4)">
  <polygon points="{top}" fill="{PAPER}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>
  <polygon points="{left}" fill="{LILAC}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>
  <polygon points="{right}" fill="{VIOLET}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>
  <polygon points="{right}" fill="url(#dotInk)" opacity="0.5"/>
</g></g>'''


def icon_layers():
    # exploded view: three plates that fan apart and stack back together
    out = []
    cols = [(PAPER, "a"), (ACID, "b"), (PINK, "c")]
    for i, (c, k) in enumerate(cols):
        out.append(f'<g class="ex{k}"><polygon points="0,-22 50,0 0,22 -50,0" transform="translate(0 {(i - 1) * 14})" '
                   f'fill="{c}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/></g>')
    return "".join(out)


ICONS = {"shader": icon_shader, "vfx": icon_vfx, "tool": icon_tool, "cube": icon_cube, "layers": icon_layers}


def tile(i, title, sub, col, icon):
    x = X0 + i * (TW + GAP)
    cx, cy = x + TW / 2, TOP + TH / 2
    tw = min(len(title) * 15.5, TW - 30)
    dots = "dotPaper" if col in (VIOLET, PINK) else "dotInk"
    return f'''
<g class="slap" style="animation-delay:{0.08 + i * 0.1:.2f}s"><g transform="rotate({TILTS[i]} {cx} {cy})">
 <g class="idle" style="animation-delay:{-i * 0.9:.1f}s">
  <rect x="{x + 7}" y="{TOP + 8}" width="{TW}" height="{TH}" rx="16" fill="{INK}"/>
  <rect x="{x}" y="{TOP}" width="{TW}" height="{TH}" rx="16" fill="{col}" stroke="{INK}" stroke-width="4"/>
  <clipPath id="art{i}"><rect x="{x}" y="{TOP}" width="{TW}" height="{ART_H}" rx="16"/></clipPath>
  <g clip-path="url(#art{i})"><rect x="{x}" y="{TOP}" width="{TW}" height="{ART_H}" fill="url(#{dots})" opacity="0.28" mask="url(#fade{i})"/></g>
  <text x="{x + 14}" y="{TOP + 22}" font-family="{MONO}" font-size="11" font-weight="700" fill="{PAPER if col in (VIOLET,) else INK}" letter-spacing="1">0{i + 1}</text>
  <g transform="translate({cx} {TOP + ART_H / 2 + 6})">{ICONS[icon]()}</g>
  <path d="M{x},{TOP + ART_H} H{x + TW} V{TOP + TH - 16} Q{x + TW},{TOP + TH} {x + TW - 16},{TOP + TH} H{x + 16} Q{x},{TOP + TH} {x},{TOP + TH - 16} Z"
        fill="{PAPER}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>
  <text x="{cx}" y="{TOP + ART_H + 39}" text-anchor="middle" font-family="Bowlby" font-size="21" fill="{INK}"
        textLength="{tw:.0f}" lengthAdjust="spacingAndGlyphs">{esc(title)}</text>
  <text x="{cx}" y="{TOP + ART_H + 63}" text-anchor="middle" font-family="{MONO}" font-size="11" font-weight="700"
        fill="{DEEP}" letter-spacing="0.6">{esc(sub)}</text>
 </g>
</g></g>'''


ROW_Y, ROW_STEP, MAX_ROW = 300, 60, 1130


def tool_rows():
    """Lay the TOOLKIT lead pill and the tool pills out in centred rows that wrap."""
    items = [("lead", "TOOLKIT →", 180)] + [("tool", t, len(t) * 15 + 52) for t in TOOLS]
    rows, row, width = [], [], 0
    for it in items:
        extra = it[2] + (14 if row else 0)
        if row and width + extra > MAX_ROW:
            rows.append((row, width))
            row, width = [], 0
            extra = it[2]
        row.append(it)
        width += extra
    rows.append((row, width))
    return rows


def tools_row():
    out, k = [], 0
    for r, (row, width) in enumerate(tool_rows()):
        x, y = (W - width) / 2, ROW_Y + r * ROW_STEP
        for kind, t, w in row:
            if kind == "lead":
                out.append(f'<g class="slap" style="animation-delay:.65s"><rect x="{x + 5}" y="{y + 6}" width="{w}" height="44" rx="22" fill="{INK}"/>'
                           f'<rect x="{x}" y="{y}" width="{w}" height="44" rx="22" fill="{VIOLET}" stroke="{INK}" stroke-width="3.5"/>'
                           f'<text x="{x + w / 2}" y="{y + 28}" text-anchor="middle" font-family="{MONO}" font-size="13" font-weight="700" '
                           f'fill="{ACID}" letter-spacing="1.5">{t}</text></g>')
            else:
                fill = [PAPER, ACID, LILAC][k % 3]
                out.append(
                    f'<g class="slap" style="animation-delay:{0.72 + k * 0.07:.2f}s"><g class="hop" style="animation-delay:{k * 0.35:.2f}s">'
                    f'<rect x="{x + 5}" y="{y + 6}" width="{w}" height="44" rx="22" fill="{INK}"/>'
                    f'<rect x="{x}" y="{y}" width="{w}" height="44" rx="22" fill="{fill}" stroke="{INK}" stroke-width="3.5"/>'
                    f'<circle cx="{x + 20}" cy="{y + 22}" r="5" fill="{VIOLET}" stroke="{INK}" stroke-width="2"/>'
                    f'<text x="{x + 32 + (w - 44) / 2}" y="{y + 30}" text-anchor="middle" font-family="Bowlby" font-size="18" fill="{INK}">{esc(t)}</text>'
                    f'</g></g>')
                k += 1
            x += w + 14
    return "".join(out)


def build():
    H = ROW_Y + len(tool_rows()) * ROW_STEP + 12
    fades = "".join(
        halftone_fade_mask(f"fade{i}", X0 + i * (TW + GAP) + TW * 0.85, TOP + 10, 190) for i in range(5))
    css = f'''{fonts_css("Bowlby")}
  {BASE_CSS}
  {STICKER_CSS}
  .spinSlow {{ transform-box: view-box; transform-origin: 0 0; animation: spin 7s linear infinite; }}
  @keyframes spin {{ to {{ transform: rotate(360deg); }} }}
  .pulse {{ transform-box: fill-box; transform-origin: center; animation: pulse 1.4s ease-in-out infinite; }}
  @keyframes pulse {{ 0%,100% {{ transform: scale(.9) rotate(0deg); }} 50% {{ transform: scale(1.06) rotate(10deg); }} }}
  .bob {{ animation: bob 2.6s ease-in-out infinite; }}
  @keyframes bob {{ 0%,100% {{ transform: translateY(0); }} 50% {{ transform: translateY(-8px); }} }}
  .shadowPulse {{ transform-box: fill-box; transform-origin: center; animation: sp 2.6s ease-in-out infinite; }}
  @keyframes sp {{ 0%,100% {{ transform: scaleX(1); }} 50% {{ transform: scaleX(.75); }} }}
  .exa, .exc {{ animation: 3s cubic-bezier(.5,0,.3,1) infinite; }}
  .exa {{ animation-name: exa; }} .exc {{ animation-name: exc; }}
  @keyframes exa {{ 0%,20%,100% {{ transform: translateY(0); }} 45%,75% {{ transform: translateY(-20px); }} }}
  @keyframes exc {{ 0%,20%,100% {{ transform: translateY(0); }} 45%,75% {{ transform: translateY(20px); }} }}'''
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img"
 aria-label="What I work with: shaders, real-time VFX, editor tooling, 3D and breakdowns, using {", ".join(TOOLS)}">
<defs><style>{css}</style>
{halftone_defs("dotInk", INK, 8, 2.6)}{halftone_defs("dotPaper", PAPER, 8, 2.6)}{fades}
</defs>
{"".join(tile(i, *c) for i, c in enumerate(CRAFTS))}
{tools_row()}
{sparkle(X0 - 4, TOP + 6, 13, ACID, delay=0.3)}
{sparkle(W - X0 + 6, TOP + TH - 10, 11, PINK, delay=1.1)}
</svg>'''


if __name__ == "__main__":
    OUT.write_text(build())
    print(f"skills.svg {OUT.stat().st_size // 1024} KB")
