"""Build the profile README and its images from content.toml.

Everything a visitor sees comes from content.toml: the hero, the thesis, the two
tracks, every card, the library tables, the drafts and the contact line.
Edit content.toml, then run:  python3 scripts/build_readme.py
(The GitHub workflow in .github/workflows/build-readme.yml runs it on every push.)

No third-party packages. Needs Python 3.11 or newer for tomllib.
The SVGs use system fonts only, carry their own CSS animation, and stop moving
for visitors who have reduced motion set.
"""
import os, sys, textwrap, html, tomllib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets")
os.makedirs(OUT, exist_ok=True)
C = tomllib.load(open(os.path.join(ROOT, "content.toml"), "rb"))
PROBLEMS = []

FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
BG, EDGE, INK, BODY, MUTED = "#0f172a", "#243049", "#ffffff", "#cbd5e1", "#94a3b8"
BLUE, SKY, AMBER, GREEN = "#2f6fed", "#8db4ff", "#f5b041", "#5fd39a"

BASE_CSS = f"""
text{{font-family:{FONT}}}
.lbl{{font-size:11.5px;font-weight:700;letter-spacing:.12em;fill:{SKY}}}
.q{{font-size:22px;font-weight:700;fill:{INK};letter-spacing:-.01em}}
.b{{font-size:14.5px;fill:{BODY}}}
.p{{font-size:12px;fill:{MUTED}}}
.btn{{font-size:13.5px;font-weight:700;fill:#fff}}
.s{{fill:none;stroke-linecap:round;stroke-linejoin:round}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
"""

def lines(text, width):
    """Wrap text. A " | " in the text forces a line break at that point."""
    if "|" in text:
        return [part.strip() for part in text.split("|")]
    return textwrap.wrap(text, width=width, break_long_words=False)

def plain(text):
    return " ".join(part.strip() for part in text.split("|"))

def tspans(x, y, rows, lh, cls):
    out = [f'<text class="{cls}" x="{x}" y="{y}">']
    for i, r in enumerate(rows):
        out.append(f'<tspan x="{x}" dy="{0 if i == 0 else lh}">{html.escape(r)}</tspan>')
    out.append("</text>")
    return "".join(out)

ICONS = {}

# 1 Forgetting: one memory block fades out, a check confirms it.
ICONS["forgetting"] = (f"""
@keyframes fade{{0%,25%{{opacity:1}}45%,85%{{opacity:.12}}100%{{opacity:1}}}}
@keyframes tick{{0%,45%{{stroke-dashoffset:26}}60%,88%{{stroke-dashoffset:0}}100%{{stroke-dashoffset:26}}}}
.gone{{animation:fade 5s ease-in-out infinite}}
.tick{{stroke-dasharray:26;animation:tick 5s ease-in-out infinite}}
""", f"""
<rect x="0" y="20" width="20" height="20" rx="5" fill="{BLUE}"/>
<rect x="28" y="20" width="20" height="20" rx="5" fill="{BLUE}"/>
<rect class="gone" x="56" y="20" width="20" height="20" rx="5" fill="{SKY}"/>
<rect x="56" y="20" width="20" height="20" rx="5" fill="none" stroke="{EDGE}" stroke-dasharray="3 3"/>
<path class="s tick" d="M90 31l7 7 13-15" stroke="{GREEN}" stroke-width="3"/>
""")

# 2 Discovery: three sources, one disagrees.
ICONS["discovery"] = (f"""
@keyframes warn{{0%,40%{{fill:{BLUE}}}55%,90%{{fill:{AMBER}}}100%{{fill:{BLUE}}}}}
@keyframes ring{{0%,40%{{opacity:0;r:7px}}55%{{opacity:.7;r:7px}}90%{{opacity:0;r:15px}}100%{{opacity:0}}}}
.odd{{animation:warn 5s ease-in-out infinite}}
.ring{{animation:ring 5s ease-out infinite}}
""", f"""
<path class="s" d="M56 32L12 10M56 32L12 54M56 32L100 32" stroke="{EDGE}" stroke-width="2"/>
<circle cx="56" cy="32" r="9" fill="#fff"/>
<circle cx="12" cy="10" r="7" fill="{BLUE}"/>
<circle cx="12" cy="54" r="7" fill="{BLUE}"/>
<circle class="ring" cx="100" cy="32" r="7" fill="none" stroke="{AMBER}" stroke-width="2"/>
<circle class="odd" cx="100" cy="32" r="7" fill="{BLUE}"/>
""")

