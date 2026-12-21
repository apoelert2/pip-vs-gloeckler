# Styling concept

Two equal variants. The user decides once both exist as drafts.
Both share the base and the predictions list; they differ only in the upper part (the "stage").
Rules against AI look: [vendor/](vendor/README.md), rationale in [ADR 0004](../adr/0004-design-rules-as-text.md).
This concept takes precedence where the rules contradict it.

## Shared base

### Colors
| Role | Value | Use |
|---|---|---|
| Paper | `#ffffff` | Background. No cream, no gradients |
| Ink | `#15171a` | Text, lines, outlines |
| Ink secondary | `#464b52` | Secondary text (AA contrast on white) |
| Hairline | Ink at 12 % | Dividers |
| **Pip** | Okabe-Ito blue `#0072b2` | Everything belonging to Pip |
| **Glöckler** | Okabe-Ito vermillion `#d55e00` | Everything belonging to Glöckler |

Blue against vermillion stays distinguishable with every common color vision deficiency (validated, ADR 0005). Status is never conveyed by color alone:
● eingetroffen, × falsch, ◐ teilweise, ○ offen, each with the word. No green check marks, no red crosses.

### Typography
- Numbers and final score: **Barlow Condensed** 700, `tabular-nums`.
- Text and tables: **IBM Plex Sans** 400/600, 17 px, line height 1.55.
- Both OFL, **self-hosted** (no Google Fonts CDN, no visitor IPs sent to Google).
- Sentence case, no uppercase labels, no dashes as a stylistic device.

### Components
- Uniform radius 4 px, no shadows, separation by lines and spacing.
- Icons sparingly from Lucide, single color, text size.
- Each component defined once (CSS class), identical everywhere: same hover, focus and active states.
- Focus ring in ink, 2 px, clearly visible.

### Predictions list (both variants)
- Filters: year, person, topic, status. Row: status symbol, person (color dot + name), statement, short quote, deadline, link to the spot in the podcast.
- Toggle **Dummy / Experte** (novice/expert) at the top right. Expert adds calibration, Brier score, topics, head-to-head; same data, same components.
- Usable from 375 px width, tap targets at least 44 px.


### Dark mode
Small switch top left (replaces the redundant site label). First visit follows the system setting; the choice is saved in `localStorage`. A tiny script in `<head>` sets `data-theme` before first paint, so there is no light flash. Same structure, own values, not an
automatic inversion. Contrast ratios computed (WCAG 2.x) against the dark surface `#131518`:

| Role | Light | Dark | Dark contrast |
|---|---|---|---|
| Paper (surface) | `#ffffff` | `#131518` (near black, not pure black) | |
| Ink | `#15171a` | `#e9ebee` | 15.3:1 |
| Ink secondary | `#464b52` | `#a8afb8` | 8.3:1 |
| Hairline | ink at 12 % | ink at 14 % | |
| **Pip** | `#0072b2` | `#56b4e9` (Okabe-Ito sky blue) | 7.9:1 |
| **Glöckler** | `#d55e00` | `#d55e00` (same vermillion) | 4.7:1 |

Rules:
- The person colors get lighter in dark mode for Pip only: the light-mode blue reaches just 3.5:1 on the dark surface. Vermillion stays (4.7:1).
- Heatmap: same one-hue ramp, painted over the dark surface (low = close to surface, high = bright person color).
  Cell text switches where the other text color gives more contrast (computed): dark mode Pip at 59 %, Glöckler at 88 % (dark text),
  light mode Pip blue at 88 % (white), light vermillion never (ink). Worst case at the switch point is about 3.88:1 (dark) and 4.25:1 (light), so every
  cell also carries its full value as hover title and aria-label, and the table view repeats the numbers.
- The heatmap legend says "stronger color = more often right", which holds in both modes.
- Calibration plot: grid and diagonal use the hairline and secondary ink; point rings use the surface color.
- Form controls follow via `color-scheme` per theme.
- No glow, no neon, no colored shadows. Sprint variant: the tartan track and lawn stay the same, the sky becomes the dark surface.

