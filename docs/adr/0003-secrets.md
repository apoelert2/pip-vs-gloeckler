# ADR 0003: Umgang mit Secrets

Status: angenommen, 2026-12-21

## Entscheidung
- Secrets (`DEEPSEEK_API_KEY`, `HF_TOKEN`) liegen nur in `~/.config/pip-vs-gloeckler/env` (Ordner 700, Datei 600), außerhalb des Repos.
  Eingetragen per `read -s` durch den Nutzer selbst: nicht in Shell-History, nicht im Claude-Verlauf.
- `pipeline.py` liest die Datei selbst; Werte erscheinen nie in argv, Umgebungsvariablen anderer Prozesse oder Logs.
  Fehlermeldungen werden auf Typ + 200 Zeichen gekürzt geloggt (urllib-Fehler enthalten keine Header).
- gitleaks läuft als pre-commit-Hook (`.githooks/`, `core.hooksPath`) und vor dem Öffentlichstellen über die ganze Historie.
- `data/` (Audio, volle Transkripte, Logs) ist gitignored: Größe und Urheberrecht. Committet werden nur extrahierte Predictions mit kurzen Zitaten.
- Commits mit GitHub-noreply-Adresse; Repo bleibt privat bis nach Phase 4.

## Konsequenzen
Ein geleakter Key wäre trotzdem sofort beim Anbieter zu rotieren; DeepSeek-Guthaben klein halten begrenzt den Schaden.
