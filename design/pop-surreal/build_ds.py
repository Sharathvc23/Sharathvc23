#!/usr/bin/env python3
"""Builds ds/project/ — the Claude Design System artifact copy of this kit.
Run after build.py. Component previews reuse pop-surreal.css as components/bundle.css."""
import json, pathlib, shutil, datetime
H = pathlib.Path(__file__).parent; P = H/"ds"/"project"
FONTS = "@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400..800&family=Fraunces:opsz,wght@9..144,400..900&family=JetBrains+Mono:wght@500&display=swap');\n"
(P/"components").mkdir(parents=True, exist_ok=True)
(P/"components"/"bundle.css").write_text(FONTS + (H/"pop-surreal.css").read_text()
  + "\nbody { margin: 0; background: var(--ground); color: var(--ground-ink); font-family: var(--font-sans); }\n"
  + ".row { display: flex; gap: var(--space-5); align-items: center; flex-wrap: wrap; padding: var(--space-5); }\n"
  + ".sw { width: 120px; height: 120px; border: 3px solid var(--line); border-radius: var(--radius-lg); }\n"
  + ".cap { font: 500 11px/1.4 var(--font-mono); letter-spacing: .12em; text-transform: uppercase; color: var(--ground-muted); margin-top: 8px; }\n")
shutil.copy(H/"README.md", P/"README.md")

EYE = lambda s, iris="var(--tertiary)", extra="": f'<span class="ps-eye ps-anim-blink" style="--s:{s}px;--iris:{iris};{extra}"><span class="ps-eye__ball"><span class="ps-eye__iris ps-anim-look"></span></span></span>'
def fig(inner, cap): return f'<div>{inner}<div class="cap">{cap}</div></div>'
C = {}
C["PaletteBoard"] = ("Palettes", 330, "All six palettes side by side; each card sets its own data-theme.",
  '<div class="row" style="display:grid;grid-template-columns:repeat(3,1fr)">' + "".join(
  f'<div data-theme="{i}" style="background:var(--ground);color:var(--ground-ink);border:3px solid var(--line);border-radius:var(--radius-lg);overflow:hidden">'
  f'<div style="display:grid;grid-template-columns:3fr 2fr 2fr 1.5fr 1fr;height:70px;border-bottom:3px solid var(--line)">'
  + "".join(f'<div style="background:var(--{r})"></div>' for r in ["primary","secondary","tertiary","quaternary","spark"]) +
  f'</div><div style="padding:10px 14px"><div class="title" style="font-size:17px">{n}</div><div class="cap" style="margin:2px 0 0">data-theme="{i}"</div></div></div>'
  for i, n in [("cubist","Cubist Mod"),("gumball","Gumball Pop"),("knit","Knit Atelier"),("opart","Op-Art Eye"),("comic","Ben-Day Comic"),("circus","Circus Couture")]) + '</div>',
  "# PaletteBoard\n\nSix palettes that share one set of 14 role names, so switching is a single `data-theme` attribute on `<html>` or on any section.\n\n- Pick one palette per site; use a second only for a clearly separate area (a campaign page, a dark footer).\n- `data-theme` nests: a `opart` band inside a `comic` page is valid.\n- Text sits only on `ground` (ground-ink, ground-muted) or `surface` (surface-ink, surface-muted). The five hues are fills.\n")
C["Knit"] = ("Textures", 190, "Knit rib and cable knit: the felt-and-yarn layer.",
  '<div class="row">' + fig('<div class="sw ps-knit ps-c1 ps-grain"></div>','ps-knit ps-c1') + fig('<div class="sw ps-knit ps-c3 ps-grain"></div>','ps-knit ps-c3') + fig('<div class="sw ps-cable ps-c2 ps-grain"></div>','ps-cable ps-c2') + fig('<div class="sw ps-cable ps-c4"></div>','ps-cable ps-c4') + '</div>',
  "# Knit\n\nKnit rib (`ps-knit`) and cable knit (`ps-cable`) turn any flat fill into yarn: ribs, V-stitches and a felted inset shadow, all CSS gradients.\n\n- Choose the yarn colour with `ps-c1`…`ps-c5`; add `ps-grain` for fibre noise.\n- Use for card headers, footers, collage bands and buttons (`ps-btn--knit`). Never put body text on it.\n")
