# pip-vs-gloeckler

Wer liegt mit seinen Predictions im Doppelgänger Tech Talk besser: Pip oder Glöckler?
Analysiert werden die Folgen um die Jahreswechsel 2021/22 bis 2025/26 (Stichwort-Treffer + je 3 Folgen vor/nach Silvester).

## Pipeline
`select → download → transcribe (faster-whisper) → diarize (pyannote) → extract (DeepSeek)`, danach Bewertung mit Claude.
Jede Stufe überspringt Folgen, deren Ergebnisdatei existiert; Abbruch und Neustart sind jederzeit möglich.

```bash
uv sync                      # Python 3.12 venv
./run.sh                     # bis zu 3 Durchläufe, Log in data/run.log, hält den Laptop wach (max. 12 h);
                             # bleiben Fehler offen: Diagnose (Claude, ohne Tools) in data/DIAGNOSE.md
./run.sh status              # Fortschritt je Folge
.venv/bin/python test_pipeline.py
```

Secrets: `~/.config/pip-vs-gloeckler/env` mit `DEEPSEEK_API_KEY=` und `HF_TOKEN=` (chmod 600). Details: [docs/adr](docs/adr).

## Ergebnisse
- `results/episodes.json`: Abarbeitungsliste
- `results/predictions/<datum>.json`: extrahierte Predictions je Folge
