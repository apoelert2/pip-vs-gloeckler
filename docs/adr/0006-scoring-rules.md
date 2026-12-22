# ADR 0006: Scoring rules

Status: accepted, 2026-12-22 (decided with the user)

## Context
Phase 4 judges each extracted prediction with a web-search-backed LLM call (`pipeline.py verify`).
The first run showed that the rules decide the result more than the model does: Pip makes about three
times as many predictions as Glöckler, and the loose "teilweise" rule gave half points for clear misses
(e.g. 18.7 of a predicted 30 bn).

## Decision
- **Main score is the hit rate**: points / judged predictions, per person. Summed points are shown only as context.
- **Statuses** (VERIFY_PROMPT):
  - `eingetroffen` (1 point). If the prediction itself was approximate ("etwa", "rund"), up to 10 % deviation still counts.
  - `falsch` (0). A concrete number that was missed is a miss, even if close.
  - `teilweise` (0.5) only for predictions made of several parts where at least one happened and one did not.
  - `offen` (not scored): deadline not passed and undecided, or not verifiable.
- **Near miss** (`near_miss`, only on `falsch`): at least 80 % of a numeric target reached (or at most 20 % over an
  upper bound). No points; shown as a count per person ("knapp daneben") so readers see who was close.
- **Not scored**: jokes (`hedging = Scherz`), unattributed predictions, and feed specials (the 2022-01-03 bonus
  episode is a compilation of earlier clips, so its predictions would count twice).
- **Year axes** stop at the current year; predictions for later years stay in the list (filter "später").
- **Brier score** (expert view) maps the spoken confidence to a probability: sicher 90 %, wahrscheinlich 70 %,
  vielleicht 40 %. This is our assumption, stated on the page.

## Consequences
- The rule change on 2026-12-22 is applied to already judged predictions by `pipeline.py rejudge`, which re-judges
  every `teilweise`/`falsch` verdict without a `near_miss` field. `eingetroffen` and `offen` were not affected.
- Quality check: a blind Sonnet agent judged a fixed sample of 40 predictions (20 per person) with web search,
  for comparison with the DeepSeek verdicts.