C["Halftone"] = ("Textures", 190, "Ben-Day dots, optionally drifting.",
  '<div class="row">' + fig('<div class="sw ps-halftone ps-c1 ps-anim-drift"></div>','ps-halftone ps-c1') + fig('<div class="sw ps-halftone ps-c2"></div>','ps-c2') + fig('<div class="sw ps-halftone ps-c3" style="--pitch:6px"></div>','--pitch:6px') + fig('<div class="sw ps-halftone ps-c0" style="--dot:var(--primary)"></div>','--dot override') + '</div>',
  "# Halftone\n\nLichtenstein-style Ben-Day dots: two offset dot grids over the fill colour.\n\n- `--c` (via `ps-c*`) sets the fill, `--dot` the dot colour, `--pitch` the spacing (9px default).\n- `ps-anim-drift` slowly slides the dots; it assumes the default 9px pitch.\n- Good behind portraits, lenses and price tags; keep it out from under text.\n")
C["OpArt"] = ("Textures", 220, "Concentric-square op-art board, with hypnotic zoom.",
  '<div class="row">' + fig('<div class="ps-op-board" style="width:180px;height:180px;border:3px solid var(--line);border-radius:var(--radius-lg);overflow:hidden"><div class="ps-op ps-c2 ps-anim-op"></div><div class="ps-op ps-c4 ps-anim-op"></div><div class="ps-op ps-c1 ps-anim-op"></div><div class="ps-op ps-c3 ps-anim-op"></div></div>','ps-op-board + ps-anim-op') + fig('<div class="sw ps-op ps-c5" style="width:180px;height:180px"></div>','ps-op ps-c5') + '</div>',
  "# OpArt\n\nConcentric squares drawn as a CSS mask, ribbed like yarn, over the `line` colour. `ps-op-board` lays four `ps-op` tiles out as quadrants.\n\n- Colour each tile with `ps-c*`; `--op-size` changes the ring scale.\n- `ps-anim-op` zooms the rings outward in a seamless loop. Use one animated board per view at most: it is the loudest pattern in the kit.\n")
C["StripesPolka"] = ("Textures", 190, "Breton stripes and clown polka.",
  '<div class="row">' + fig('<div class="sw ps-stripes"></div>','ps-stripes') + fig('<div class="sw ps-stripes-v"></div>','ps-stripes-v') + fig('<div class="sw ps-polka"></div>','ps-polka') + fig('<div class="sw ps-polka" style="--c:var(--secondary);--d1:var(--surface);--d2:var(--line)"></div>','custom --d1 --d2') + '</div>',
  "# StripesPolka\n\nBreton stripes (`line` on `surface`) and two-colour polka (`--d1`, `--d2` on `--c`).\n\n- Stripes work as collars, dividers and thin bands; polka as card headers and backgrounds for mascots.\n- Polka defaults: quaternary ground with primary and secondary dots (the clown suit).\n")
C["Gumball"] = ("Shapes", 200, "Glossy plastic sphere and a packed jar.",
  '<div class="row">' + "".join(f'<span class="ps-gumball ps-c{i} ps-anim-drop" style="width:{w}px;animation-delay:{i*90}ms"></span>' for i, w in [(1,72),(2,56),(3,64),(4,48),(5,80)]) +
  '<span class="ps-nose ps-c1" style="width:56px"></span><div class="ps-gumball-jar" style="width:150px">' + "".join(f'<span class="ps-gumball ps-c{(i%5)+1}"></span>' for i in range(15)) + '</div></div>',
  "# Gumball\n\nA glossy sphere from two radial gradients and a soft drop shadow; `ps-nose` is the flat-plus-gloss variant (the clown nose, a status dot).\n\n- Size with `width`; colour with `ps-c*`.\n- `ps-anim-drop` falls in with a squash-and-stretch bounce; stagger a group with `ps-stagger` and `style=\"--i:n\"`.\n- Use as bullets, avatars, loading states and confetti-free celebration.\n")