# 3 Continuity: work moves from one operator to the next.
ICONS["continuity"] = (f"""
@keyframes move{{0%,15%{{transform:translateX(0)}}60%,85%{{transform:translateX(72px)}}100%{{transform:translateX(0)}}}}
.job{{animation:move 5s ease-in-out infinite}}
""", f"""
<path class="s" d="M36 32h40" stroke="{EDGE}" stroke-width="2" stroke-dasharray="4 5"/>
<circle cx="20" cy="32" r="15" fill="none" stroke="{SKY}" stroke-width="2"/>
<circle cx="92" cy="32" r="15" fill="none" stroke="{SKY}" stroke-width="2"/>
<circle class="job" cx="20" cy="32" r="7" fill="{BLUE}"/>
""")

# 4 Standing: seven votes, weighted differently.
bars = [(0, 46, BLUE), (16, 20, EDGE), (32, 54, BLUE), (48, 16, EDGE), (64, 38, BLUE), (80, 24, EDGE), (96, 50, BLUE)]
ICONS["standing"] = (f"""
@keyframes grow{{0%,20%{{transform:scaleY(.35)}}55%,90%{{transform:scaleY(1)}}100%{{transform:scaleY(.35)}}}}
.bar{{transform-box:fill-box;transform-origin:bottom;animation:grow 5s ease-in-out infinite}}
""", "".join(
    f'<rect class="bar" x="{x}" y="{60 - h}" width="10" height="{h}" rx="3" fill="{c}" style="animation-delay:{i * .08:.2f}s"/>'
    for i, (x, h, c) in enumerate(bars)))

# 5 Admission: a request reaches the gate and is checked before passing.
ICONS["admission"] = (f"""
@keyframes pass{{0%{{transform:translateX(0)}}30%,50%{{transform:translateX(44px)}}80%,92%{{transform:translateX(92px)}}100%{{transform:translateX(0)}}}}
@keyframes open{{0%,35%{{stroke:{EDGE}}}50%,92%{{stroke:{GREEN}}}100%{{stroke:{EDGE}}}}}
.req{{animation:pass 5s ease-in-out infinite}}
.gate{{animation:open 5s ease-in-out infinite}}
""", f"""
<path class="s gate" d="M64 4v20M64 40v20" stroke="{EDGE}" stroke-width="4"/>
<path class="s" d="M4 32h104" stroke="{EDGE}" stroke-width="2" stroke-dasharray="3 6"/>
<circle class="req" cx="10" cy="32" r="7" fill="{BLUE}"/>
""")

# 6 Authority: remaining time is extended, never widened.
ICONS["authority"] = (f"""
@keyframes extend{{0%,20%{{stroke-dashoffset:112}}60%,90%{{stroke-dashoffset:44}}100%{{stroke-dashoffset:112}}}}
.arc{{stroke-dasharray:176;animation:extend 5s ease-in-out infinite}}
""", f"""
<circle cx="82" cy="32" r="28" fill="none" stroke="{EDGE}" stroke-width="5"/>
<circle class="s arc" cx="82" cy="32" r="28" stroke="{BLUE}" stroke-width="5" transform="rotate(-90 82 32)"/>
<path class="s" d="M82 18v14l9 6" stroke="#fff" stroke-width="2.5"/>
""")


# 7 Commerce: each state's rules are checked in turn.
ICONS["commerce"] = (f"""
@keyframes lit{{0%,10%{{fill:{EDGE}}}25%,85%{{fill:{GREEN}}}100%{{fill:{EDGE}}}}}
.st{{animation:lit 5s ease-in-out infinite}}
""", "".join(
    f'<rect class="st" x="{10 + (i % 4) * 26}" y="{6 + (i // 4) * 28}" width="20" height="20" rx="5" fill="{EDGE}" style="animation-delay:{i * .22:.2f}s"/>'
    for i in range(8)))

