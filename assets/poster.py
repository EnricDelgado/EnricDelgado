"""Shared 'graphic poster' style kit for the profile SVGs.

Risograph-ish palette, paper grain, halftone dots, stacked-outline type,
sparkle stars and sticker labels. Fonts are embedded as base64 so the SVGs
look the same everywhere (GitHub can't load web fonts inside an <img>).
"""
import base64, math, pathlib

HERE = pathlib.Path(__file__).resolve().parent
FONTS = HERE / "fonts"

# palette: violet base, high contrast, one loud accent
VIOLET = "#6527BE"   # base / main field
DEEP = "#3A1380"     # shadows, darker plate
INK = "#150A2B"      # near-black aubergine: outlines, small print
LILAC = "#C7B2FF"    # halftone tints, secondary fills
PAPER = "#FFF3E6"    # warm cream: type and highlights
ACID = "#D8FF3C"     # the accent: acid lime, used sparingly
PINK = "#FF6FC4"     # tiny secondary pop (sparkles, a dot here and there)
PALETTE = [("Violet", VIOLET), ("Deep", DEEP), ("Ink", INK), ("Lilac", LILAC),
           ("Paper", PAPER), ("Acid", ACID), ("Pink", PINK)]

MONO = "ui-monospace, 'SF Mono', Menlo, Consolas, 'Courier New', monospace"


# Glyphs every README asset may use. With fontTools installed (pip install fonttools brotli)
# the embedded fonts are cut down to these and stored as WOFF2, about a tenth of the size;
# without it the whole TTF is embedded, which still renders the same.
SUBSET_TEXT = "".join(chr(c) for c in range(0x20, 0x7F)) + "✦→↗←·•—–º№’‘“”×+★♥!?&"


import logging
logging.getLogger("fontTools").setLevel(logging.ERROR)


def _font_bytes(file):
    raw = (FONTS / file).read_bytes()
    try:
        import io
        from fontTools import subset
        from fontTools.ttLib import TTFont
    except ImportError:
        return raw, "truetype", "font/ttf"
    font = TTFont(io.BytesIO(raw))
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["kern", "liga"]
    sub = subset.Subsetter(opts)
    sub.populate(text=SUBSET_TEXT)
    sub.subset(font)
    out = io.BytesIO()
    font.flavor = "woff2"
    font.save(out)
    return out.getvalue(), "woff2", "font/woff2"


def font_face(name, file):
    raw, fmt, mime = _font_bytes(file)
    data = base64.b64encode(raw).decode()
    return f"@font-face{{font-family:'{name}';src:url(data:{mime};base64,{data}) format('{fmt}');}}"


def fonts_css(*which):
    files = {"Bowlby": "BowlbyOne-Regular.ttf", "Shrikhand": "Shrikhand-Latin.ttf", "Bungee": "Bungee-Regular.ttf"}
    return "".join(font_face(n, files[n]) for n in which)


def grain_defs(uid="g"):
    """Paper grain + misprint-y fibres. Use with grain_layer()."""
    return f'''
  <filter id="{uid}grain" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed="4" stitchTiles="stitch"/>
    <feColorMatrix values="0 0 0 0 0.11  0 0 0 0 0.12  0 0 0 0 0.22  0 0 0 -1.6 1.05"/>
  </filter>
  <filter id="{uid}rough" x="-5%" y="-5%" width="110%" height="110%">
    <feTurbulence type="fractalNoise" baseFrequency="0.04" numOctaves="2" seed="9" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="2.2"/>
  </filter>'''


def grain_layer(w, h, uid="g", opacity=0.22):
    return f'<rect width="{w}" height="{h}" filter="url(#{uid}grain)" opacity="{opacity}" style="mix-blend-mode:multiply"/>'


def stripes_defs(uid="s", color=INK, opacity=0.06, gap=14):
    return (f'<pattern id="{uid}stripes" width="{gap}" height="{gap}" patternUnits="userSpaceOnUse" patternTransform="rotate(-35)">'
            f'<rect width="2" height="{gap}" fill="{color}" fill-opacity="{opacity}"/></pattern>')


def halftone_defs(uid, color, cell=9, r=3.4):
    return (f'<pattern id="{uid}" width="{cell}" height="{cell}" patternUnits="userSpaceOnUse" patternTransform="rotate(18)">'
            f'<circle cx="{cell / 2}" cy="{cell / 2}" r="{r}" fill="{color}"/></pattern>')


