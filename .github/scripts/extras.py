"""Extra animated panels for the profile.

Everything here is generated from text: no photos, no base64, no network calls
while rendering, so the whole set stays tiny and the workflow can rebuild the
trainer card from live GitHub stats once a day.

    python3 build/extras.py --out build/extras          # local preview data
    python3 build/extras.py --ci --out .                # real stats + hero patch
"""
import argparse
import json
import os
import random
import re
import string
import urllib.request

BG = "#0d0e16"
INK = "#eef0ff"
MUTED = "#8b90ab"
DIM = "#5d6280"
CYAN = "#22d3ee"
VIOLET = "#a78bfa"
PINK = "#f472b6"
GREEN = "#7ee787"

SPRITE_COLORS = {
    "k": "#0b0c14", "R": "#e5383b", "S": "#f2c49b", "W": "#f4f4f8",
    "B": "#2b4c7e", "D": "#1b2a41",
}
FRAME_A = [
    "....kkkkkk....",
    "...kRRRRRRk...",
    "..kRRRRRRRRk..",
    "..kSSSSSSSSk..",
    "..kSkSSSSkSk..",
    "..kSSSSSSSSk..",
    "...kSSSSSSk...",
    "..kWWWWWWWWk..",
    ".kWWkWWWWkWWk.",
    ".kSWWWWWWWSk..",
    "..kWWWWWWWWk..",
    "..kBBBBBBBBk..",
    "..kBBk..kBBk..",
    "..kBBk..kBBk..",
    ".kDDDk..kDDDk.",
    ".kkkkk..kkkkk.",
]
FRAME_B = FRAME_A[:12] + [
    "..kBBk..kBBk..",
    ".kBBk....kBBk.",
    ".kDDk....kDDk.",
    "kkkkk....kkkkk",
]

CSS = """
.rise{animation:rise .9s cubic-bezier(.22,.9,.24,1) both}
@keyframes rise{from{opacity:0;transform:translateY(20px)}to{opacity:1;transform:translateY(0)}}
.d1{animation-delay:.08s}.d2{animation-delay:.2s}.d3{animation-delay:.32s}.d4{animation-delay:.44s}
.d5{animation-delay:.56s}
.sprA{animation:blinkA .4s steps(1) infinite}
.sprB{animation:blinkB .4s steps(1) infinite}
@keyframes blinkA{0%,49%{opacity:1}50%,100%{opacity:0}}
@keyframes blinkB{0%,49%{opacity:0}50%,100%{opacity:1}}
.walk{animation:walk 16s linear infinite}
@keyframes walk{from{transform:translateX(0)}to{transform:translateX(940px)}}
.bob{animation:bob .4s steps(1) infinite}
@keyframes bob{0%,49%{transform:translateY(0)}50%,100%{transform:translateY(-2px)}}
.grow{transform-box:fill-box;transform-origin:left center;animation:grow 1.6s cubic-bezier(.2,.8,.2,1) both}
@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
.pulse{animation:pulse 2.6s ease-in-out infinite}
@keyframes pulse{0%,100%{opacity:.35}50%{opacity:1}}
.spin{animation:spin 18s linear infinite;transform-box:fill-box;transform-origin:center}
@keyframes spin{to{transform:rotate(360deg)}}
"""


def svg(w, h, title, body):
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" '
        'role="img" aria-label="%s"><title>%s</title>'
        "<defs><style>%s</style>"
        '<linearGradient id="x-aur" x1="0" y1="0" x2="1" y2="0.4">'
        '<stop offset="0" stop-color="%s"/><stop offset="0.55" stop-color="%s"/>'
        '<stop offset="1" stop-color="%s"/></linearGradient>'
        '<radialGradient id="x-bg" cx="16%%" cy="-10%%" r="95%%">'
        '<stop offset="0" stop-color="#191a2c"/><stop offset="60%%" stop-color="#101120"/>'
        '<stop offset="100%%" stop-color="#0b0c14"/></radialGradient>'
        '<pattern id="x-dots" width="18" height="18" patternUnits="userSpaceOnUse">'
        '<circle cx="1.4" cy="1.4" r="1.1" fill="#ffffff" fill-opacity="0.05"/></pattern>'
        "</defs>"
        '<rect width="%d" height="%d" fill="%s"/>'
        '<rect width="%d" height="%d" fill="url(#x-bg)"/>'
        '<rect width="%d" height="%d" fill="url(#x-dots)"/>'
        '<rect x="0.75" y="0.75" width="%d" height="%d" rx="26" fill="none" '
        'stroke="url(#x-aur)" stroke-opacity="0.45" stroke-width="1.5"/>%s</svg>'
    ) % (w, h, w, h, title, title, CSS, CYAN, VIOLET, PINK,
         w, h, BG, w, h, w, h, w - 1.5, h - 1.5, body)