# 8 Machines: something acts out of reach, on its own orbit.
ICONS["machines"] = (f"""
@keyframes orbit{{from{{transform:rotate(0deg)}}to{{transform:rotate(360deg)}}}}
.orb{{transform-origin:76px 32px;animation:orbit 7s linear infinite}}
""", f"""
<ellipse cx="76" cy="32" rx="34" ry="26" fill="none" stroke="{EDGE}" stroke-width="2" stroke-dasharray="3 5"/>
<circle cx="76" cy="32" r="10" fill="none" stroke="{SKY}" stroke-width="2"/>
<g class="orb"><rect x="104" y="27" width="11" height="11" rx="3" fill="{AMBER}"/></g>
""")

# 9 Shield: a rule that keeps holding.
ICONS["shield"] = (f"""
@keyframes hold{{0%,30%{{stroke-dashoffset:30}}50%,90%{{stroke-dashoffset:0}}100%{{stroke-dashoffset:30}}}}
.hold{{stroke-dasharray:30;animation:hold 5s ease-in-out infinite}}
""", f"""
<path class="s" d="M78 4l26 9v17c0 15-11 25-26 30-15-5-26-15-26-30V13z" stroke="{SKY}" stroke-width="2.5"/>
<path class="s hold" d="M66 31l9 9 16-18" stroke="{GREEN}" stroke-width="3.5"/>
""")

# 10 Nandacube: one mind moves between bodies.
ICONS["cube"] = (f"""
@keyframes hop{{0%,15%{{transform:translate(0,0)}}35%{{transform:translate(36px,-14px)}}60%,85%{{transform:translate(72px,0)}}100%{{transform:translate(0,0)}}}}
.mind{{animation:hop 5s ease-in-out infinite}}
""", f"""
<rect x="2" y="12" width="36" height="46" rx="11" fill="none" stroke="{EDGE}" stroke-width="2.5"/>
<rect x="74" y="4" width="36" height="54" rx="16" fill="none" stroke="{EDGE}" stroke-width="2.5"/>
<rect class="mind" x="12" y="28" width="16" height="16" rx="4" fill="{AMBER}"/>
""")

# 11 NANDA Lens: what was shown, then approved.
ICONS["lens"] = (f"""
@keyframes look{{0%,20%{{transform:translateX(-7px)}}45%,90%{{transform:translateX(7px)}}100%{{transform:translateX(-7px)}}}}
@keyframes ok{{0%,45%{{stroke-dashoffset:22}}60%,90%{{stroke-dashoffset:0}}100%{{stroke-dashoffset:22}}}}
.pupil{{animation:look 5s ease-in-out infinite}}
.ok{{stroke-dasharray:22;animation:ok 5s ease-in-out infinite}}
""", f"""
<path class="s" d="M18 32c14-22 52-22 66 0-14 22-52 22-66 0z" stroke="{SKY}" stroke-width="2.5"/>
<circle class="pupil" cx="51" cy="32" r="9" fill="{BLUE}"/>
<path class="s ok" d="M94 30l5 5 10-12" stroke="{GREEN}" stroke-width="3"/>
""")

# 12 Receipts: every action leaves a signed slip.
ICONS["receipts"] = (f"""
@keyframes sign{{0%,25%{{stroke-dashoffset:24}}45%,90%{{stroke-dashoffset:0}}100%{{stroke-dashoffset:24}}}}
.sign{{stroke-dasharray:24;animation:sign 5s ease-in-out infinite}}
""", f"""
<rect x="40" y="2" width="52" height="60" rx="8" fill="#172238" stroke="{EDGE}" stroke-width="2"/>
<path class="s" d="M50 16h32M50 26h24M50 36h28" stroke="{EDGE}" stroke-width="3"/>
<path class="s sign" d="M54 49l6 6 12-13" stroke="{GREEN}" stroke-width="3"/>
""")


ACCENT = {"blue": SKY, "amber": AMBER, "green": GREEN}

CARD_CSS = f"""
text{{font-family:{FONT}}}
.lbl{{font-size:12px;font-weight:700;letter-spacing:.12em}}
.q{{font-size:23px;font-weight:750;fill:{INK};letter-spacing:-.015em}}
.b{{font-size:15px;fill:{BODY}}}
.pf{{font-size:14.5px;fill:#e2e8f0;font-weight:600}}
.btn{{font-size:14px;font-weight:700;fill:#fff}}
.s{{fill:none;stroke-linecap:round;stroke-linejoin:round}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
"""

