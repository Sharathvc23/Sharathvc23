#!/usr/bin/env python3
"""Pop Surreal design kit — single source of truth for palettes and scales.

Edit PALETTES / SCALES below, then run:  python3 build.py
Writes: tokens.css, tokens.json (W3C DTCG), tailwind.preset.js,
        ds/project/tokens.json (Claude Design System artifact format).
Fails if any text pair drops below WCAG AA (4.5:1).
"""
import json, pathlib

HERE = pathlib.Path(__file__).parent

# Role names are identical in every palette, so a palette swap is one attribute:
#   <html data-theme="gumball">
ROLES = {
    "ground":        "Page background. Carries ground-ink and ground-muted text.",
    "ground-ink":    "Body and heading text on ground. AA 4.5:1 or better in every palette.",
    "ground-muted":  "Secondary text on ground (captions, meta). AA 4.5:1 in every palette.",
    "surface":       "Cards, panels, forms. Carries surface-ink text.",
    "surface-ink":   "Text on surface. AA 4.5:1 or better.",
    "surface-muted": "Secondary text on surface. AA 4.5:1 or better.",
    "line":          "The ink contour: 3px outlines, hard offset shadows, stripe darks.",
    "primary":       "Hero fill and the one main call-to-action. Carries on-primary text.",
    "on-primary":    "Text and icons on a primary fill.",
    "secondary":     "Second large fill: knit panels, halftone dots, wedges. Decorative, not for text.",
    "tertiary":      "Third fill and default iris colour. Decorative, not for text.",
    "quaternary":    "Fourth fill, cool counterweight. Decorative, not for text.",
    "spark":         "Smallest dose: a gumball, a nose, a dot. Max ~5% of a view.",
    "focus":         "Keyboard focus ring, 3px with 3px offset.",
}

PALETTES = [
  # id, name, source mood
  ("cubist", "Cubist Mod", "Patchwork dress + headphone halo: Picasso planes with ink contours on studio grey.", {
    "ground": "#8C8F94", "ground-ink": "#121212", "ground-muted": "#222326",
    "surface": "#EFECE6", "surface-ink": "#121212", "surface-muted": "#4A4A4E",
    "line": "#141414", "primary": "#C8102E", "on-primary": "#FFFFFF",
    "secondary": "#F2B705", "tertiary": "#6FA23A", "quaternary": "#2B5FA8",
    "spark": "#F26B1D", "focus": "#141414"}),
  ("gumball", "Gumball Pop", "Glossy candy spheres on ochre, cherry-red dome, charcoal tweed.", {
    "ground": "#D9961E", "ground-ink": "#1C1A17", "ground-muted": "#33281A",
    "surface": "#FFF4DC", "surface-ink": "#1C1A17", "surface-muted": "#5B4A2E",
    "line": "#1C1A17", "primary": "#D7262B", "on-primary": "#FFFFFF",
    "secondary": "#E6378F", "tertiary": "#1F9D55", "quaternary": "#2FA8E0",
    "spark": "#F5D90A", "focus": "#1C1A17"}),
  ("knit", "Knit Atelier", "Felt gloves, cable-knit mustard, olive beanie, Breton stripes.", {
    "ground": "#4E5F2C", "ground-ink": "#FBF5E6", "ground-muted": "#E2DBC2",
    "surface": "#F4EBD6", "surface-ink": "#1F2414", "surface-muted": "#555A42",
    "line": "#17190F", "primary": "#E8686A", "on-primary": "#1A1A1A",
    "secondary": "#C8902E", "tertiary": "#138D8A", "quaternary": "#E8641E",
    "spark": "#F2C524", "focus": "#F2C524"}),
  ("opart", "Op-Art Eye", "Stacked wedge eyes over hypnotic concentric squares, on black.", {
    "ground": "#101010", "ground-ink": "#F7F1E3", "ground-muted": "#BDB6A6",
    "surface": "#1E1E1E", "surface-ink": "#F7F1E3", "surface-muted": "#B3AC9C",
    "line": "#000000", "primary": "#E8601C", "on-primary": "#101010",
    "secondary": "#5E9E1F", "tertiary": "#F2C318", "quaternary": "#7B2D8E",
    "spark": "#E2306C", "focus": "#F2C318"}),
  ("comic", "Ben-Day Comic", "Lichtenstein halftone lens, copper bob, lemon lid, lipstick red.", {
    "ground": "#F6E7D8", "ground-ink": "#1A1A1A", "ground-muted": "#5A4A40",
    "surface": "#FFFFFF", "surface-ink": "#1A1A1A", "surface-muted": "#5A4A40",
    "line": "#1A1A1A", "primary": "#E94B6E", "on-primary": "#1A1A1A",
    "secondary": "#E6D320", "tertiary": "#0F8B84", "quaternary": "#D9743A",
    "spark": "#D71920", "focus": "#0F8B84"}),
  ("circus", "Circus Couture", "Teal turban, marigold petals, red nose, polka-dot clown suit.", {
    "ground": "#A9C6C2", "ground-ink": "#17211F", "ground-muted": "#2E3D39",
    "surface": "#F5EFE2", "surface-ink": "#17211F", "surface-muted": "#4A5753",
    "line": "#17211F", "primary": "#C8141E", "on-primary": "#FFFFFF",
    "secondary": "#E0A21E", "tertiary": "#2A9D9A", "quaternary": "#2C6E99",
    "spark": "#F08A1C", "focus": "#17211F"}),
]