C["Eye"] = ("Shapes", 200, "Almond eye with fibrous iris; blinks and looks around.",
  '<div class="row">' + EYE(110) + EYE(80, "var(--quaternary)", "animation-delay:.6s") + '<div class="ps-patch ps-knit ps-c1" style="width:190px;height:150px;display:grid;place-items:center">' + EYE(90, "var(--tertiary)", "animation-delay:1.2s") + '</div></div>',
  "# Eye\n\nThe signature motif. Markup: `span.ps-eye > span.ps-eye__ball > span.ps-eye__iris`.\n\n- `--s` sets size, `--iris` the iris colour (any palette hue).\n- `ps-anim-blink` on `.ps-eye` blinks every 5.2s; `ps-anim-look` on the iris drifts the gaze. Offset `animation-delay` so several eyes never blink together.\n- Set inside a knit patch or wedge, never floating alone on a business page.\n- Decorative: give the wrapper `aria-hidden=\"true\"`.\n")
C["Patch"] = ("Shapes", 220, "Cubist planes with ink contours; morphs.",
  '<div class="row"><div class="ps-patch ps-c1 ps-scribble" style="width:150px;height:150px"></div><div class="ps-patch ps-patch--b ps-c2 ps-grain" style="width:150px;height:150px"></div><div class="ps-patch ps-patch--c ps-c4 ps-knit" style="width:150px;height:150px"></div><div class="ps-patch ps-c3 ps-anim-morph ps-scribble" style="width:150px;height:150px"></div></div>',
  "# Patch\n\nAn organic plane with a 3px `line` contour — the Picasso patchwork of the dress. Three cuts: `ps-patch`, `--b`, `--c`.\n\n- Combine freely: `ps-knit`, `ps-grain`, `ps-scribble` (hand-drawn ink lines).\n- `ps-anim-morph` slowly cycles the three cuts: use for hero blobs and empty states.\n- Overlap patches by 10–20% for collage; rotate a few degrees, never more than 8.\n")
C["Wedge"] = ("Shapes", 200, "Collage slabs cut by clip-path; slide.",
  '<div class="row" style="display:grid;gap:10px;max-width:520px">' + '<div class="ps-wedge ps-knit ps-c1 ps-anim-slice" style="height:52px;--dx:16px"></div><div class="ps-wedge ps-wedge--l ps-knit ps-c3 ps-anim-slice" style="height:52px;--dx:-20px"></div><div class="ps-wedge ps-wedge--tilt ps-knit ps-c2 ps-anim-slice" style="height:52px;--dx:12px"></div></div>',
  "# Wedge\n\nStacked slabs from the op-art eye collage: arrow (`ps-wedge`), reversed arrow (`--l`), tilted trapezoid (`--tilt`).\n\n- `ps-anim-slice` drifts a slab sideways by `--dx`; alternate the sign of `--dx` between neighbours for the collage-shift effect.\n- Stack three, put an eye in each, set over an op-art board: that is the hero recipe.\n")
C["Kaleido"] = ("Motion", 260, "One tile zooms out into a 3×3 repeat.",
  '<div class="ps-kaleido-frame" style="height:240px;border-top:3px solid var(--line);border-bottom:3px solid var(--line)"><div class="ps-kaleido ps-anim-kaleido">' + "".join(f'<div class="ps-knit ps-c{c}" style="display:grid;place-items:center;border:1.5px solid var(--line)">{EYE(46)}</div>' for c in [1,3,2,4,5,1,2,3,4]) + '</div></div>',
  "# Kaleido\n\nThe tiled-repeat moment from the source video: a single tile fills the frame, then the grid zooms out to nine copies and back.\n\n- `.ps-kaleido-frame` (sets overflow) > `.ps-kaleido.ps-anim-kaleido` (3×3 grid) > nine tiles.\n- Best as a full-bleed band between sections or as a section transition. 9s loop.\n")
