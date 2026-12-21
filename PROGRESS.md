# Fortschritt

| Phase | Stand |
|---|---|
| 0 Setup | ✅ Repo, .gitignore, gitleaks-Hook, ADRs 0001–0003 |
| 1 GPU | ✅ GTX 1650 Ti: Whisper 13,2× Echtzeit, pyannote ~15× |
| 2 Folgen | ✅ 30 Folgen (`results/episodes.json`) |
| 3 Pipeline | ✅ Review 1 erledigt (Download-Timeout, max_tokens); Volllauf gestartet 2026-12-21 20:58 |
| 4 Bewertung | ⏳ Claude-Agenten mit Websuche, danach Review 2, dann Repo öffentlich |
| 5 Leaderboard | ⏳ rudimentär (Markdown/CSV) |

Lauf prüfen: `./run.sh status`, `tail data/run.log`. Erneut starten: `./run.sh` (überspringt Fertiges).

## Aufwand (Claude, API-Listenpreis; `python3 tools/claude_cost.py`)
| Zeitpunkt | vergangen | Kosten |
|---|---|---|
| Pipeline-Start | 0h 41m (seit 20:18) | ~$3.55 |

## Offene Punkte
- Hedging → Wahrscheinlichkeit für Brier-Score festlegen (mit Nutzer)
- Community-Rating: nur Link auf Discord/GitHub Discussions, kein eigenes Voting
- Visualisierung (später): Dummy-/Expertenmodus; kreativ = Sprint zweier Comic-Figuren (SVG+CSS), Jahre als Bahnabschnitte, Sieger aufs Treppchen. Figuren ohne Fotos, erkennbar an Merkmalen: Pip (Klöckner) = graue Haare, kurzer Stoppelbart, Laptop in der Hand; Glöckler = schwarze Cappy, Brille mit schwarzem Gestell, Golfschläger. Echte Gesichter nur mit Einwilligung (Discord)
- Design-Backup: moderne, neutrale Variante, kein KI-Look. Kandidaten-Regeln: Leonxlnx/taste-skill (nur SKILL.md lesen, keine Skripte/Hooks), claudiusararu/unslop-ui-skill (Markdown-Checkliste); Übernahme noch vom Nutzer zu bestätigen
- Hosting: statisch via GitHub Pages (0 €), Domain optional später; Impressum/Datenschutz und Markenname beachten