SPACING = [("space-1","4px","Hairline gaps, icon padding."),("space-2","8px","Tight inline gaps."),
  ("space-3","12px","Chip and button inner gap."),("space-4","16px","Default component padding."),
  ("space-5","24px","Card padding, grid gutter."),("space-6","32px","Between blocks in a section."),
  ("space-7","48px","Section padding on mobile."),("space-8","72px","Section padding on desktop."),
  ("space-9","112px","Hero breathing room.")]
RADIUS = [("radius-sm","6px","Inputs, tags."),("radius-md","14px","Buttons (square variant), small cards."),
  ("radius-lg","28px","Cards and panels."),("radius-xl","48px","Hero art frames."),
  ("radius-pill","999px","Pills, gumballs, dots.")]
SHADOW = [("shadow-ink","6px 6px 0 0 #141414","Hard offset 'cut-paper' shadow under cards and buttons."),
  ("shadow-ink-sm","3px 3px 0 0 #141414","Pressed / small elements."),
  ("shadow-gloss","inset -10px -14px 24px rgba(0,0,0,0.35), inset 8px 10px 18px rgba(255,255,255,0.45)","Glossy plastic volume (gumballs, noses)."),
  ("shadow-felt","inset 0 2px 0 rgba(255,255,255,0.25), inset 0 -6px 14px rgba(0,0,0,0.28)","Soft felt / knit depth on textured panels."),
  ("shadow-lift","0 24px 48px -18px rgba(0,0,0,0.45)","Floating collage pieces.")]
MOTION = {  # CSS-only (the artifact format has no motion family)
  "dur-blink": "5200ms", "dur-quick": "180ms", "dur-pop": "520ms", "dur-slide": "3600ms", "dur-drift": "9000ms",
  "ease-pop": "cubic-bezier(.34,1.56,.64,1)", "ease-squash": "cubic-bezier(.5,0,.2,1)", "ease-drift": "cubic-bezier(.45,0,.55,1)",
}
FONTS = {"display": '"Fraunces", "Times New Roman", serif',
         "sans": '"Bricolage Grotesque", "Helvetica Neue", Arial, sans-serif',
         "mono": '"JetBrains Mono", ui-monospace, monospace'}
TYPE = [  # name, family, size, line-height, weight, letter-spacing, usage
  ("display-xl","display","104px","0.92",800,"-0.03em","Hero headline, one per page."),
  ("display-l","display","64px","0.98",750,"-0.02em","Section openers."),
  ("headline","display","40px","1.05",700,"-0.01em","Card and feature titles."),
  ("title","sans","24px","1.25",700,"-0.005em","UI titles, nav brand."),
  ("body-l","sans","19px","1.55",400,"0","Lead paragraphs."),
  ("body","sans","16px","1.6",400,"0","Default copy."),
  ("label","mono","12px","1.4",500,"0.14em","Eyebrows, tags, meta. Uppercase."),
]

def lum(h):
    h = h.lstrip('#'); r, g, b = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    f = lambda c: c/12.92 if c <= 0.03928 else ((c+0.055)/1.055)**2.4
    return 0.2126*f(r) + 0.7152*f(g) + 0.0722*f(b)
def contrast(a, b):
    x, y = sorted([lum(a), lum(b)], reverse=True); return (x+0.05)/(y+0.05)

PAIRS = [("ground-ink","ground"),("ground-muted","ground"),("surface-ink","surface"),
         ("surface-muted","surface"),("on-primary","primary")]
report = []
for pid, name, _, c in PALETTES:
    for fg, bg in PAIRS:
        r = contrast(c[fg], c[bg]); report.append((pid, fg, bg, r))
        assert r >= 4.5, f"{pid}: {fg} on {bg} = {r:.2f} < 4.5"

# ---------- tokens.css ----------
css = ["/* Pop Surreal — generated by build.py. Switch palettes with data-theme on any element. */",
       "@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400..800&family=Fraunces:opsz,wght@9..144,400..900&family=JetBrains+Mono:wght@500&display=swap');",""]
for i, (pid, name, _, c) in enumerate(PALETTES):
    sel = f':root, [data-theme="{pid}"]' if i == 0 else f'[data-theme="{pid}"]'
    css.append(f"/* {name} */\n{sel} {{")
    css += [f"  --{k}: {v};" for k, v in c.items()]
    css.append("}")