---

## Variant A: Sprint (creative)

**Idea:** A comic sprint in a stadium. Whoever predicted better runs ahead; at the end one stands on the podium.

### Stage
- Side view of a tartan track (`#b8452f`) with two lanes, white lane lines, a narrow grass strip (`#4d7c50`) as the finish.
  These colors exist only on the stage, never for information.
- Year markers as signs at the track edge ("2022" … "2026"). The stretch between two markers corresponds to the points of that year.
- Above the track a scoreboard in Barlow Condensed: „Pip 23 : 19 Glöckler“ (ink on white, person colors for the numbers).
- Finish: podium with trophy; the winner stands on top, the other beside.

### Figures
- Flat comic illustration: 2 px outline in ink, fills without gradients, slightly enlarged head (proportion about 1:4).
- **Pip:** grey hair, short stubble beard, laptop under the arm, petrol jersey.
- **Glöckler:** black cap, black-framed glasses, golf club in hand, orange jersey.
- No photos. Real faces only with consent of both.
- Origin of the drawing (open, for the user to decide): drawn ourselves / commissioned by hand, or a
  freely licensed illustration library (e.g. Open Peeps; check the license before use). SVG figures generated by the model
  quickly look generated according to the anti-AI-look rules; only as placeholders.

### Motion
- A single run on load, 5 to 6 seconds. Run cycle with 2 to 3 frames, stepped (`steps()`), no smooth gliding.
- Overtaking moments stay visible because each figure runs year by year. At the finish a short confetti in the person colors, once.
- Button „Nochmal laufen“ (run again). With "reduced motion" the final frame is shown immediately.
- Without JavaScript: static final image with the score as text.

### Mobile
- Track stays horizontal, figures and signs scaled; the scoreboard sits above the track instead of beside it.

### Footer: KPI line as a retro visitor counter
- The effort numbers (time, tokens, cost) look like a 90s website hit counter: digits in separate dark tiles,
  monospaced, light digits, each tile with a thin split line across the middle (odometer look).
- Short German label under each counter, e.g. „Minuten“, „Tokens“, „Dollar“. Values stay real text, not images,
  so screen readers and copy-paste work.
- No GIF, no blinking, no counting animation beyond one roll-up on load; "reduced motion" shows the final value.
- Variant B keeps its plain stats grid.

---

## Variant B: Scoreboard (modern-neutral)

**Idea:** The results table from the sports section of a newspaper. Calm, precise, numbers in the foreground.

### Stage
- At the very top the final score, large in Barlow Condensed: „Pip 23 : 19 Glöckler“, numbers in the person colors, names in ink.
  Below, one line of context (hit rate per person, number of evaluated predictions). No hero, no slogan.
- **Lanes** as the leitmotif: one row per person, structured like a running track with hairlines.
  The years are section markers; in each section a narrow bar in the person color for that year's points.
  This shows at a glance who was ahead when.
- On equal points both numbers appear in ink and a sentence „Gleichstand nach N Jahren“ (tied after N years).

### Form language
- Lots of white space, left-aligned, an asymmetric grid (final score wide, context narrow beside it).
- No card tiles, no badges, no icons in boxes. Structure comes from lines, spacing and type size.

### Motion
- Almost none. The year bars grow once on load (0.4 s), not at all with "reduced motion".

### Mobile
- Final score on top, context below. The lanes stay horizontal, year labels shorten to "22" … "26".

---

## Decision aid
| | A: Sprint | B: Scoreboard |
|---|---|---|
| Effect | Fun, shareable, Discord-friendly | Serious, quick to read |
| Effort | Higher (figures, animation) | Low |
| Open question | Origin of the figure drawing | none |
| Risk of AI look | Medium (illustration) | Low |
