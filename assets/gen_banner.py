"""Sticker-poster banner for the profile README (assets/banner.svg).

Usage:  python3 assets/gen_banner.py            (sticker mode)
        python3 assets/gen_banner.py <mode> <out>  (orbit | dots | roller | sticker)

Text effect: the name is printed as two ink plates (acid + cream) that land
out of register and keep slipping, like a riso print; every few seconds a
'shader pass' sweeps through the letters and re-prints them as halftone dots,
a UV-scroll wipe on printed type.
"""
import math, pathlib, random
from poster import *  # noqa: F401,F403  (palette + helpers)

OUT = pathlib.Path(__file__).resolve().parent / "banner.svg"
W, H = 1200, 400
CW, CH = 1184, 384
NAME_X, NAME_Y = 592, 214


def starburst(cx, cy, r, spikes=14, seed=3, jitter=0.28, inner=0.62):
    rnd = random.Random(seed)
    pts = []
    for i in range(spikes * 2):
        a = math.radians(i * 180 / spikes - 90)
        rr = r * (1 - rnd.uniform(0, jitter)) if i % 2 == 0 else r * inner * rnd.uniform(0.9, 1.05)
        pts.append(f"{cx + rr * math.cos(a):.1f},{cy + rr * math.sin(a):.1f}")
    return " ".join(pts)


def bang(x, y, s, rot, delay):
    """Chunky exclamation mark with an ink outline, like a sticker."""
    bar = f"M{-9 * s},{-40 * s} L{9 * s},{-40 * s} L{4 * s},{8 * s} L{-4 * s},{8 * s} Z"
    return (f'<g transform="translate({x} {y}) rotate({rot})"><g style="animation:hop 1.4s ease-in-out {delay}s infinite">'
            f'<path d="{bar}" fill="{ACID}" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>'
            f'<circle cx="0" cy="{22 * s}" r="{7.5 * s}" fill="{ACID}" stroke="{INK}" stroke-width="3.5"/></g></g>')


def ticker(y, h, text, seg_w):
    out = [f'<rect x="0" y="{y}" width="{CW}" height="{h}" fill="{ACID}"/>',
           f'<rect x="0" y="{y}" width="{CW}" height="3" fill="{INK}"/>',
           f'<g style="animation:tick 12s linear infinite">']
    for i in range(4):
        out.append(f'<text x="{i * seg_w}" y="{y + h / 2 + 8}" font-family="Bowlby" font-size="22" fill="{INK}" '
                   f'textLength="{seg_w - 8}" lengthAdjust="spacing">{text}</text>')
    out.append('</g>')
    return "".join(out)