C["Button"] = ("Website", 110, "Pill button with hard ink shadow; presses into the page.",
  '<div class="row"><a class="ps-btn" href="#">Start a project</a><a class="ps-btn ps-btn--quiet" href="#">See our work</a><a class="ps-btn ps-btn--knit ps-c2" href="#" style="color:var(--line)">Knit variant</a><span class="ps-tag">Tag</span></div>',
  "# Button\n\n3px ink border, pill radius, 5px hard offset shadow. Hover lifts 2px; active presses flat with the pop easing.\n\n- `ps-btn` = primary (one per view). `ps-btn--quiet` = surface fill for everything else.\n- `ps-btn--knit` adds yarn texture; pair with `ps-c2` and `color: var(--line)` since on-primary is only guaranteed on primary.\n- Verb first, sentence case: “Start a project”.\n- `ps-tag` is the mono, uppercase chip for categories.\n")
C["Card"] = ("Website", 330, "Surface card with a textured art header.",
  '<div class="row" style="display:grid;grid-template-columns:repeat(3,1fr)">' + "".join(
  f'<article class="ps-card"><div class="ps-card__art {art}" style="height:110px"></div><div class="ps-card__body"><span class="ps-tag">{t}</span><h3 class="headline" style="font-size:28px;margin:10px 0 0">{h}</h3><p>{p}</p></div></article>'
  for art, t, h, p in [("ps-knit ps-c2 ps-grain","Strategy","Brand sprints","Two weeks from blank page to shippable system."),("ps-halftone ps-c1","Product","Interface design","Dense, tactile UI that passes contrast."),("ps-polka","Motion","Living mascots","Characters that blink, in CSS only.")]) + '</div>',
  "# Card\n\nSurface panel, 3px contour, `radius-lg`, 6px hard shadow. The art header (`ps-card__art`) takes any texture; the body stays flat for reading.\n\n- One texture per card; vary textures across a row, keep the palette.\n- Body copy uses surface-ink / surface-muted.\n")
C["Hero"] = ("Website", 470, "The hero recipe: op-art board, three wedges, three eyes, a gumball.",
  '<div style="display:grid;grid-template-columns:1fr 1fr;gap:32px;align-items:center;padding:28px"><div><div class="label" style="color:var(--ground-muted)">Studio · Est. 2026</div><h1 class="display-l" style="margin:12px 0 0">Make the page look back.</h1><p class="body" style="color:var(--ground-muted);max-width:40ch">Felt, knit, gloss and halftone over bold Cubist planes.</p><a class="ps-btn" href="#">Start a project</a></div>'
  '<div style="position:relative;aspect-ratio:1;border:3px solid var(--line);border-radius:var(--radius-xl);overflow:hidden"><div class="ps-op-board" style="position:absolute;inset:0"><div class="ps-op ps-c3 ps-anim-op"></div><div class="ps-op ps-c5 ps-anim-op"></div><div class="ps-op ps-c1 ps-anim-op"></div><div class="ps-op ps-c4 ps-anim-op"></div></div>'
  + "".join(f'<div class="ps-wedge {cut} ps-knit ps-c{c} ps-anim-slice" style="position:absolute;left:{l}%;top:{t}%;width:80%;height:26%;display:grid;place-items:center;--dx:{dx}px">{EYE(56, iris, f"animation-delay:{d}s")}</div>'
            for cut, c, l, t, dx, iris, d in [("",1,6,9,14,"var(--tertiary)",0),("ps-wedge--l",3,14,38,-18,"var(--secondary)",.5),("ps-wedge--tilt",2,6,67,10,"var(--quaternary)",1)]) +
  '<span class="ps-gumball ps-c5 ps-anim-drop" style="position:absolute;right:7%;bottom:7%;width:60px"></span></div></div>',
  "# Hero\n\nThe signature composition, built only from kit parts: `ps-op-board` behind, three `ps-wedge ps-knit` bands with an `ps-eye` each, one `ps-gumball` dropping in.\n\n- Text column on the ground; the art in a `radius-xl` frame with a 3px contour.\n- For business sites, swap the animated board for a still `ps-knit` panel and keep only the blinking eyes.\n")

