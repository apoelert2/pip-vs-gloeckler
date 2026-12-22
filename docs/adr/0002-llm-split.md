# ADR 0002: DeepSeek extracts, Claude evaluates

Status: accepted, 2026-12-21

## Context
Two tasks: (1) pull predictions out of transcripts, unattended; (2) judge whether they came true.
(2) needs knowledge of events up to today, so web search.

## Decision
- Extraction: DeepSeek API (`deepseek-chat`, JSON mode, temperature 0) in the pipeline. Cheap, runs alone overnight or during the day.
- Evaluation: Claude Code agents with web search, with a source for each rating, supervised.

## Consequences
- Transcripts (public podcast content) go to DeepSeek servers in China; judged uncritical.
- The result of each stage is a JSON file and can be checked or regenerated individually (delete file → regenerate).

## Addendum: fallback
If DeepSeek answers 402 (no credit) or 401 (invalid key), Claude Sonnet extracts for the rest of the run
via the headless Claude Code CLI (the user's subscription). The CLI runs with `--tools ""` in an
empty temp folder: transcripts are untrusted text, so an injected instruction cannot execute anything.
The model is recorded per episode in `usage.model`.

## Addendum: retry and diagnosis
`run.sh` makes up to 3 passes and stops as soon as one changes nothing. If steps remain open,
Claude Sonnet (headless, no tools) writes a diagnosis to `data/DIAGNOSE.md`. It receives only status,
a log excerpt and code, never secrets. Nothing is repaired automatically: an unattended agent that reads untrusted
text and changes code would be an entry point for attacks.

## Addendum: language
Date: 2026-12-21. The repository language is English. Exceptions:
- The extraction prompt in `pipeline.py` stays German. The transcripts are German and its output values feed the German dashboard.
  One episode was already extracted with it, so switching would make the data inconsistent.
- The dashboard itself is German.

## Addendum: model name and thinking (2026-12-21)
DeepSeek renamed its models: `deepseek-flash` (served by DeepSeek-V4.1-Flash-1214) and `deepseek-v4-pro`.
The pipeline now calls `deepseek-flash` with `"thinking": {"type": "disabled"}`. Verified with two test calls:
the default is thinking (extra reasoning tokens, slower, more expensive); disabled answers directly.
The first episode (2025-01-03) was extracted via the old alias `deepseek-chat` without thinking, so all episodes
are extracted the same way. Each call stores `served_model` and a UTC timestamp `at`; `tools/effort.py` prices it
at the peak rate (Mon-Fri 01:00-04:00 and 06:00-10:00 UTC) or half of it off-peak.

## Addendum: thinking comparison run (2026-12-21)
Whether thinking improves extraction (speaker attribution, prediction vs. opinion) is unknown, so it is measured,
not assumed. After the main extraction, `extract_thinking` re-extracts every episode with thinking enabled into
`results/predictions_thinking/`. It stops once its estimated cost reaches USD 5 (`THINKING_BUDGET_USD`, priced
per call by peak/off-peak time). No Claude fallback for this optional stage. Phase 4 compares both on a sample
and keeps the better one.

## Addendum 2026-12-22: which extraction is used, reviewed speakers
- The site is built from `results/predictions_thinking/`: 431 attributed predictions vs 399, and it marks doubtful
  speakers "unklar" instead of guessing. `results/predictions/` stays as the comparison run.
- In 7 of 30 episodes the two runs mapped the diarization voices differently (in #104 Pip and Glöckler were swapped).
  A Sonnet agent decided those maps from the transcripts (name addressing, self-references, who opens the show), with
  evidence per episode, in `results/speakers.json`; evidence spot-checked by hand.
- For those episodes `tools/build_site.py` finds each quote in the transcript and takes the speaker from the voice
  at that spot; a quote it cannot find there becomes "unklar" and is not scored. First build: 46 speakers changed.
