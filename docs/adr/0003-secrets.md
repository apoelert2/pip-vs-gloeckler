# ADR 0003: Handling secrets

Status: accepted, 2026-12-21

## Decision
- Secrets (`DEEPSEEK_API_KEY`, `HF_TOKEN`) live only in `~/.config/pip-vs-gloeckler/env` (folder 700, file 600), outside the repo.
  Entered by the user via `read -s`: not in shell history, not in the Claude transcript.
- `pipeline.py` reads the file itself; values never appear in argv, in the environment of other processes, or in logs.
  Error messages are logged truncated to type + 200 characters (urllib errors contain no headers).
- gitleaks runs as a pre-commit hook (`.githooks/`, `core.hooksPath`) and over the whole history before going public.
- `data/` (audio, full transcripts, logs) is gitignored: size and copyright. Only extracted predictions with short quotes are committed.
- Commits use the GitHub noreply address; the repo stays private until after phase 4.

## Consequences
A leaked key must still be rotated with the provider immediately; keeping the DeepSeek balance small limits the damage.