def sprite(frame, x, y, cell=3):
    out = []
    for r, row in enumerate(frame):
        for c, ch in enumerate(row):
            if ch == ".":
                continue
            out.append('<rect x="%.1f" y="%.1f" width="%d" height="%d" fill="%s"/>'
                       % (x + c * cell, y + r * cell, cell, cell, SPRITE_COLORS[ch]))
    return "".join(out)


def pokeball(cx, cy, r):
    return (
        '<circle cx="%d" cy="%d" r="%d" fill="#f4f4f8"/>'
        '<path d="M%d %d a%d %d 0 0 1 %d 0 z" fill="#e5383b"/>'
        '<rect x="%d" y="%d" width="%d" height="%d" fill="#101120"/>'
        '<circle cx="%d" cy="%d" r="%d" fill="#f4f4f8" stroke="#101120" stroke-width="%d"/>'
        % (cx, cy, r, cx - r, cy, r, r, 2 * r, cx - r, cy - 1, 2 * r, 2, cx, cy,
           max(2, r // 3), max(1, r // 6))
    )


def label(x, y, text, color=CYAN, size=10, ls=2.6):
    return ('<text x="%d" y="%d" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" '
            'font-size="%d" letter-spacing="%.1f" fill="%s">%s</text>'
            % (x, y, size, ls, color, text))


def heading(x, y, text, size=26):
    return ('<text x="%d" y="%d" font-family="Outfit,Segoe UI,Helvetica,Arial,sans-serif" '
            'font-size="%d" font-weight="700" fill="%s">%s</text>' % (x, y, size, INK, text))


# ------------------------------------------------------------------ sprite strip
def sprite_strip():
    b = [label(40, 34, "TRAINER ON THE MOVE"),
         '<text x="40" y="62" font-family="Outfit,Segoe UI,Helvetica,Arial,sans-serif" '
         'font-size="20" font-weight="600" fill="%s">Walking to the next commit</text>' % INK,
         '<line x1="40" y1="116" x2="1080" y2="116" stroke="#ffffff14" stroke-width="1"/>']
    for i in range(24):
        x = 40 + i * 45
        b.append('<circle cx="%d" cy="116" r="1.4" fill="#ffffff20"/>' % x)
    b.append('<g class="walk"><g class="bob">'
             '<g class="sprA">%s</g><g class="sprB">%s</g></g></g>'
             % (sprite(FRAME_A, 40, 68), sprite(FRAME_B, 40, 68)))
    for i in range(7):
        b.append('<circle cx="%d" cy="%d" r="3.4" fill="#e5383b" class="pulse" '
                 'style="animation-delay:%.1fs"/>' % (150 + i * 130, 110 - (i % 3) * 5, i * 0.35))
    return svg(1120, 150, "Trainer walking strip", "".join(b))


# ------------------------------------------------------------------ starters
STARTERS = [
    ("Projects", "CampusConnect", "college app + AI assistant",
     "https://github.com/Aryannn023/CampusConnect", CYAN),
    ("Read the code", "Aryannn023", "this profile, five hand-built SVGs",
     "https://github.com/Aryannn023/Aryannn023", VIOLET),
    ("Say hi", "Instagram", "@aryan.aws",
     "https://www.instagram.com/aryan.aws", PINK),
]


def starters():
    b = [label(40, 46, "CHOOSE YOUR STARTER"),
         '<text x="40" y="82" font-family="Outfit,Segoe UI,Helvetica,Arial,sans-serif" '
         'font-size="26" font-weight="700" fill="%s">Three doors, pick one</text>' % INK]
    for i, (kicker, title, sub, url, color) in enumerate(STARTERS):
        x = 40 + i * 352
        b.append(
            '<g class="rise d%d"><a href="%s" target="_blank" rel="noopener">'
            '<rect x="%d" y="110" width="320" height="150" rx="20" fill="#ffffff08" '
            'stroke="#ffffff12"/>'
            '<rect x="%d" y="110" width="320" height="3" rx="1.5" fill="%s" fill-opacity="0.8"/>'
            '<g class="spin">%s</g>'
            '<text x="%d" y="188" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" '
            'font-size="9.5" letter-spacing="2" fill="%s">%s</text>'
            '<text x="%d" y="216" font-family="Outfit,Segoe UI,Helvetica,Arial,sans-serif" '
            'font-size="19" font-weight="700" fill="%s">%s</text>'
            '<text x="%d" y="238" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" '
            'font-size="10.5" fill="%s">%s</text></a></g>'
            % (i + 1, url, x, x, color, pokeball(x + 274, 158, 26),
               x + 24, color, kicker.upper(), x + 24, INK, title, x + 24, MUTED, sub))
    return svg(1120, 290, "Choose your starter", "".join(b))


# ------------------------------------------------------------------ skills
SKILLS = [("Frontend", 92, CYAN), ("UI / motion", 85, VIOLET),
          ("AI APIs", 78, PINK), ("Python", 72, GREEN), ("Backend", 62, "#f9a03f")]


def skills():
    b = [label(40, 46, "SKILL METERS"),
         '<text x="40" y="82" font-family="Outfit,Segoe UI,Helvetica,Arial,sans-serif" '
         'font-size="26" font-weight="700" fill="%s">What I reach for first</text>' % INK]
    for i, (name, val, color) in enumerate(SKILLS):
        y = 124 + i * 42
        b.append('<text x="40" y="%d" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" '
                 'font-size="12.5" fill="%s">%s</text>' % (y, MUTED, name))
        b.append('<rect x="220" y="%d" width="700" height="10" rx="5" fill="#ffffff10"/>'
                 % (y - 10))
        b.append('<rect class="grow" x="220" y="%d" width="%d" height="10" rx="5" fill="%s" '
                 'fill-opacity="0.9" style="animation-delay:%.2fs"/>'
                 % (y - 10, int(val / 100 * 700), color, 0.2 + i * 0.12))
        b.append('<text x="940" y="%d" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" '
                 'font-size="12" fill="%s">%d%%</text>' % (y, color, val))
    return svg(1120, 330, "Skill meters", "".join(b))


# ------------------------------------------------------------------ trainer card
def trainer_card(stats):
    shiny = stats.get("shiny", False)
    accent = "#f7d154" if shiny else CYAN
    level = stats["level"]
    b = [label(40, 46, "TRAINER CARD" + ("  &#9733; SHINY" if shiny else ""), accent),
         '<text x="40" y="84" font-family="Outfit,Segoe UI,Helvetica,Arial,sans-serif" '
         'font-size="26" font-weight="700" fill="%s">Aryan Sonkar</text>' % INK,
         sprite(FRAME_A, 50, 116, cell=6),
         '<text x="48" y="316" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" '
         'font-size="10" letter-spacing="1.6" fill="%s">TRAINER ID 023</text>' % DIM]
    cells = [("REPOS", stats["repos"]), ("STARS", stats["stars"]),
             ("FOLLOWERS", stats["followers"]), ("PROJECTS", stats["projects"])]
    for i, (name, val) in enumerate(cells):
        x = 260 + i * 210
        b.append('<rect class="rise d%d" x="%d" y="118" width="190" height="104" rx="18" '
                 'fill="#ffffff07" stroke="#ffffff12"/>' % (i + 1, x))
        b.append(label(x + 18, 146, name, DIM, 8.5, 1.8))
        b.append('<text x="%d" y="198" font-family="Outfit,Segoe UI,Helvetica,Arial,sans-serif" '
                 'font-size="36" font-weight="800" fill="%s">%s</text>' % (x + 18, accent, val))
    b.append('<rect class="rise d4" x="260" y="240" width="820" height="96" rx="18" '
             'fill="url(#x-aur)" fill-opacity="0.09" stroke="#ffffff14"/>')
    b.append(label(282, 268, "TRAINER LEVEL %d" % level, accent, 9, 2.2))
    b.append('<rect x="282" y="282" width="776" height="10" rx="5" fill="#ffffff12"/>')
    b.append('<rect class="grow" x="282" y="282" width="%d" height="10" rx="5" fill="%s" '
             'style="animation-delay:.3s"/>' % (int(776 * stats["xp"]), accent))
    b.append('<text x="282" y="316" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" '
             'font-size="10.5" fill="%s">%s%% XP to level %d &#183; rebuilt from live GitHub '
             'stats every night</text>' % (MUTED, int(stats["xp"] * 100), level + 1))
    return svg(1120, 360, "Trainer card", "".join(b))


# ------------------------------------------------------------------ hero patch
TW_MARK = "<!-- typewriter-role -->"


def typewriter_hero(path):
    s = open(path, encoding="utf-8").read()
    if TW_MARK in s:
        print("hero already has the typewriter")
        return False
    pattern = re.compile(r'<text class="m" x="72" y="256"[\s\S]*?</text>')
    matches = list(pattern.finditer(s))
    if not matches:
        raise SystemExit("hero: role line not found")

    role = "Frontend Developer"
    letters = "".join(
        '<tspan fill="url(#h-aur)" opacity="0" style="animation:tw-in .01s both;'
        'animation-delay:%.2fs">%s</tspan>' % (0.25 + i * 0.055, ch if ch != " " else "&#160;")
        for i, ch in enumerate(role))
    caret = ('<tspan fill="#22d3ee" opacity="0" style="animation:tw-caret 1s steps(1) infinite;'
             'animation-delay:1.35s">&#9612;</tspan>')
    new = ('<text class="m" x="72" y="256" font-size="15">%s%s</text>%s' % (letters, caret, TW_MARK))

    parts, last = [], 0
    for i, m in enumerate(matches):
        parts.append(s[last:m.start()])
        if i == 0:
            parts.append(new)
        last = m.end()
    parts.append(s[last:])
    s = "".join(parts)

    css = ("@keyframes tw-in{from{opacity:0}to{opacity:1}}"
           "@keyframes tw-caret{0%,49%{opacity:1}50%,100%{opacity:0}}")
    if "@keyframes tw-in" not in s:
        s = s.replace("</style>", css + "</style>", 1)

    import xml.dom.minidom
    xml.dom.minidom.parseString(s.encode())
    open(path, "w", encoding="utf-8").write(s)
    print("hero patched:", path, len(s))
    return True


# ------------------------------------------------------------------ stats
def fetch_stats(user, token=None):
    def get(url):
        req = urllib.request.Request(url, headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "profile-extras",
            **({"Authorization": "Bearer " + token} if token else {}),
        })
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.load(r)

    prof = get("https://api.github.com/users/%s" % user)
    repos = get("https://api.github.com/users/%s/repos?per_page=100" % user)
    stars = sum(r.get("stargazers_count", 0) for r in repos)
    owned = [r for r in repos if not r.get("fork")]
    score = prof["public_repos"] * 40 + stars * 25 + prof["followers"] * 60
    level = 1 + score // 400
    return {
        "repos": prof["public_repos"], "stars": stars,
        "followers": prof["followers"], "projects": len(owned),
        "level": level, "xp": round((score % 400) / 400, 2),
        "shiny": random.random() < 0.12,
    }


SAMPLE = {"repos": 2, "stars": 0, "followers": 0, "projects": 2,
          "level": 1, "xp": 0.42, "shiny": False}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="build/extras")
    ap.add_argument("--ci", action="store_true")
    ap.add_argument("--user", default="Aryannn023")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    stats = fetch_stats(args.user, os.environ.get("GITHUB_TOKEN")) if args.ci else SAMPLE
    print("stats", stats)

    files = {
        "sprite-walk.svg": sprite_strip(),
        "starters.svg": starters(),
        "skills.svg": skills(),
        "trainer-card.svg": trainer_card(stats),
    }
    for name, data in files.items():
        p = os.path.join(args.out, name)
        open(p, "w", encoding="utf-8").write(data)
        print(name, len(data))

    if args.ci:
        typewriter_hero(os.path.join(args.out, "hero.svg"))


if __name__ == "__main__":
    main()
