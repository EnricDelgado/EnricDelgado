"""Side-project stickers for the profile README (assets/projects/slot-N.svg).

Usage:  GITHUB_TOKEN=... python3 assets/gen_projects.py
Locally it falls back to `gh auth token`; in CI it runs daily from
.github/workflows/profile.yml with the workflow's own token.

Takes the account's public, non-fork repositories, most recently pushed first,
skips the profile repo itself and anything in EXCLUDE, draws one sticker per repo
and rewrites the README block between the PROJECTS markers so each sticker links
to its repo. Only public repository names, descriptions and languages are used.
"""
import datetime as dt
import html
import json
import os
import pathlib
import re
import subprocess
import sys
import textwrap
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from poster import *  # noqa: E402,F401,F403

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "projects"
README = ROOT / "README.md"
LOGIN = os.environ.get("PROFILE_LOGIN") or os.environ.get("GITHUB_REPOSITORY_OWNER") or "EnricDelgado"
COUNT = 6
EXCLUDE = re.compile(r"tripledot", re.I)   # keep employer-related repos off the personal page
START, END = "<!-- PROJECTS:START -->", "<!-- PROJECTS:END -->"
W, H = 400, 210

QUERY = """
query($login: String!) { user(login: $login) {
  repositories(ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false, first: 30,
               orderBy: {field: PUSHED_AT, direction: DESC}) {
    nodes { name description url stargazerCount pushedAt primaryLanguage { name } }
  }
} }"""


def token():
    t = os.environ.get("GITHUB_TOKEN")
    if t:
        return t
    return subprocess.check_output(["gh", "auth", "token"], text=True).strip()


def fetch():
    body = json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode()
    req = urllib.request.Request("https://api.github.com/graphql", data=body,
                                 headers={"Authorization": f"bearer {token()}", "User-Agent": "profile-projects"})
    with urllib.request.urlopen(req) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit(data["errors"])
    repos = data["data"]["user"]["repositories"]["nodes"]
    return [r for r in repos if r["name"].lower() != LOGIN.lower() and not EXCLUDE.search(r["name"])][:COUNT]


def pretty(name):
    """StyleMatchLite -> STYLE MATCH LITE, tech-artist-toolbox -> TECH ARTIST TOOLBOX."""
    name = re.sub(r"[-_]+", " ", name)
    name = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", name)
    return name.upper().strip()


def esc(t):
    return html.escape(t, quote=True)


def card(i, repo):
    fill = [PAPER, ACID, LILAC, PINK, PAPER, ACID][i % 6]
    rot = (-1.4, 1.1, -0.9, 1.3, -1.1, 0.8)[i % 6]
    title = pretty(repo["name"])
    tw = min(len(title) * 15.5, W - 120)
    lang = (repo["primaryLanguage"] or {}).get("name") or "MISC"
    gw = len(lang) * 8.4 + 22
    pushed = dt.date.fromisoformat(repo["pushedAt"][:10]).strftime("%b %Y").upper()
    desc = (repo["description"] or "").strip() or "Open the repo to see what's inside."
    lines = textwrap.wrap(desc.upper(), 42)[:2]
    if len(textwrap.wrap(desc.upper(), 42)) > 2:
        lines[-1] = lines[-1][:39].rstrip() + "…"
    stars = repo["stargazerCount"]
    desc_svg = "".join(f'<text x="34" y="{128 + k * 17}" font-family="{MONO}" font-size="11" font-weight="700" '
                       f'fill="{DEEP}" letter-spacing=".4">{esc(l)}</text>' for k, l in enumerate(lines))
    star_svg = (f'<g transform="translate({W - 74} 160)"><polygon points="{star5(0, 0, 9, 0.46)}" fill="{ACID}" stroke="{INK}" stroke-width="2"/>'
                f'<text x="14" y="5" font-family="{MONO}" font-size="12" font-weight="800" fill="{INK}">{stars}</text></g>') if stars else ""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{esc(title.title())}: {esc(desc)}">
<defs><style>{fonts_css("Bowlby")}{BASE_CSS}{STICKER_CSS}</style>{halftone_defs("dots", INK, 8, 2.4)}
{halftone_fade_mask("fade", W - 20, 14, 170)}</defs>
<g class="slap" style="animation-delay:{.1 + i * .08:.2f}s"><g transform="rotate({rot} {W / 2} {H / 2})"><g class="idle" style="animation-delay:{-i * .8:.1f}s">
  <rect x="17" y="18" width="{W - 30}" height="{H - 30}" rx="16" fill="{INK}"/>
  <rect x="10" y="10" width="{W - 30}" height="{H - 30}" rx="16" fill="{fill}" stroke="{INK}" stroke-width="3"/>
  <rect x="10" y="10" width="{W - 30}" height="{H - 30}" rx="16" fill="url(#dots)" opacity=".18" mask="url(#fade)"/>
  <circle cx="46" cy="52" r="20" fill="{VIOLET}" stroke="{INK}" stroke-width="3"/>
  <text x="46" y="59" text-anchor="middle" font-family="Bowlby" font-size="16" fill="{PAPER}">{i + 1:02d}</text>
  <text x="78" y="50" font-family="{MONO}" font-size="10.5" font-weight="800" fill="{DEEP}" letter-spacing="1.2">SIDE PROJECT · UPDATED {pushed}</text>
  <text x="78" y="78" font-family="Bowlby" font-size="22" fill="{INK}" textLength="{tw:.0f}" lengthAdjust="spacingAndGlyphs">{esc(title)}</text>
  <rect x="32" y="98" width="{W - 82}" height="2" fill="{INK}" opacity=".25"/>
  {desc_svg}
  <rect x="34" y="150" width="{gw:.0f}" height="22" rx="11" fill="{INK}"/>
  <text x="{34 + gw / 2:.0f}" y="165" text-anchor="middle" font-family="{MONO}" font-size="11" font-weight="800" fill="{ACID}" letter-spacing="1">{esc(lang.upper())}</text>
  {star_svg}
  <text x="{W - 40}" y="168" text-anchor="end" font-family="Bowlby" font-size="18" fill="{INK}">↗</text>
</g></g></g>
</svg>'''


def readme_block(repos):
    cells = [f'    <td align="center" width="33%"><a href="{r["url"]}"><img src="./assets/projects/slot-{i + 1}.svg" '
             f'alt="{esc(r["name"])}: {esc(r["description"] or "side project")}" width="100%" /></a></td>' for i, r in enumerate(repos)]
    rows = ["  <tr>\n" + "\n".join(cells[k:k + 3]) + "\n  </tr>" for k in range(0, len(cells), 3)]
    return f"{START}\n<table>\n" + "\n".join(rows) + f"\n</table>\n{END}"


if __name__ == "__main__":
    repos = fetch()
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("slot-*.svg"):
        old.unlink()
    for i, r in enumerate(repos):
        (OUT / f"slot-{i + 1}.svg").write_text(card(i, r))
        print(f"assets/projects/slot-{i + 1}.svg  {r['name']}")
    text = README.read_text()
    if START in text and END in text:
        a, b = text.index(START), text.index(END) + len(END)
        README.write_text(text[:a] + readme_block(repos) + text[b:])
        print("README projects block updated")
    else:
        print(f"README has no {START} / {END} markers; block not written")
