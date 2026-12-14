"""Sticker-label section headers and Personal Work captions (assets/headers/*.svg).

Usage:  python3 assets/gen_headers.py
Transparent background so they sit on GitHub's light and dark themes.
"""
import pathlib
from poster import *  # noqa: F401,F403

OUT = pathlib.Path(__file__).resolve().parent / "headers"
W, H = 1200, 100

SECTIONS = [
    ("work-with", "01", "WHAT I WORK WITH"),
    ("projects", "02", "SIDE PROJECTS"),
    ("portfolio", "03", "PORTFOLIO PICKS"),
    ("activity", "04", "GITHUB ACTIVITY"),
]


def header(num, title, rot):
    tw = len(title) * 21            # Bowlby One at 30px is roughly 21px per character
    lw = tw + 48
    x0 = 96
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{num} {title.title()}">
<defs><style>{fonts_css("Bowlby", "Bungee")}
  {BASE_CSS}
  @keyframes slap {{ 0% {{ opacity: 0; transform: scale(1.5) rotate(-10deg); }} 60% {{ opacity: 1; transform: scale(.95) rotate(1deg); }} 100% {{ opacity: 1; transform: none; }} }}
  .slap {{ transform-box: fill-box; transform-origin: center; animation: slap .5s cubic-bezier(.3,1.4,.5,1) both; }}
  @keyframes grow {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
  .rule {{ transform-box: fill-box; transform-origin: left; animation: grow .8s .35s cubic-bezier(.2,.8,.2,1) both; }}
</style></defs>
<g class="slap" style="animation-delay:.05s">
  <circle cx="44" cy="52" r="30" fill="{INK}" transform="translate(4 5)"/>
  <circle cx="44" cy="52" r="30" fill="{VIOLET}" stroke="{INK}" stroke-width="3"/>
  <text x="44" y="61" text-anchor="middle" font-family="Bungee" font-size="24" fill="{PAPER}">{num}</text>
</g>
<g class="slap" style="animation-delay:.15s"><g transform="rotate({rot} {x0 + lw / 2} 52)">
  <rect x="{x0 + 6}" y="{24 + 7}" width="{lw}" height="56" rx="10" fill="{INK}"/>
  <rect x="{x0}" y="24" width="{lw}" height="56" rx="10" fill="{ACID}" stroke="{INK}" stroke-width="3"/>
  <text x="{x0 + 24}" y="64" font-family="Bowlby" font-size="30" fill="{INK}" textLength="{tw}" lengthAdjust="spacingAndGlyphs">{title}</text>
</g></g>
<rect class="rule" x="{x0 + lw + 28}" y="50" width="{W - (x0 + lw + 28) - 60}" height="4" rx="2" fill="{LILAC}"/>
{sparkle(W - 30, 52, 16, ACID, stroke=INK, delay=0.4, sw=2.5)}
</svg>'''


# Personal Work captions: the covers are hotlinked from the portfolio (an SVG on GitHub
# can't load external images), so each one gets a matching sticker caption underneath.
PROJECTS = [  # slug, title, tag, blurb
    ("uv-scrolling-vfx", "UV SCROLLING VFX", "VFX", "ENERGY CHARGE FROM SCROLLING UVS"),
    ("portal-effect", "PORTAL SPAWN", "VFX", "ALLY SPAWN, TECH-ART TEST"),
    ("ghost-shader", "GHOST SHADER", "SHADER", "STYLISED GHOST, FIRST PASS"),
    ("candle-effect", "CANDLE EFFECT", "VFX", "SMALL, PACKED, OPTIMISED"),
    ("object-replacer-tool", "OBJECT REPLACER", "TOOL", "BULK-SWAP SCENE ASSETS"),
    ("pn-test-breakdown", "POCKET NECROMANCER", "BREAKDOWN", "FULL TECH-ART TEST"),
]
CW_, CH_ = 400, 112


def caption(i, title, tag, blurb):
    fill = [PAPER, ACID, LILAC][i % 3]
    rot = (-1.6, 1.2, -0.8, 1.4, -1.2, 0.9)[i]
    tw = min(len(title) * 17.5, 300)
    gw = len(tag) * 8.6 + 22
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {CW_} {CH_}" width="{CW_}" height="{CH_}" role="img" aria-label="{title.title()}: {blurb.lower()}">
<defs><style>{fonts_css("Bowlby")}{BASE_CSS}{STICKER_CSS}</style></defs>
<g class="slap" style="animation-delay:{.1 + i * .08:.2f}s"><g transform="rotate({rot} {CW_ / 2} {CH_ / 2})">
  <rect x="16" y="16" width="{CW_ - 30}" height="{CH_ - 30}" rx="14" fill="{INK}"/>
  <rect x="10" y="10" width="{CW_ - 30}" height="{CH_ - 30}" rx="14" fill="{fill}" stroke="{INK}" stroke-width="3"/>
  <circle cx="44" cy="{CH_ / 2 - 4}" r="20" fill="{VIOLET}" stroke="{INK}" stroke-width="3"/>
  <text x="44" y="{CH_ / 2 + 3}" text-anchor="middle" font-family="Bowlby" font-size="17" fill="{PAPER}">{i + 1:02d}</text>
  <text x="76" y="{CH_ / 2 - 6}" font-family="Bowlby" font-size="25" fill="{INK}" textLength="{tw:.0f}" lengthAdjust="spacingAndGlyphs">{title}</text>
  <rect x="76" y="{CH_ / 2 + 4}" width="{gw:.0f}" height="20" rx="10" fill="{INK}"/>
  <text x="{76 + gw / 2:.0f}" y="{CH_ / 2 + 18}" text-anchor="middle" font-family="{MONO}" font-size="11" font-weight="700" fill="{ACID}" letter-spacing="1">{tag}</text>
  <text x="{84 + gw:.0f}" y="{CH_ / 2 + 18}" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{DEEP}">{blurb}</text>
</g></g>
</svg>'''


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for i, (slug, num, title) in enumerate(SECTIONS):
        (OUT / f"{slug}.svg").write_text(header(num, title, -1.5 if i % 2 == 0 else 1.2))
        print(f"headers/{slug}.svg")
    for i, (slug, *rest) in enumerate(PROJECTS):
        (OUT / f"work-{slug}.svg").write_text(caption(i, *rest))
        print(f"headers/work-{slug}.svg")
