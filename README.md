# pip-vs-gloeckler

Who makes better predictions in the Doppelgänger Tech Talk: Pip or Glöckler?
The analysis covers the episodes around the turn of the year 2021/22 to 2025/26 (keyword matches plus 3 episodes before and after New Year's Eve each).

## Pipeline
`select → download → transcribe (faster-whisper) → diarize (pyannote) → extract (DeepSeek)`, followed by evaluation with Claude.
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
