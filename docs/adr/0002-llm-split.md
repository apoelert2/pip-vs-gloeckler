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
