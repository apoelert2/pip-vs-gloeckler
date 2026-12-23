# pip-vs-gloeckler

Who makes better predictions in the Doppelgänger Tech Talk: Pip or Glöckler?
The analysis covers the episodes around the turn of the year 2021/22 to 2025/26 (keyword matches plus 3 episodes before and after New Year's Eve each), plus #625 (2026-12-22), added by hand.

## Pipeline
`select → download → transcribe (faster-whisper) → diarize (pyannote) → extract (DeepSeek) → extract_thinking (DeepSeek with thinking, max USD 5)`, followed by evaluation with Claude.
Each stage skips episodes whose result file exists, so you can abort and restart at any time.

```bash
uv sync                      # Python 3.12 venv
./run.sh                     # up to 3 passes, log in data/run.log, keeps the laptop awake (max. 12 h);
                             # if errors remain: diagnosis (Claude, no tools) in data/DIAGNOSE.md
./run.sh status              # progress per episode
.venv/bin/python test_pipeline.py
```

Secrets: `~/.config/pip-vs-gloeckler/env` with `DEEPSEEK_API_KEY=` and `HF_TOKEN=` (chmod 600). Details: [docs/adr](docs/adr).

## Results
- `results/episodes.json`: work list
- `results/predictions/<date>.json`: extracted predictions per episode

## Dashboard
Static site in `site/` (German UI, variant B "Ergebnistafel", see `docs/design/CONCEPT.md`).
```bash
python3 tools/build_site.py                          # results/ -> site/data.json (needs data/transcript/ for time checks)
python3 tools/effort.py --site                       # time, tokens, cost -> site/effort.json (footer)
python3 -m http.server 8765 --bind 127.0.0.1 --directory site  # local only; open http://127.0.0.1:8765
```
Time markers: the LLM's `time` is the start of the speaker's turn, often too early. The build looks each quote up in
the whisper transcript and uses that moment; quotes it cannot find keep the LLM time and show „ab ca.“ on the site.
The build prints how many markers were found, moved by more than 30 s, or not found.
All strings in `data.json` derive from LLM output and are rendered as text only (no innerHTML), links only if `https://`.
Publishing via GitHub Pages once the repo is public (after phase 4).
