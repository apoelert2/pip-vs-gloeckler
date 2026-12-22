# Progress

| Phase | Status |
|---|---|
| 0 Setup | ✅ Repo, .gitignore, gitleaks hook, ADRs 0001–0003 |
| 1 GPU | ✅ GTX 1650 Ti: Whisper 13.2× real time, pyannote ~15× |
| 2 Episodes | ✅ 30 episodes (`results/episodes.json`) |
| 3 Pipeline | ✅ Review 1 done; night run 2026-12-21/22: 30 episodes, both extraction runs; 7 speaker maps reviewed (Sonnet) |
| 4 Evaluation | ✅ DeepSeek web search judged 434 predictions (~$4.70), strict rule + near miss (ADR 0006); blind Sonnet sample: 31/40 identical, 33/40 same hit/no-hit; review 2 done |
| 5 Leaderboard | ✅ Variant B live via GitHub Pages (branch `gh-pages` = `site/`); Discord post by the user |

Check the run: `./run.sh status`, `tail data/run.log`. Restart: `./run.sh` (skips finished work).

## Effort (Claude, API list price; `python3 tools/effort.py`)
| Time | elapsed | Cost |
|---|---|---|
| Pipeline start | 0h 41m (since 20:18) | ~$3.55 |
| Hand-off night run (2026-12-21 21:56) | Start 2026-12-21 20:18, active 1h 37m | Claude total ~$13.09 (API list price) |
| Go-live (2026-12-22 07:10) | active 4h 12m | Claude ~$32.18 (API list price), DeepSeek ~$5.64 |

## Open items
- Outreach after phase 4 and going public: first a short direct message to both hosts (heads-up, offer corrections, ask about characters/faces), then a manual Discord post by the user. Claude drafts both texts. No automated posting (self-bots violate Discord ToS).
- Known judge errors from the Sonnet sample (e.g. Ozon "at least 5 years" judged as hit): no manual override mechanism yet
- Publish: `python3 tools/build_site.py && python3 tools/effort.py --site`, commit, then `git subtree push --prefix site origin gh-pages`
- Community rating: only a link to Discord/GitHub Discussions, no own voting
- Visualization (later): novice/expert mode; creative = sprint of two comic figures (SVG+CSS), years as track sections, winner on the podium. Figures without photos, recognizable by features: Pip (Klöckner) = grey hair, short stubble beard, laptop in hand; Glöckler = black cap, black-framed glasses, golf club. Real faces only with consent (Discord)
- Design: two variants in docs/design/CONCEPT.md (A Sprint, B Scoreboard), the user decides after a draft. Rules against AI look as text (ADR 0004)
- Hosting: static via GitHub Pages (0 €), domain optional later; consider legal notice/privacy policy and brand name
