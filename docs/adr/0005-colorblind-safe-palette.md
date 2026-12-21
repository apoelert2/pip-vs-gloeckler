# ADR 0005: Person colors from the Okabe-Ito palette

Status: accepted, 2026-12-21

## Context
Pip and Glöckler are told apart by color everywhere: score, lanes, heatmaps, calibration plot.
The first palette was petrol `#0e6574` and orange `#d4581f`. On review the pair read as red/green,
especially in the expert heatmaps, where low hit rates are light tints of the person color.

Checked with the dataviz palette validator (OKLab, simulated protan/deutan/tritan):
- Petrol/orange passes CVD separation (ΔE 14.1) but **fails the chroma floor**: petrol is so
  desaturated (C 0.078) that its tints read as gray-green.
- Okabe-Ito blue `#0072B2` / vermillion `#D55E00` passes every check, in light and dark:
  CVD ΔE 21.9 (worst: protan), normal vision ΔE 31.2, both ≥ 3:1 on the surface.

## Decision
- **Light mode:** Pip = Okabe-Ito blue `#0072b2`, Glöckler = Okabe-Ito vermillion `#d55e00`.
- No red/green pairs anywhere on the site; status keeps its symbols and words (CONCEPT.md).
- Heatmap cell text switches to white for Pip at ≥ 88 % hit rate (computed: where white beats ink);
  Glöckler cells keep ink text at every value. Worst text contrast in a cell: 4.25:1.
- **Dark mode:** Pip = Okabe-Ito sky blue `#56b4e9` (7.9:1 on `#131518`), Glöckler = the same vermillion
  `#d55e00` (4.7:1). The earlier dark pair (`#4bb0bf`/`#f08a55`) was not an accessibility violation
  (CVD ΔE 14.2, contrast > 7:1) but failed the chroma check; the new pair raises CVD separation to ΔE 25.1
  and keeps both modes in one color family. Accepted trade-off: low vermillion tints look brownish on dark.
  Cell text switches to the dark surface color at 59 % (Pip) and 88 % (Glöckler); worst case 3.88:1.

## Reasons
- Okabe & Ito (2008) is the standard palette for color vision deficiency; blue/vermillion is its
  most separated pair and is recognized by readers of scientific charts.
- Both colors are saturated enough that light heatmap tints still carry the hue.
- Text contrast: blue 5.2:1, vermillion 3.9:1 on white. Person colors are only used as text in the
  large score numbers (large text, ≥ 3:1 required); everything else is marks.

## Consequences
- Earlier screenshots and the design concept show the old petrol/orange; CONCEPT.md is updated.
- Source: Okabe, M. & Ito, K. (2008), "Color Universal Design"; preview at
  https://davidmathlogic.com/colorblind/
