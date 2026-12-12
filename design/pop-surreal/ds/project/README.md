# Pop Surreal — design system

**Pop Surreal** (tactile pop surrealism) is a visual language for creative and business websites, distilled from AI-generated portrait collages: Cubist patchwork, glossy gumballs, felt gloves, cable knit, op-art squares, Ben-Day halftone and circus couture. Its rule: **bold, flat Pop colour, rendered with dense, touchable surfaces.** Never 8-bit, never flat vector: every large fill carries yarn, grain, gloss or dots.

## What this style is

The source art blends four movements:

| Movement | What we take | Where it shows |
| --- | --- | --- |
| **Pop Art** (Lichtenstein, Warhol) | Ben-Day dots, lipstick red, black contour, primaries | `ps-halftone`, `line`, Ben-Day Comic palette |
| **Cubism / Picasso** | Patchwork planes, ink scribbles, faces cut into shapes | `ps-patch`, `ps-scribble`, Cubist Mod palette |
| **Op Art** (Vasarely, Riley) | Concentric squares, vibrating stripes | `ps-op`, `ps-stripes` |
| **Surrealism** (Magritte) + 60s mod fashion | Eyes in odd places, objects as faces, beehive hair | `ps-eye`, `ps-gumball`, `ps-wedge` |

The texture layer (knit, felt, plastic gloss, grain) is what makes it read as *high density* rather than retro clip-art.

## Principles

1. **Tactile over flat.** Every large colour field gets a texture class. Text surfaces are the exception.
2. **Ink holds it together.** A 3px `line` contour and a hard 6px offset shadow (`shadow-ink`) on cards, buttons, frames.
3. **Loud art, calm reading.** 60% ground and surface, 30% one texture, 10% hue. Art lives in heroes, headers and frames; copy stays on flat surfaces.
4. **Things look back.** One surreal focal object per view (an eye, a gumball, a nose). It moves, slowly.
5. **Same names, any palette.** All six palettes share 14 roles; a palette is one `data-theme` attribute.

## Palettes

Text only ever sits on `ground` or `surface`, using their `-ink` / `-muted` partners (all checked at WCAG AA 4.5:1 or better by `build.py`). `primary` carries `on-primary` text. `secondary`, `tertiary`, `quaternary` and `spark` are **fills only**.

| Role | Cubist Mod `cubist` | Gumball Pop `gumball` | Knit Atelier `knit` | Op-Art Eye `opart` | Ben-Day Comic `comic` | Circus Couture `circus` |
| --- | --- | --- | --- | --- | --- | --- |
| ground | `#8C8F94` | `#D9961E` | `#4E5F2C` | `#101010` | `#F6E7D8` | `#A9C6C2` |
| ground-ink | `#121212` | `#1C1A17` | `#FBF5E6` | `#F7F1E3` | `#1A1A1A` | `#17211F` |
| surface | `#EFECE6` | `#FFF4DC` | `#F4EBD6` | `#1E1E1E` | `#FFFFFF` | `#F5EFE2` |
| line | `#141414` | `#1C1A17` | `#17190F` | `#000000` | `#1A1A1A` | `#17211F` |
| primary | `#C8102E` | `#D7262B` | `#E8686A` | `#E8601C` | `#E94B6E` | `#C8141E` |
| secondary | `#F2B705` | `#E6378F` | `#C8902E` | `#5E9E1F` | `#E6D320` | `#E0A21E` |
| tertiary | `#6FA23A` | `#1F9D55` | `#138D8A` | `#F2C318` | `#0F8B84` | `#2A9D9A` |
| quaternary | `#2B5FA8` | `#2FA8E0` | `#E8641E` | `#7B2D8E` | `#D9743A` | `#2C6E99` |
| spark | `#F26B1D` | `#F5D90A` | `#F2C524` | `#E2306C` | `#D71920` | `#F08A1C` |

**Which palette for what**

- **Cubist Mod** — agencies, galleries, portfolios. The most versatile; grey ground calms the primaries.
- **Gumball Pop** — consumer brands, food, kids, events. Warmest and loudest.
- **Knit Atelier** — fashion, craft, lifestyle, sustainability. Dark olive ground, coral CTA.
- **Op-Art Eye** — music, nightlife, AI/tech launches, dark mode for any of the others.
- **Ben-Day Comic** — SaaS, editorial, business sites. Light cream ground; the most "business-safe".
- **Circus Couture** — entertainment, beauty, premium creative. Mint ground, red-nose CTA.

## Type

- **Display — Fraunces** (Google Fonts), 700–800, tight tracking. Headlines only: `display-xl` 104px, `display-l` 64px, `headline` 40px.
- **Text — Bricolage Grotesque** (Google Fonts): `title` 24px, `body-l` 19px, `body` 16px.
- **Label — JetBrains Mono** 12px uppercase, 0.14em tracking: eyebrows, tags, meta.

## Textures

