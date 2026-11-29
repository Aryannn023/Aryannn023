"""Builds team.svg from the official Pokemon artwork.

Artwork is fetched once at build time (GitHub Actions) and inlined as base64, so
the committed SVG needs no network to render. Art is (c) Nintendo / Game Freak,
served by the community PokeAPI sprites repo - fan use only.
"""
import base64
import io
import os
import urllib.request

from PIL import Image

OUT = "team.svg"
SPRITE = ("https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/"
          "pokemon/other/official-artwork/%d.png")

BG = "#0d0e16"
INK = "#eef0ff"
DIM = "#5d6280"

# (pokedex id, name, type, accent)
TEAM = [
    (25, "Pikachu", "ELECTRIC", "#f7d154"),
    (3, "Venusaur", "GRASS", "#6fbf5b"),
    (6, "Charizard", "FIRE", "#f0883e"),
    (9, "Blastoise", "WATER", "#74b9e8"),
]

CSS = """
.rise{animation:rise .9s cubic-bezier(.22,.9,.24,1) both}
@keyframes rise{from{opacity:0;transform:translateY(18px)}to{opacity:1;transform:translateY(0)}}
.d1{animation-delay:.06s}.d2{animation-delay:.18s}.d3{animation-delay:.3s}.d4{animation-delay:.42s}
.idle{animation:idle 3.4s ease-in-out infinite}
@keyframes idle{0%,100%{transform:translateY(0)}50%{transform:translateY(-7px)}}
.glow{animation:glow 3.6s ease-in-out infinite}
@keyframes glow{0%,100%{opacity:.2}50%{opacity:.5}}
.spark{animation:spark 2.8s ease-in-out infinite}
@keyframes spark{0%,100%{opacity:0;transform:translateY(0)}40%{opacity:1;transform:translateY(-7px)}}
"""


def artwork(pid, box=118):
    """Fetch the official artwork, trim it and inline it as base64 PNG."""
    with urllib.request.urlopen(SPRITE % pid, timeout=30) as r:
        data = r.read()
    im = Image.open(io.BytesIO(data)).convert("RGBA")
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    s = min(box / im.width, box / im.height)
    im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))),
                   Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode(), im.size


def pokeball(cx, cy, r, color="#ffffff"):
    return ('<circle cx="%d" cy="%d" r="%d" fill="none" stroke="%s" stroke-opacity="0.16" '
            'stroke-width="2"/>'
            '<path d="M%d %d a%d %d 0 0 1 %d 0" fill="none" stroke="%s" stroke-opacity="0.2" '
            'stroke-width="2"/>'
            '<circle cx="%d" cy="%d" r="%d" fill="none" stroke="%s" stroke-opacity="0.2" '
            'stroke-width="2"/>'
            % (cx, cy, r, color, cx - r, cy, r, r, 2 * r, color, cx, cy, max(3, r // 4), color))


body = [
    '<text x="40" y="44" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="10" '
    'letter-spacing="2.6" fill="#22d3ee">MY TEAM</text>',
    '<text x="40" y="80" font-family="Outfit,Segoe UI,Helvetica,Arial,sans-serif" font-size="26" '
    'font-weight="700" fill="%s">Fully evolved &#8212; and still counting</text>' % INK,
]

total = 0
for i, (pid, name, kind, color) in enumerate(TEAM):
    x = 40 + i * 264
    cx = x + 124
    href, (w, h) = artwork(pid)
    total += len(href)
    body.append('<g class="rise d%d">' % (i + 1))
    body.append('<rect x="%d" y="104" width="248" height="166" rx="20" fill="#ffffff08" '
                'stroke="#ffffff12"/>' % x)
    body.append('<rect x="%d" y="104" width="248" height="3" rx="1.5" fill="%s" '
                'fill-opacity="0.75"/>' % (x, color))
    body.append('<g class="glow">%s</g>' % pokeball(cx, 166, 62, color))
    body.append('<g class="idle" style="animation-delay:%.2fs">'
                '<image x="%d" y="%d" width="%d" height="%d" xlink:href="%s"/></g>'
                % (i * 0.4, round(cx - w / 2), round(166 - h / 2), w, h, href))
    body.append('<circle cx="%d" cy="126" r="2" fill="%s" class="spark" '
                'style="animation-delay:%.2fs"/>' % (cx + 48, color, i * 0.6))
    body.append('<circle cx="%d" cy="206" r="1.6" fill="%s" class="spark" '
                'style="animation-delay:%.2fs"/>' % (cx - 54, color, i * 0.6 + 1.1))
    body.append('<text x="%d" y="232" text-anchor="middle" '
                'font-family="Outfit,Segoe UI,Helvetica,Arial,sans-serif" font-size="16" '
                'font-weight="600" fill="%s">%s</text>' % (cx, INK, name))
    body.append('<text x="%d" y="252" text-anchor="middle" '
                'font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="8.5" '
                'letter-spacing="1.8" fill="%s">%s</text>' % (cx, color, kind))
    body.append("</g>")

body.append('<text x="40" y="292" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" '
            'font-size="10" fill="%s">// two slots open &#8212; taking suggestions</text>' % DIM)

svg = (
    '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
    'width="1120" height="320" viewBox="0 0 1120 320" role="img" '
    'aria-label="My Pokemon team: Pikachu, Venusaur, Charizard and Blastoise">'
    '<title>My Pokemon team</title>'
    "<defs><style>%s</style>"
    '<radialGradient id="t-bg" cx="16%%" cy="-10%%" r="95%%">'
    '<stop offset="0" stop-color="#191a2c"/><stop offset="60%%" stop-color="#101120"/>'
    '<stop offset="100%%" stop-color="#0b0c14"/></radialGradient>'
    '<pattern id="t-dots" width="18" height="18" patternUnits="userSpaceOnUse">'
    '<circle cx="1.4" cy="1.4" r="1.1" fill="#ffffff" fill-opacity="0.05"/></pattern>'
    '<linearGradient id="t-edge" x1="0" y1="0" x2="1" y2="0.4">'
    '<stop offset="0" stop-color="#22d3ee"/><stop offset="0.55" stop-color="#a78bfa"/>'
    '<stop offset="1" stop-color="#f472b6"/></linearGradient></defs>'
    '<rect width="1120" height="320" fill="%s"/>'
    '<rect width="1120" height="320" fill="url(#t-bg)"/>'
    '<rect width="1120" height="320" fill="url(#t-dots)"/>'
    '<rect x="0.75" y="0.75" width="1118.5" height="308.5" rx="26" fill="none" '
    'stroke="url(#t-edge)" stroke-opacity="0.45" stroke-width="1.5"/>%s</svg>'
) % (CSS, BG, "".join(body))

open(OUT, "w", encoding="utf-8").write(svg)
print(OUT, len(svg), "bytes, art", total, "bytes")