css.append(":root {")
css += [f"  --{n}: {v};" for n, v, _ in SPACING + RADIUS + SHADOW]
css += [f"  --{k}: {v};" for k, v in MOTION.items()]
css += [f"  --font-{k}: {v};" for k, v in FONTS.items()]
css.append("}")
for n, fam, size, lh, w, ls, _ in TYPE:
    extra = " text-transform: uppercase;" if n == "label" else ""
    css.append(f".{n} {{ font-family: var(--font-{fam}); font-size: {size}; line-height: {lh}; font-weight: {w}; letter-spacing: {ls};{extra} }}")
(HERE/"tokens.css").write_text("\n".join(css) + "\n")

# ---------- tokens.json (W3C DTCG: Style Dictionary, Tokens Studio, Figma variables import) ----------
dtcg = {"$description": "Pop Surreal design tokens (W3C DTCG). One color set per palette; role names match across palettes.",
        "palette": {}, "space": {}, "radius": {}, "shadow": {}, "font": {}, "motion": {}}
for pid, name, mood, c in PALETTES:
    dtcg["palette"][pid] = {"$description": f"{name}: {mood}",
        **{k: {"$type": "color", "$value": v, "$description": ROLES[k]} for k, v in c.items()}}
for n, v, u in SPACING: dtcg["space"][n] = {"$type": "dimension", "$value": v, "$description": u}
for n, v, u in RADIUS:  dtcg["radius"][n] = {"$type": "dimension", "$value": v, "$description": u}
for n, v, u in SHADOW:  dtcg["shadow"][n] = {"$type": "shadow", "$value": v, "$description": u}
for k, v in FONTS.items(): dtcg["font"][k] = {"$type": "fontFamily", "$value": v}
for k, v in MOTION.items(): dtcg["motion"][k] = {"$type": "duration" if k.startswith("dur") else "cubicBezier", "$value": v}
dtcg["typography"] = {n: {"$type": "typography", "$value": {"fontFamily": f"{{font.{fam}}}", "fontSize": s,
    "lineHeight": lh, "fontWeight": w, "letterSpacing": ls}, "$description": u} for n, fam, s, lh, w, ls, u in TYPE}
(HERE/"tokens.json").write_text(json.dumps(dtcg, indent=2) + "\n")

# ---------- tailwind.preset.js ----------
tw_colors = {k: f"var(--{k})" for k in ROLES}
tw = f"""// Pop Surreal Tailwind preset — generated by build.py.
// Usage: presets: [require('./tailwind.preset.js')]  and import tokens.css + pop-surreal.css once.
// Colors resolve through CSS variables, so data-theme="gumball" re-skins every utility.
module.exports = {{
  theme: {{
    extend: {{
      colors: {json.dumps(tw_colors, indent=8)[:-1]}      }},
      spacing: {json.dumps({n.split('-')[1]: v for n, v, _ in SPACING})},
      borderRadius: {json.dumps({n.replace('radius-', ''): v for n, v, _ in RADIUS})},
      boxShadow: {json.dumps({n.replace('shadow-', ''): v for n, v, _ in SHADOW})},
      fontFamily: {json.dumps({k: [v] for k, v in FONTS.items()})},
      transitionTimingFunction: {{ pop: '{MOTION["ease-pop"]}', squash: '{MOTION["ease-squash"]}' }},
    }},
  }},
}};
"""
(HERE/"tailwind.preset.js").write_text(tw)

# ---------- Claude Design System artifact tokens (list format) ----------
ds = {"name": "Pop Surreal", "version": 1,
      "color": {"themes": [{"id": pid, "name": name} for pid, name, _, _ in PALETTES],
                "tokens": [{"name": k, "value": {pid: c[k] for pid, _, _, c in PALETTES}, "usage": u} for k, u in ROLES.items()]},
      "type": {"fonts": [], "families": FONTS,
               "groups": [{"name": "Display", "family": "display", "styles": []}, {"name": "Text", "family": "sans", "styles": []}]},
      "spacing": {"tokens": [{"name": n, "value": v, "usage": u} for n, v, u in SPACING]},
      "radius": {"tokens": [{"name": n, "value": v, "usage": u} for n, v, u in RADIUS]},
      "shadow": {"tokens": [{"name": n, "value": v, "usage": u} for n, v, u in SHADOW]}}
for n, fam, s, lh, w, ls, u in TYPE:
    g = ds["type"]["groups"][0 if fam == "display" else 1]
    g["styles"].append({"name": n, "family": fam, "fontSize": s, "lineHeight": float(lh) if lh != "0" else 1,
                        "fontWeight": w, "letterSpacing": ls if ls != "0" else "0px", "usage": u})
out = HERE/"ds"/"project"; out.mkdir(parents=True, exist_ok=True)
(out/"tokens.json").write_text(json.dumps(ds, indent=2) + "\n")

for pid, fg, bg, r in report: print(f"{pid:8} {fg:13} on {bg:8} {r:5.2f}")