def card_svg(c, accent):
    name = c["file"]
    if c["icon"] not in ICONS:
        PROBLEMS.append(f'card "{name}": icon "{c["icon"]}" does not exist. Choose one of: {", ".join(sorted(ICONS))}.')
        return ""
    css, icon = ICONS[c["icon"]]
    q = lines(c["title"], 30)
    b = lines(c["body"], 60)
    if any(len(x) > 33 for x in q):
        PROBLEMS.append(f'card "{name}": a title line is longer than 33 characters. Shorten it or move the " | " break.')
    if 29 * (len(q) - 1) + 21.5 * (len(b) - 1) > 80:
        PROBLEMS.append(f'card "{name}": the title takes {len(q)} lines and the body {len(b)} lines, which does not fit. '
                        f'Keep the title to 2 lines of about 30 characters and the body to about 170 characters.')
    cta = c["button"]
    w = 30 + len(cta) * 8 + 26
    room = int((452 - w - 12 - 54) / 7.5)
    proofs = c["proof"]
    if len(proofs) > 3:
        PROBLEMS.append(f'card "{name}": at most 3 proof lines fit (it has {len(proofs)}).')
    for pr in proofs:
        if len(pr) > room:
            PROBLEMS.append(f'card "{name}": proof line "{pr}" is too long. Keep it to {room} characters.')
    qy = 112
    by = qy + 29 * (len(q) - 1) + 34
    py = 268
    rows = "".join(
        f'<path class="s" d="M30 {py + i * 26 - 5}l4.5 4.5 8.5-9.5" stroke="{GREEN}" stroke-width="2.6"/>'
        f'<text class="pf" x="54" y="{py + i * 26}">{html.escape(pr)}</text>'
        for i, pr in enumerate(proofs[:3]))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 350" role="img" aria-labelledby="t d">
<title id="t">{html.escape(plain(c["title"]))}</title><desc id="d">{html.escape(plain(c["body"]))} Proof: {html.escape(", ".join(proofs))}.</desc>
<style>{CARD_CSS}{css}</style>
<clipPath id="c"><rect x="1" y="1" width="478" height="348" rx="18"/></clipPath>
<rect x="1" y="1" width="478" height="348" rx="18" fill="{BG}" stroke="{EDGE}" stroke-width="2"/>
<rect x="0" y="0" width="480" height="7" fill="{accent}" clip-path="url(#c)"/>
<text class="lbl" x="28" y="54" style="fill:{accent}">{html.escape(c["label"].upper())}</text>
<g transform="translate(346 24) scale(.9)">{icon}</g>
{tspans(28, qy, q, 29, "q")}
{tspans(28, by, b, 21.5, "b")}
<path class="s" d="M28 240h424" stroke="{EDGE}" stroke-width="1.5"/>
{rows}
<rect x="{452 - w:.0f}" y="286" width="{w:.0f}" height="38" rx="10" fill="{BLUE}"/>
<text class="btn" x="{452 - w / 2:.0f}" y="310" text-anchor="middle">{html.escape(cta)} →</text>
</svg>
"""

def track_svg(n, total, t, accent, work, drafts):
    if len(t["name"]) > 30:
        PROBLEMS.append(f'track "{t["name"]}": the name is longer than 30 characters.')
    if len(t["line"]) > 96:
        PROBLEMS.append(f'track "{t["name"]}": the description is longer than 96 characters.')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 150" role="img" aria-labelledby="t d">
<title id="t">Track {n} of {total}: {html.escape(t["name"])}</title><desc id="d">{html.escape(t["line"])} {work}, {drafts}.</desc>
<style>text{{font-family:{FONT}}}</style>
<clipPath id="c"><rect x="1" y="1" width="1198" height="148" rx="20"/></clipPath>
<rect x="1" y="1" width="1198" height="148" rx="20" fill="{BG}" stroke="{EDGE}" stroke-width="2"/>
<rect x="0" y="0" width="14" height="150" fill="{accent}" clip-path="url(#c)"/>
<text x="52" y="50" style="font-size:15px;font-weight:700;letter-spacing:.14em;fill:{accent}">TRACK {n} OF {total}</text>
<text x="50" y="100" style="font-size:46px;font-weight:800;fill:#fff;letter-spacing:-.025em">{html.escape(t["name"])}</text>
<text x="52" y="130" style="font-size:18px;fill:{BODY}">{html.escape(t["line"])}</text>
<text x="1150" y="84" text-anchor="end" style="font-size:17px;font-weight:700;fill:#fff">{work}</text>
<text x="1150" y="110" text-anchor="end" style="font-size:17px;font-weight:700;fill:{accent}">{drafts}</text>
</svg>
"""