| Class | Look | Use |
| --- | --- | --- |
| `ps-knit` | Ribbed yarn with V-stitches, felted | Card headers, collage bands, buttons |
| `ps-cable` | Chunky cable knit | Footers, cuffs, big panels |
| `ps-halftone` | Ben-Day dots (`--dot`, `--pitch`) | Behind portraits, lenses, price tags |
| `ps-op` / `ps-op-board` | Concentric squares, ribbed | Hero backgrounds (one per view) |
| `ps-stripes`, `ps-stripes-v` | Breton / humbug stripes | Collars, dividers, thin bands |
| `ps-polka` | Two-colour clown dots | Mascot backdrops, card headers |
| `ps-grain` | Fibre/film noise overlay | Add to anything flat that is larger than a button |
| `ps-scribble` | Picasso ink contour lines | On patches and art frames |

Colour any texture or shape with `ps-c1` (primary) … `ps-c5` (spark), `ps-c0` (surface).

## Shapes

`ps-patch` (Cubist plane, 3 cuts), `ps-wedge` (arrow / reversed / tilted collage slab), `ps-eye` (almond eye, fibrous iris, catch-light), `ps-gumball` and `ps-gumball-jar` (glossy spheres), `ps-nose` (gloss dot). Overlap collage pieces 10–20%; rotate at most 8°.

## Motion

CSS-only, all disabled under `prefers-reduced-motion`.

| Class | Effect | Duration / easing |
| --- | --- | --- |
| `ps-anim-blink` | Eye closes and opens | 5.2s loop, `ease-squash` |
| `ps-anim-look` | Iris wanders | 6s loop |
| `ps-anim-drop` | Fall in with squash-and-stretch bounce | 1.4s once |
| `ps-anim-slice` | Collage band slides by `--dx` | 3.6s loop |
| `ps-anim-morph` | Patch cycles its three cuts | 8s loop |
| `ps-anim-op` | Op-art rings zoom outward forever | 2.4s linear |
| `ps-anim-drift` | Halftone dots drift | 9s linear |
| `ps-anim-kaleido` | One tile zooms out to a 3×3 repeat | 9s loop |
| `ps-anim-wiggle` | Finger / tag wiggle | 1.6s loop |
| `ps-anim-pop-in` | Entrance: scale + rotate with overshoot | 520ms, `ease-pop` |
| `ps-anim-spin` | Slow spin for curls and petals | 14s linear |

Stagger children with `ps-stagger` and `style="--i:n"`. Never animate body text. At most two looping animations in view; business pages keep loops to the hero.

## Accessibility

- Every text pair is AA 4.5:1 or better in every palette (`build.py` fails otherwise).
- Hues are never used for text; status is never shown by hue alone.
- Focus: 3px `focus` outline at 3px offset (applied inside `.ps-root`).
- All surreal art is decorative: mark it `aria-hidden="true"`.

## Using the kit

The same kit lives as plain files (folder `design/pop-surreal/` in the source repository):

| File | For |
| --- | --- |
| `tokens.css` | Any website: CSS variables for all six palettes + type classes. Switch with `data-theme`. |
| `pop-surreal.css` | Textures, shapes, components, motion (needs tokens.css). |
| `tokens.json` | W3C DTCG tokens: Style Dictionary, Tokens Studio / Figma variables, iOS/Android pipelines. |
| `tailwind.preset.js` | Tailwind: `bg-primary`, `rounded-lg`, `shadow-ink`, `font-display`, palette-aware. |
| `index.html` | Living style guide with a palette switcher. |
| `build.py` | Edit palettes in one place, regenerate everything, re-check contrast. |

```html
<link rel="stylesheet" href="tokens.css">
<link rel="stylesheet" href="pop-surreal.css">
<body class="ps-root" data-theme="comic">
  <a class="ps-btn" href="/start">Start a project</a>
</body>
```

## Prompt recipes for matching art

To generate imagery that fits the system (Midjourney, Flux, Imagen, etc.):

- *Base:* "surreal pop art portrait, tactile mixed-media collage, felt and knit textures, glossy plastic, bold primary colours, black ink contours, studio lighting, hyperdetailed, 8k"
- *Cubist Mod:* "+ Picasso patchwork dress, headphone halo of coloured blocks, beehive hair, grey studio backdrop"
- *Gumball Pop:* "+ head made of glossy gumballs, gumball machine body, ochre background, tweed jacket"
- *Knit Atelier:* "+ felt gloves covering the face, striped knit sleeve, cable-knit mustard cuffs, olive background"
- *Op-Art Eye:* "+ face sliced into stacked wedge shapes each holding one eye, yarn concentric squares background"
- *Ben-Day Comic:* "+ Lichtenstein halftone, oversized square glasses, copper bob, comic ink outlines"
- *Circus Couture:* "+ teal turban with striped orange flower, red clown nose, mustard felt coat, striped collar"

Then animate with an image-to-video model using the motion vocabulary above: slow blink, collage slide, kaleidoscope zoom-out.