def halftone_fade_mask(uid, cx, cy, r):
    """Radial mask so halftone dots fade out like a real screen print."""
    return (f'<radialGradient id="{uid}g" cx="{cx}" cy="{cy}" r="{r}" gradientUnits="userSpaceOnUse">'
            f'<stop offset="0" stop-color="#fff"/><stop offset="0.55" stop-color="#fff" stop-opacity="0.85"/>'
            f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
            f'<mask id="{uid}"><rect x="-2000" y="-2000" width="5000" height="5000" fill="url(#{uid}g)"/></mask>')


def sparkle(cx, cy, r, fill, stroke=INK, delay=0.0, dur=2.4, sw=2.5):
    """Four-point sparkle star that twinkles."""
    k = r * 0.22
    d = (f"M{cx},{cy - r} Q{cx + k},{cy - k} {cx + r},{cy} Q{cx + k},{cy + k} {cx},{cy + r} "
         f"Q{cx - k},{cy + k} {cx - r},{cy} Q{cx - k},{cy - k} {cx},{cy - r} Z")
    return (f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" '
            f'style="transform-box:fill-box;transform-origin:center;animation:twinkle {dur}s ease-in-out {delay}s infinite"/>')


def star5(cx, cy, r, inner=0.48, rot=-90):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * inner
        a = math.radians(rot + i * 36)
        pts.append(f"{cx + rr * math.cos(a):.1f},{cy + rr * math.sin(a):.1f}")
    return " ".join(pts)


def barcode(x, y, w, h, seed=7, color=INK):
    import random
    rnd = random.Random(seed)
    out, cx = [], x
    while cx < x + w:
        bw = rnd.choice((1, 1, 2, 3))
        if rnd.random() > 0.35:
            out.append(f'<rect x="{cx}" y="{y}" width="{bw}" height="{h}" fill="{color}"/>')
        cx += bw + rnd.choice((1, 2))
    return "".join(out)


def stacked_text(text_id, layers, dx, dy, face, extrude, ink=INK, sw=3, animate=True, begin=0.15):
    """Sweet-heart style type: N outlined copies stepping away from the face."""
    out = []
    for i in range(layers, 0, -1):
        tx, ty = dx * i, dy * i
        anim = (f'<animateTransform attributeName="transform" type="translate" from="0 0" to="{tx} {ty}" '
                f'dur="0.7s" begin="{begin + (layers - i) * 0.02:.2f}s" fill="freeze" calcMode="spline" keySplines=".2 .8 .2 1"/>'
                if animate else "")
        out.append(f'<use href="#{text_id}" fill="{extrude}" stroke="{ink}" stroke-width="{sw}" stroke-linejoin="round"'
                   f'{"" if animate else f" transform=translate({tx},{ty})"}>{anim}</use>')
    out.append(f'<use href="#{text_id}" fill="{face}" stroke="{ink}" stroke-width="{sw}" stroke-linejoin="round"/>')
    return "".join(out)


BASE_CSS = """
  @keyframes twinkle { 0%,100% { transform: scale(1) rotate(0deg); } 50% { transform: scale(.55) rotate(20deg); } }
  @keyframes wobble { 0%,100% { transform: rotate(-6deg); } 50% { transform: rotate(-2deg); } }
  @keyframes drift { from { transform: translateX(0); } to { transform: translateX(-120px); } }
  @media (prefers-reduced-motion: reduce) { * { animation: none !important; } }
"""

# Shared sticker motion: .slap lands a sticker on load (set animation-delay inline),
# .idle is a slow wobble for things at rest, .hop a small periodic jump.
STICKER_CSS = """
  @keyframes slapIn { 0% { opacity: 0; transform: scale(1.45) rotate(-9deg); } 55% { opacity: 1; transform: scale(.94) rotate(1.5deg); } 100% { opacity: 1; transform: none; } }
  .slap { transform-box: fill-box; transform-origin: center; animation: slapIn .55s cubic-bezier(.3,1.3,.5,1) both; }
  @keyframes idle { 0%,100% { transform: rotate(-1.2deg) translateY(0); } 50% { transform: rotate(1.2deg) translateY(-4px); } }
  .idle { transform-box: fill-box; transform-origin: center; animation: idle 5.5s ease-in-out infinite; }
  @keyframes hop { 0%,82%,100% { transform: translateY(0); } 88% { transform: translateY(-7px); } 94% { transform: translateY(1px); } }
  .hop { animation: hop 3.6s ease-in-out infinite; }
"""