for name, (group, h, sub, body, readme) in C.items():
    d = P/"components"/name; d.mkdir(parents=True, exist_ok=True)
    (d/"preview.html").write_text(f'<!-- @dsCard group="{group}" height={h} subtitle="{sub}" -->\n<!doctype html>\n<html>\n<head><meta charset="utf-8"><title>{name}</title></head>\n<body class="ps-root">\n{body}\n</body>\n</html>\n')
    (d/"README.md").write_text(readme)

cover = """<!-- @dsCard height=320 -->
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Pop Surreal</title>
<style>
  html, body { margin:0; height:100%; }
  body { background:var(--ground); color:var(--ground-ink); overflow:hidden; }
  .cover { position:relative; height:320px; overflow:hidden; }
  .art { position:absolute; top:0; left:480px; width:480px; height:320px; overflow:hidden; }
  .art svg { display:block; }
  .b1 { fill:var(--primary); } .b2 { fill:var(--secondary); } .b3 { fill:var(--tertiary); } .b4 { fill:var(--quaternary); }
  .deep { fill:var(--line); } .dot { fill:var(--spark); }
  .blk { rx:var(--radius-lg); } .pill { rx:24px; }
  .words { position:absolute; left:var(--space-6); bottom:var(--space-6); max-width:440px; }
  .name { margin:0; font-family:var(--font-display); font-size:104px; line-height:.95; font-weight:800; letter-spacing:-.03em; color:var(--ground-ink); }
  .tag { margin:var(--space-3) 0 0 4px; font-family:var(--font-sans); font-size:14px; line-height:20px; color:var(--ground-muted); }
</style>
</head>
<body>
<div class="cover">
<div class="art" aria-hidden="true">
<svg viewBox="0 0 480 320" width="480" height="320">
<!--
  blocks      primary 160x264 slab bled off the top · secondary 136x176 · line (ink) 176x296 bled off the right · tertiary + quaternary 48-tall pills along the base — about 40% of 960x320
  arrangement one tall primary slab with satellites, like the cut-paper collage bands; bottoms on one line space-5 above the edge, space-4 gutters
  pattern     discs (gumballs), from "glossy spheres are the system's punctuation": r=11 discs at a space-6 (32px) pitch, 3x7, in spark, set into the ink slab
  scales      gutters space-4 (16); pitch space-6 (32); block corners radius-lg; pills rx = half of 48
-->
<rect class="b1 blk" x="0" y="-24" width="160" height="264" rx="28"/>
<rect class="b2 blk" x="176" y="64" width="136" height="176" rx="28"/>
<rect class="deep blk" x="328" y="0" width="176" height="296" rx="28"/>
<rect class="b3 pill" x="0" y="248" width="104" height="48" rx="24"/>
<rect class="b4 pill" x="120" y="248" width="192" height="48" rx="24"/>
""" + "".join(f'<circle class="dot" cx="{360+32*c}" cy="{40+32*r}" r="11"/>\n' for r in range(7) for c in range(3)) + """</svg>
</div>
<div class="words">
<h1 class="name">Pop Surreal</h1>
<p class="tag">Felt, gloss and halftone over bold Cubist planes.</p>
</div>
</div>
</body>
</html>
"""
(P/"components"/"Cover").mkdir(exist_ok=True)
(P/"components"/"Cover"/"preview.html").write_text(cover)

idx = {"v": 3, "layout": "files", "createdOnFiles": {"v": 1, "at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")},
       "title": "Pop Surreal", "namespace": "PopSurreal", "libraries": [], "sections": {}, "groups": [], "assetGroups": {},
       "blobs": {}, "docs": {"readme": "project/README.md", "sections": []},
       "lastChange": {"by": "Claude", "at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "via": "Claude Code", "note": "Initial system: 6 palettes, textures, shapes, motion, website parts."}}
(P/"design-system.json").write_text(json.dumps(idx, indent=2) + "\n")
print("ok", sorted(str(p.relative_to(P)) for p in P.rglob("*") if p.is_file()))
