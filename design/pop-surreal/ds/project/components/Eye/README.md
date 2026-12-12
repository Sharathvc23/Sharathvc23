# Eye

The signature motif. Markup: `span.ps-eye > span.ps-eye__ball > span.ps-eye__iris`.

- `--s` sets size, `--iris` the iris colour (any palette hue).
- `ps-anim-blink` on `.ps-eye` blinks every 5.2s; `ps-anim-look` on the iris drifts the gaze. Offset `animation-delay` so several eyes never blink together.
- Set inside a knit patch or wedge, never floating alone on a business page.
- Decorative: give the wrapper `aria-hidden="true"`.