def main(mode="sticker", out=OUT):
    """mode: orbit | dots | roller (text effect)."""
    o = []
    a = o.append
    a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
      f'aria-label="Enric Delgado, Technical Artist">')
    a('<defs>')
    a(f'<style>{fonts_css("Bowlby", "Bungee")}'
      f'.mono{{font-family:{MONO};font-size:12px;letter-spacing:2.2px;fill:{PAPER};font-weight:700}}'
      f'{BASE_CSS}'
      f'@keyframes hop{{0%,100%{{transform:translateY(0)}}45%{{transform:translateY(-7px) rotate(-4deg)}}}}'
      f'@keyframes tick{{to{{transform:translateX(-560px)}}}}'
      f'@keyframes slap{{0%{{opacity:0;transform:scale(1.7) rotate(-25deg)}}60%{{opacity:1;transform:scale(.92) rotate(4deg)}}80%{{transform:scale(1.04) rotate(-1deg)}}100%{{opacity:1;transform:none}}}}'
      f'.slap{{transform-box:fill-box;transform-origin:center;animation:slap .55s cubic-bezier(.3,1.4,.5,1) both}}'
      f'@keyframes spin{{to{{transform:rotate(360deg)}}}}'
      f'.spin{{transform-box:fill-box;transform-origin:center;animation:spin 26s linear infinite}}'
      f'.slow{{transform-box:fill-box;transform-origin:center;animation:spin 60s linear infinite}}'
      f'.rev{{animation-direction:reverse}}'
      f'.rock{{transform-box:fill-box;transform-origin:center;animation:rock 3.6s ease-in-out infinite}}'
      f'@keyframes rock{{0%,100%{{transform:rotate(-5deg) scale(1)}}50%{{transform:rotate(5deg) scale(1.04)}}}}'
      f'.fl{{transform-box:fill-box;transform-origin:center;animation:float var(--d) ease-in-out var(--o) infinite alternate}}'
      f'@keyframes float{{from{{transform:translate(0,0) rotate(0deg)}}to{{transform:translate(var(--x),var(--y)) rotate(var(--r))}}}}'
      f'</style>')
    # textures
    a(f'''<filter id="specks" x="0" y="0" width="100%" height="100%">
  <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="11" stitchTiles="stitch"/>
  <feColorMatrix values="0 0 0 0 1  0 0 0 0 0.95  0 0 0 0 0.9  0 0 0 -2.2 1.25"/>
</filter>
<filter id="dust" x="0" y="0" width="100%" height="100%">
  <feTurbulence type="fractalNoise" baseFrequency="0.55" numOctaves="3" seed="2" stitchTiles="stitch"/>
  <feColorMatrix values="0 0 0 0 0.08  0 0 0 0 0.04  0 0 0 0 0.17  0 0 0 -2.6 1.35"/>
</filter>''')
    a(halftone_defs("htLilac", LILAC, cell=11, r=3.6))
    a(halftone_defs("htInk", DEEP, cell=7, r=2.5))
    # halftone 'spotlights' that wander around the card
    for mid, (cx, cy, r, path, dur) in {"fadeA": (1000, 120, 300, "1000;760;1060;1000", 14),
                                       "fadeB": (130, 320, 260, "130;360;80;130", 17)}.items():
        a(f'<radialGradient id="{mid}g" cx="{cx}" cy="{cy}" r="{r}" gradientUnits="userSpaceOnUse">'
          f'<animate attributeName="cx" values="{path}" dur="{dur}s" repeatCount="indefinite" calcMode="spline" '
          f'keySplines=".45 0 .55 1;.45 0 .55 1;.45 0 .55 1"/>'
          f'<stop offset="0" stop-color="#fff"/><stop offset="0.55" stop-color="#fff" stop-opacity="0.8"/>'
          f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
          f'<mask id="{mid}"><rect width="{CW}" height="{CH}" fill="url(#{mid}g)"/></mask>')
    a(halftone_defs("htBurst", LILAC, cell=9, r=3.0))
    a(halftone_fade_mask("fadeBurst", 990, 190, 260))
    a(halftone_fade_mask("fadeBurst2", 250, 60, 200))
    # name filled with halftone dots whose size breathes (used by mode 'dots')
    a(f'<pattern id="htName" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(18)">'
      f'<circle cx="4" cy="4" r="0" fill="{PAPER}">'
      f'<animate attributeName="r" values="0;5.8" dur="1.2s" begin="0.2s" fill="freeze" calcMode="spline" keySplines=".2 .8 .2 1"/>'
      f'<animate attributeName="r" values="5.8;5.8;2.6;5.8" keyTimes="0;.5;.75;1" dur="6s" begin="1.6s" repeatCount="indefinite" '
      f'calcMode="spline" keySplines="0 0 1 1;.45 0 .55 1;.45 0 .55 1"/></circle></pattern>')
    a(f'<linearGradient id="sheen" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{LILAC}" stop-opacity="0"/>'
      f'<stop offset="0.5" stop-color="{ACID}" stop-opacity="0.75"/><stop offset="1" stop-color="{LILAC}" stop-opacity="0"/></linearGradient>')
    a(f'<clipPath id="card"><rect width="{CW}" height="{CH}" rx="22"/></clipPath>')
    a(f'<text id="name" x="{NAME_X}" y="{NAME_Y}" text-anchor="middle" font-family="Bowlby" font-size="116" '
      f'textLength="1000" lengthAdjust="spacingAndGlyphs">ENRIC DELGADO</text>')
    a('<clipPath id="nameClip"><use href="#name"/></clipPath>')
    a(f'<linearGradient id="wipeEdge" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{ACID}" stop-opacity="0"/>'
      f'<stop offset="0.85" stop-color="{ACID}"/><stop offset="1" stop-color="{PAPER}"/></linearGradient>')
    a('</defs>')

    a(f'<rect x="12" y="12" width="{CW}" height="{CH}" rx="22" fill="{INK}"/>')
    a('<g clip-path="url(#card)">')
    a(f'<rect width="{CW}" height="{CH}" fill="{VIOLET}"/>')
    a(f'<g mask="url(#fadeA)"><rect width="{CW}" height="{CH}" fill="url(#htLilac)" opacity="0.55"/></g>')
    a(f'<g mask="url(#fadeB)"><rect width="{CW}" height="{CH}" fill="url(#htLilac)" opacity="0.4"/></g>')

    # big halftone starbursts turning slowly behind everything
    a(f'<g mask="url(#fadeBurst)"><g transform="translate(990 190)"><polygon class="slow" points="{starburst(0, 0, 250, 12, seed=8, jitter=0.2, inner=0.55)}" fill="url(#htBurst)"/></g></g>')
    a(f'<g mask="url(#fadeBurst2)"><g transform="translate(250 60)"><polygon class="slow rev" points="{starburst(0, 0, 180, 10, seed=5, jitter=0.2, inner=0.55)}" fill="url(#htBurst)"/></g></g>')
    # floating print bits
    rnd = random.Random(21)
    shapes = []
    for i in range(16):
        x, y = rnd.uniform(140, CW - 120), rnd.uniform(70, CH - 70)
        if 380 < x < 820 and 240 < y < 310:      # keep the pill readable
            y -= 70
        kind = rnd.choice(["ring", "plus", "dot", "squiggle", "ring", "tri"])
        col = rnd.choice([LILAC, LILAC, ACID, PAPER])
        sz = rnd.uniform(5, 11)
        if kind == "ring":
            el = f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{sz:.1f}" fill="none" stroke="{col}" stroke-width="2.5"/>'
        elif kind == "plus":
            el = (f'<path d="M{x - sz:.0f},{y:.0f} h{2 * sz:.0f} M{x:.0f},{y - sz:.0f} v{2 * sz:.0f}" stroke="{col}" '
                  f'stroke-width="3" stroke-linecap="round"/>')
        elif kind == "dot":
            el = f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{sz * 0.5:.1f}" fill="{col}"/>'
        elif kind == "tri":
            el = (f'<polygon points="{x:.0f},{y - sz:.0f} {x + sz:.0f},{y + sz * 0.8:.0f} {x - sz:.0f},{y + sz * 0.8:.0f}" '
                  f'fill="none" stroke="{col}" stroke-width="2.5" stroke-linejoin="round"/>')
        else:
            el = (f'<path d="M{x - 2 * sz:.0f},{y:.0f} q{sz:.0f},{-sz:.0f} {2 * sz:.0f},0 t{2 * sz:.0f},0" fill="none" '
                  f'stroke="{col}" stroke-width="2.5" stroke-linecap="round"/>')
        style = (f"--d:{rnd.uniform(3.5, 7):.1f}s;--o:{-rnd.uniform(0, 6):.1f}s;--x:{rnd.uniform(-18, 18):.0f}px;"
                 f"--y:{rnd.uniform(-22, -6):.0f}px;--r:{rnd.choice([-1, 1]) * rnd.uniform(30, 160):.0f}deg")
        shapes.append(f'<g class="fl" style="{style}" opacity="0.85">{el}</g>')
    a("".join(shapes))

    # paper texture, under the type so letters and stickers stay crisp
    a(f'<rect width="{CW}" height="{CH}" filter="url(#specks)" opacity="0.18" style="mix-blend-mode:screen"/>')
    a(f'<rect width="{CW}" height="{CH}" filter="url(#dust)" opacity="0.5" style="mix-blend-mode:multiply"/>')

    # masthead
    a(f'<text class="mono" x="34" y="40">ISSUE Nº002 — SIDE PROJECTS</text>')
    a(f'<text class="mono" x="{CW / 2}" y="40" text-anchor="middle">SHADERS / VFX / TOOLING</text>')
    a(f'<text class="mono" x="{CW - 34}" y="40" text-anchor="end">ENRICTECH.ART ↗</text>')
    a(f'<rect x="34" y="52" width="{CW - 68}" height="2" fill="{PAPER}" opacity="0.8"/>')

    # ---- the name -------------------------------------------------------
    if mode == "orbit":
        # plates drift around the key plate on slow opposite orbits: parallax, not glitch
        def orbit(cx, cy, r, phase, n=24):
            return ";".join(f"{cx + r * math.cos(phase + 2 * math.pi * i / n):.2f} "
                            f"{cy + r * math.sin(phase + 2 * math.pi * i / n):.2f}" for i in range(n + 1))
        a(f'<use href="#name" fill="{ACID}">'
          f'<animateTransform attributeName="transform" type="translate" values="-60 30;{orbit(6, 5, 4, 0, 1).split(";")[0]}" '
          f'dur="0.9s" calcMode="spline" keySplines=".2 .8 .2 1" fill="freeze"/>'
          f'<animateTransform attributeName="transform" type="translate" values="{orbit(6, 5, 4, 0)}" dur="7s" begin="0.9s" '
          f'repeatCount="indefinite"/></use>')
        a(f'<use href="#name" fill="{DEEP}" opacity="0.9"><animateTransform attributeName="transform" type="translate" '
          f'values="{orbit(-4, -3, 2.5, math.pi)}" dur="7s" begin="0.9s" repeatCount="indefinite"/></use>')
        a(f'<use href="#name" fill="{PAPER}"/>')
        a('<g clip-path="url(#nameClip)">'
          f'<g><rect x="-260" y="60" width="240" height="200" fill="{PAPER}"/>'
          f'<rect x="-260" y="60" width="240" height="200" fill="url(#htInk)"/>'
          f'<rect x="-36" y="60" width="16" height="200" fill="url(#wipeEdge)"/>'
          f'<animateTransform attributeName="transform" type="translate" values="0 0;0 0;1500 0" keyTimes="0;.6;1" '
          f'dur="8s" begin="1.4s" repeatCount="indefinite" calcMode="spline" keySplines="0 0 1 1;.6 0 .4 1"/></g></g>')
    elif mode == "dots":
        # the key plate is printed in halftone dots that grow into solid ink, then breathe
        a(f'<use href="#name" fill="{DEEP}" transform="translate(-4 -3)" opacity="0.9"/>')
        a(f'<use href="#name" fill="{ACID}" transform="translate(6 5)"/>')
        a(f'<use href="#name" fill="url(#htName)"/>')
    elif mode == "sticker":
        # The name is a die-cut vinyl sticker rolled on along a diagonal: the fold line
        # travels from the top-left corner to the bottom-right one. Everything is built in
        # a 'fold frame' (origin at the name's centre, x axis = roll direction), where the
        # part not yet stuck is simply mirrored across x = s and shows its paper back.
        theta = 26                                   # roll direction, degrees below horizontal
        cx, cy = NAME_X, 172                         # centre of the sticker
        bx0, by0, bx1, by1 = 70, 112, 1116, 236      # sticker bounds incl. border + shadow
        c, sn = math.cos(math.radians(theta)), math.sin(math.radians(theta))
        proj = [(x - cx) * c + (y - cy) * sn for x in (bx0, bx1) for y in (by0, by1)]
        curl, lift = 54, 46
        s0, s1 = min(proj) - curl - 6, max(proj) + 6  # fold position before / after
        t0, dur = 0.3, 1.6
        idle_begin, idle_dur = t0 + dur + 2.5, 7.0
        ks = ".5 0 .25 1"
        frame = f"translate({cx} {cy}) rotate({theta})"
        unframe = f"rotate({-theta}) translate({-cx} {-cy})"

        def fold(attr, f, extra=""):
            """Intro roll-on + idle corner lift for an attribute that follows the fold s."""
            intro = (f'<animate{extra} attributeName="{attr}" values="{f(s0)};{f(s1)}" dur="{dur}s" begin="{t0}s" '
                     f'fill="freeze" calcMode="spline" keySplines="{ks}"/>')
            idle = (f'<animate{extra} attributeName="{attr}" values="{f(s1)};{f(s1)};{f(s1 - lift)};{f(s1 - lift)};{f(s1)}" '
                    f'keyTimes="0;.62;.74;.8;1" dur="{idle_dur}s" begin="{idle_begin}s" repeatCount="indefinite" '
                    f'calcMode="spline" keySplines="0 0 1 1;.4 0 .3 1;0 0 1 1;.5 0 .3 1"/>')
            return intro + idle

        def fold_tf(f):
            intro = (f'<animateTransform attributeName="transform" type="translate" values="{f(s0)} 0;{f(s1)} 0" dur="{dur}s" '
                     f'begin="{t0}s" fill="freeze" calcMode="spline" keySplines="{ks}"/>')
            idle = (f'<animateTransform attributeName="transform" type="translate" '
                    f'values="{f(s1)} 0;{f(s1)} 0;{f(s1 - lift)} 0;{f(s1 - lift)} 0;{f(s1)} 0" keyTimes="0;.62;.74;.8;1" '
                    f'dur="{idle_dur}s" begin="{idle_begin}s" repeatCount="indefinite" calcMode="spline" '
                    f'keySplines="0 0 1 1;.4 0 .3 1;0 0 1 1;.5 0 .3 1"/>')
            return intro + idle

        big = 900  # half-extent of the fold-frame rects
        a(f'<linearGradient id="curlGrad" x1="0" y1="0" x2="1" y2="0">'
          f'<stop offset="0" stop-color="#ffffff"/><stop offset="0.55" stop-color="{PAPER}"/>'
          f'<stop offset="0.85" stop-color="{LILAC}"/><stop offset="1" stop-color="{DEEP}"/></linearGradient>')
        a(f'<linearGradient id="crease" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{INK}" stop-opacity="0"/>'
          f'<stop offset="1" stop-color="{INK}" stop-opacity="0.5"/></linearGradient>')
        a(f'<linearGradient id="gloss" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
          f'<stop offset="0.5" stop-color="#fff" stop-opacity="0.75"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
        a(f'<clipPath id="dieClip"><use href="#name" stroke="#000" stroke-width="24" stroke-linejoin="round"/></clipPath>')
        # stuck region: everything behind the fold (fold-frame x < s)
        a(f'<clipPath id="stuck"><rect transform="{frame}" x="{-big}" y="{-big}" width="{s0 + big}" height="{2 * big}">'
          f'{fold("width", lambda v: f"{v + big:.1f}")}</rect></clipPath>')
        # mirrored silhouette of the lifted part (white in a mask)
        a(f'<mask id="curlMask" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}">'
          f'<g transform="{frame}"><g>{fold_tf(lambda v: f"{2 * v:.1f}")}<g transform="scale(-1 1) {unframe}">'
          f'<use href="#name" fill="#fff" stroke="#fff" stroke-width="24" stroke-linejoin="round"/></g></g></g></mask>')

        # stuck part: hard shadow, cream border, acid letters with ink outline
        a('<g clip-path="url(#stuck)">')
        a(f'<use href="#name" fill="{INK}" stroke="{INK}" stroke-width="24" stroke-linejoin="round" transform="translate(7 8)"/>')
        a(f'<use href="#name" fill="{PAPER}" stroke="{PAPER}" stroke-width="24" stroke-linejoin="round"/>')
        a(f'<use href="#name" fill="{ACID}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>')
        # shadow the curl casts on the vinyl just stuck
        a(f'<g clip-path="url(#dieClip)"><rect transform="{frame}" x="{s0 - curl - 30}" y="{-big}" width="30" height="{2 * big}" '
          f'fill="url(#crease)">{fold("x", lambda v: f"{v - curl - 30:.1f}")}</rect></g>')
        a('</g>')
        # the curl: a band just behind the fold, shaded like a rolled-over paper back,
        # cut to the mirrored sticker silhouette
        a(f'<g mask="url(#curlMask)"><rect transform="{frame}" x="{s0 - curl}" y="{-big}" width="{curl}" height="{2 * big}" '
          f'fill="url(#curlGrad)">{fold("x", lambda v: f"{v - curl:.1f}")}</rect></g>')
        # glossy vinyl sheen once it's down, then now and then
        a(f'<g clip-path="url(#dieClip)"><rect x="-300" y="60" width="150" height="220" fill="url(#gloss)" transform="skewX(-20)">'
          f'<animate attributeName="x" values="-300;1450" dur="1.1s" begin="{t0 + dur - 0.1}s;{t0 + dur + 6}s;{t0 + dur + 12}s;{t0 + dur + 18}s" '
          f'calcMode="spline" keySplines=".4 0 .6 1"/></rect></g>')
    else:  # roller
        # printed in by an ink roller: acid pass first, then the cream pass, then a slow sheen
        a('<clipPath id="rollA"><rect x="0" y="0" width="0" height="400">'
          '<animate attributeName="width" values="0;1200" dur="1.1s" begin="0.1s" fill="freeze" calcMode="spline" keySplines=".5 0 .2 1"/></rect></clipPath>')
        a('<clipPath id="rollB"><rect x="0" y="0" width="0" height="400">'
          '<animate attributeName="width" values="0;1200" dur="1.1s" begin="0.45s" fill="freeze" calcMode="spline" keySplines=".5 0 .2 1"/></rect></clipPath>')
        a(f'<g clip-path="url(#rollA)"><use href="#name" fill="{ACID}" transform="translate(6 5)"/></g>')
        a(f'<use href="#name" fill="{DEEP}" transform="translate(-4 -3)" opacity="0.9" clip-path="url(#rollB)"/>')
        a(f'<g clip-path="url(#rollB)"><use href="#name" fill="{PAPER}"/></g>')
        # roller edge rides along with the cream pass
        a(f'<rect x="-14" y="70" width="10" height="170" rx="5" fill="{ACID}" stroke="{INK}" stroke-width="2.5" opacity="0">'
          f'<animate attributeName="x" values="-14;1190" dur="1.1s" begin="0.45s" fill="freeze" calcMode="spline" keySplines=".5 0 .2 1"/>'
          f'<animate attributeName="opacity" values="1;1;0" keyTimes="0;.9;1" dur="1.1s" begin="0.45s" fill="freeze"/></rect>')
        a('<g clip-path="url(#nameClip)"><rect x="-300" y="60" width="180" height="200" fill="url(#sheen)" '
          'transform="skewX(-18)"><animate attributeName="x" values="-300;-300;1400" keyTimes="0;.55;1" dur="6s" '
          'begin="2s" repeatCount="indefinite"/></rect></g>')

    # bangs + sparkles
    slap = (lambda d: f' class="slap" style="animation-delay:{d}s"') if mode == "sticker" else (lambda d: "")
    a(f'<g{slap(2.05)}>' + bang(52, 118, 0.85, -14, 0) + '</g>')
    a(f'<g{slap(2.2)}>' + bang(80, 110, 0.68, 8, 0.25) + '</g>')
    for (x, y, r, f, d) in [(470, 92, 14, PAPER, 0), (760, 300, 12, ACID, .7), (210, 288, 16, PINK, 1.2),
                            (1150, 200, 12, PAPER, .4), (930, 76, 9, PINK, 1.6)]:
        a(sparkle(x, y, r, f, stroke=INK, delay=d, sw=2.2))

    # info row: pill + issue box
    a(f'<g transform="translate(408 258)">'
      f'<rect width="376" height="40" rx="20" fill="none" stroke="{PAPER}" stroke-width="2.5"/>'
      f'<text x="188" y="27" text-anchor="middle" font-family="Bungee" font-size="16" fill="{PAPER}">'
      f'PORTFOLIO <tspan fill="{ACID}">→</tspan> ENRICTECH.ART</text></g>')
    a(f'<g transform="translate(34 262)"><rect width="150" height="60" fill="none" stroke="{PAPER}" stroke-width="2"/>'
      f'<text class="mono" x="10" y="20" font-size="10" letter-spacing="1.5">VOL.02 · 2026</text>'
      f'{barcode(10, 28, 128, 24, color=PAPER)}</g>')
    # ticker band
    a(ticker(CH - 44, 44, "SHADERS ✦ REAL-TIME VFX ✦ UNITY TOOLING ✦ ", 560))

    # starburst seal, slapped over the ticker like a price sticker; the burst and its text
    # move together (a gentle rock) so the lettering never looks crooked against the spikes
    a(f'<g transform="translate(1078 300)"><g{slap(1.85)}><g class="rock">'
      f'<polygon points="{starburst(0, 0, 70, 16, seed=3, jitter=0.06, inner=0.7)}" '
      f'fill="{ACID}" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>'
      f'<g transform="rotate(-10)"><text y="-3" text-anchor="middle" font-family="Bowlby" font-size="17" fill="{INK}">TECH</text>'
      f'<text y="17" text-anchor="middle" font-family="Bowlby" font-size="17" fill="{INK}">ARTIST</text></g></g></g></g>')

    # print textures on top
    a('</g>')
    a(f'<rect x="1.5" y="1.5" width="{CW - 3}" height="{CH - 3}" rx="21" fill="none" stroke="{INK}" stroke-width="3"/>')
    a('</svg>')
    out.write_text("".join(o))
    print(out.name, mode, f"{out.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 2:          # python3 gen_poster_banner.py <mode> <out.svg>
        main(sys.argv[1], pathlib.Path(sys.argv[2]))
    else:
        main()