def hero_svg(h, tracks):
    for key, limit in (("title", 27), ("tagline", 62), ("byline", 70), ("eyebrow", 52)):
        if len(h[key]) > limit:
            PROBLEMS.append(f'hero: "{key}" is longer than {limit} characters.')
    if len(h["stats"]) != 3:
        PROBLEMS.append("hero: give exactly 3 stats.")
    N = [(125, 150), (40, 290), (210, 290)]
    mesh = f"""
<path class="s cloud" d="M92 62h70a22 22 0 0 0 3-43 30 30 0 0 0-57-8 24 24 0 0 0-16 51z" stroke="{MUTED}" stroke-width="2.5"/>
<path class="s link" d="M125 70v62" stroke="{MUTED}" stroke-width="2.5" stroke-dasharray="5 7"/>
<g class="cut"><path class="s" d="M113 92l24 18M137 92l-24 18" stroke="{AMBER}" stroke-width="3"/></g>
<path class="s" d="M125 150L40 290M125 150L210 290M40 290h170" stroke="{EDGE}" stroke-width="2.5"/>
<path class="s flow" d="M125 150L40 290L210 290Z" stroke="{SKY}" stroke-width="2.5"/>
""" + "".join(
        f'<circle cx="{x}" cy="{y}" r="22" fill="#172238" stroke="{SKY}" stroke-width="2.5"/>'
        f'<path class="s ck" d="M{x - 9} {y}l6 6 12-13" stroke="{GREEN}" stroke-width="3" style="animation-delay:{i * .5:.1f}s"/>'
        for i, (x, y) in enumerate(N))
    names = [f'<tspan fill="{ACCENT.get(t["color"], SKY)}" font-weight="700">{html.escape(t["name"])}</tspan>' for t in tracks]
    words = {1: "One", 2: "Two", 3: "Three", 4: "Four"}.get(len(tracks), str(len(tracks)))
    tracks_line = f'One thesis, {words.lower()} research tracks: ' + " and ".join(names) + "."
    xs = [64, 250, 590]
    stats = "".join(
        f'<text class="n" x="{xs[i]}" y="362">{html.escape(str(st[0]))}</text><text class="nl" x="{xs[i]}" y="388">{html.escape(st[1])}</text>'
        for i, st in enumerate(h["stats"][:3]))
    ew = 46 + len(h["eyebrow"]) * 8.3
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 440" role="img" aria-labelledby="t d">
<title id="t">{html.escape(h["title"])}</title>
<desc id="d">{html.escape(hero_alt(h, tracks))}</desc>
<style>
text{{font-family:{FONT}}}
.s{{fill:none;stroke-linecap:round;stroke-linejoin:round}}
.eb{{font-size:14px;font-weight:700;letter-spacing:.12em;fill:{SKY}}}
.h{{font-size:64px;font-weight:800;fill:#fff;letter-spacing:-.03em}}
.sub{{font-size:23px;fill:#fff;font-weight:600}}
.sub2{{font-size:18.5px;fill:{BODY}}}
.n{{font-size:32px;font-weight:800;fill:#fff}}
.nl{{font-size:14.5px;fill:{MUTED}}}
@keyframes ck{{0%,6%{{stroke-dashoffset:30}}14%,84%{{stroke-dashoffset:0}}94%,100%{{stroke-dashoffset:30}}}}
@keyframes drop{{0%,18%{{opacity:1}}30%,88%{{opacity:.18}}100%{{opacity:1}}}}
@keyframes cut{{0%,22%{{opacity:0}}32%,86%{{opacity:1}}96%,100%{{opacity:0}}}}
@keyframes flow{{from{{stroke-dashoffset:60}}to{{stroke-dashoffset:0}}}}
.ck{{stroke-dasharray:30;stroke-dashoffset:0;animation:ck 8s ease-in-out infinite}}
.cloud,.link{{animation:drop 8s ease-in-out infinite}}
.cut{{opacity:0;animation:cut 8s ease-in-out infinite}}
.flow{{stroke-dasharray:6 54;animation:flow 1.6s linear infinite}}
@media (prefers-reduced-motion:reduce){{.ck,.cloud,.link,.cut,.flow{{animation:none}}.cut{{opacity:1}}.cloud,.link{{opacity:.18}}}}
</style>
<rect x="1" y="1" width="1198" height="438" rx="24" fill="{BG}" stroke="{EDGE}" stroke-width="2"/>
<rect x="64" y="50" width="{ew:.0f}" height="30" rx="15" fill="#16233f"/>
<circle cx="82" cy="65" r="4" fill="{SKY}"/>
<text class="eb" x="96" y="70">{html.escape(h["eyebrow"].upper())}</text>
<text class="h" x="62" y="158">{html.escape(h["title"])}</text>
<text class="sub" x="64" y="208">{html.escape(h["tagline"])}</text>
<text class="sub2" x="64" y="246">{tracks_line}</text>
<text class="sub2" x="64" y="272">{html.escape(h["byline"])}</text>
<path class="s" d="M64 312h760" stroke="{EDGE}" stroke-width="1.5"/>
{stats}
<g transform="translate(890 50)">{mesh}</g>
</svg>
"""

def hero_alt(h, tracks):
    names = " and ".join(t["name"] for t in tracks)
    stats = ", ".join(f"{st[0]} {st[1]}" for st in h["stats"])
    return f'{h["title"]}. {h["tagline"]} Research tracks: {names}. {h["byline"]}. {stats}.'

def slug(text):
    keep = "".join(ch if ch.isalnum() or ch in " -" else "" for ch in text.lower())
    return "-".join(keep.split())

# ---------------------------------------------------------------- images
for old in os.listdir(OUT):
    if old.endswith(".svg"):
        os.remove(os.path.join(OUT, old))

tracks = C["track"]
cards = C["card"]
track_keys = [t["key"] for t in tracks]
for c in cards:
    if c["track"] not in track_keys:
        PROBLEMS.append(f'card "{c["file"]}": track "{c["track"]}" is not one of {track_keys}.')

open(os.path.join(OUT, "hero.svg"), "w", encoding="utf-8").write(hero_svg(C["hero"], tracks))
for n, t in enumerate(tracks, 1):
    accent = ACCENT.get(t["color"], SKY)
    mine = [c for c in cards if c["track"] == t["key"]]
    work = f'{len(mine)} piece{"s" if len(mine) != 1 else ""} of work'
    drafts = f'{t["drafts"]} Internet-Draft{"s" if t["drafts"] != 1 else ""}'
    t["_file"] = f'track-{n}-{slug(t["name"])}.svg'
    t["_alt"] = f'Track {n} of {len(tracks)}: {t["name"]}. {t["line"]} {work}, {drafts}.'
    open(os.path.join(OUT, t["_file"]), "w", encoding="utf-8").write(track_svg(n, len(tracks), t, accent, work, drafts))
    for c in mine:
        open(os.path.join(OUT, f'card-{c["file"]}.svg'), "w", encoding="utf-8").write(card_svg(c, accent))

# ---------------------------------------------------------------- README
def attr(text):
    return html.escape(text, quote=True)

def card_img(c):
    alt = f'{plain(c["title"])}. {plain(c["body"])} Proof: {", ".join(c["proof"])}.'
    return f'<a href="{attr(c["link"])}"><img src="assets/card-{c["file"]}.svg" width="49%" alt="{attr(alt)}"></a>'

def badge(pkg):
    return f'[![PyPI](https://img.shields.io/pypi/v/{pkg}?label=&color=2662d9)](https://pypi.org/project/{pkg}/)'

h, th = C["hero"], C["thesis"]
out = ["<!-- Generated from content.toml by scripts/build_readme.py. Edit content.toml, not this file. -->", ""]
out += ['<p align="center">', f'<img src="assets/hero.svg" width="100%" alt="{attr(hero_alt(h, tracks))}">', "</p>", ""]
nav = [f'<a href="#{slug(th["heading"])}">Thesis</a>']
nav += [f'<a href="#track-{n}-{slug(t["name"])}">Track {n}: {html.escape(t["name"])}</a>' for n, t in enumerate(tracks, 1)]
nav += ['<a href="#built-on">Libraries</a>', '<a href="#internet-drafts">Internet-Drafts</a>', '<a href="#contact">Contact</a>']
out += ['<p align="center">', " ·\n".join(nav), "</p>", ""]
out += [f'## {th["heading"]}', ""]
for para in th["paragraphs"]:
    out += [" ".join(para.split()), ""]
for n, t in enumerate(tracks, 1):
    out += [f'## Track {n}: {t["name"]}', "", '<p align="center">',
            f'<img src="assets/{t["_file"]}" width="100%" alt="{attr(t["_alt"])}">', "</p>", ""]
    mine = [c for c in cards if c["track"] == t["key"]]
    for i in range(0, len(mine), 2):
        out += ['<p align="center">'] + [card_img(c) for c in mine[i:i + 2]] + ["</p>", ""]
out += ["---", ""]

b = C["built_on"]
out += ["## Built on", "", b["intro"], "", "| Library | The question it answers | Version | Demo |", "|---|---|---|---|"]
for it in b["item"]:
    demo = f'[demo]({it["demo"]})' if it.get("demo") else ""
    out.append(f'| [`{it["repo"]}`](https://github.com/{C["github_user"]}/{it["repo"]}) | {it["text"]} | {badge(it["pypi"])} | {demo} |')
libs = C["library"]
total = sum(l.get("tests", 0) for l in libs)
counted = sum(1 for l in libs if l.get("tests"))
out += ["", "<details>",
        f'<summary><b>All open libraries and tools</b> ({len(libs)} public repositories; {total:,} tests across {counted} libraries)</summary>',
        "", "<br>", "", b["tests_note"], "", "| Library | What it does | Tests | Install |", "|---|---|:-:|---|"]
group = None
for l in libs:
    if l["group"] != group:
        group = l["group"]
        out.append(f"| **{group}** | | | |")
    tests = str(l["tests"]) if l.get("tests") else ""
    install = f'`{l["install"]}`' if l["install"].startswith("pip ") else l["install"]
    out.append(f'| [`{l["repo"]}`](https://github.com/{C["github_user"]}/{l["repo"]}) | {l["text"]} | {tests} | {install} |')
out += ["", "</details>", "", f'**{C["principles"]["heading"]}**', ""]
out += [f"- {p}" for p in C["principles"]["items"]]
out += ["", "---", "", "## Internet-Drafts", ""]
d = C["drafts"]
out += [d["intro"], "", "| Track | Draft | Title |", "|---|---|---|"]
names = {t["key"]: t["name"] for t in tracks}
for it in d["item"]:
    out.append(f'| {names.get(it["track"], it["track"])} | [`{it["name"]}`](https://datatracker.ietf.org/doc/{it["name"]}/) | {it["title"]} |')
out += ["", "Papers and specifications: " + " · ".join(f'[{p[0]}]({p[1]})' for p in d["papers"]), "", "---", "", "## Contact", ""]
k = C["contact"]
out += [f'**{k["name"]}** · [{k["org"]}]({k["org_url"]}) · [{k["email"]}](mailto:{k["email"]}) · [LinkedIn]({k["linkedin"]})', ""]
if k.get("note"):
    out += [f'<sub>{k["note"]}</sub>', ""]

if PROBLEMS:
    msg = "content.toml needs a fix before the README can rebuild:\n" + "\n".join(f"  - {p}" for p in PROBLEMS)
    print(msg, file=sys.stderr)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        open(summary, "a", encoding="utf-8").write("### " + msg.replace("\n  - ", "\n- ") + "\n")
    sys.exit(1)

open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8").write("\n".join(out))
print(f"Built README.md and {len(os.listdir(OUT))} images from content.toml.")
