# Progress

| Phase | Status |
|---|---|
| 0 Setup | ✅ Repo, .gitignore, gitleaks hook, ADRs 0001–0003 |
| 1 GPU | ✅ GTX 1650 Ti: Whisper 13.2× real time, pyannote ~15× |
| 2 Episodes | ✅ 30 episodes (`results/episodes.json`) |
| 3 Pipeline | ✅ Review 1 done (download timeout, max_tokens); full run started 2026-12-21 20:58 |
| 4 Evaluation | ⏳ Claude agents with web search, then review 2, then make repo public |
| 5 Leaderboard | ⏳ Variant B built in `site/` (first draft, 1 episode, unscored); Pages + Discord test after phase 4 |

Check the run: `./run.sh status`, `tail data/run.log`. Restart: `./run.sh` (skips finished work).

## Effort (Claude, API list price; `python3 tools/effort.py`)
| Time | elapsed | Cost |
|---|---|---|
| Pipeline start | 0h 41m (since 20:18) | ~$3.55 |
| Hand-off night run (2026-12-21 21:56) | Start 2026-12-21 20:18, active 1h 37m | Claude total ~$13.09 (API list price) |

## Open items
- Outreach after phase 4 and going public: first a short direct message to both hosts (heads-up, offer corrections, ask about characters/faces), then a manual Discord post by the user. Claude drafts both texts. No automated posting (self-bots violate Discord ToS).
- Phase 4: compare `predictions/` vs. `predictions_thinking/` on a sample, keep the better extraction (ADR 0002)
- Hedging: define the probability used for the Brier score (with the user)
- Community rating: only a link to Discord/GitHub Discussions, no own voting
- Visualization (later): novice/expert mode; creative = sprint of two comic figures (SVG+CSS), years as track sections, winner on the podium. Figures without photos, recognizable by features: Pip (Klöckner) = grey hair, short stubble beard, laptop in hand; Glöckler = black cap, black-framed glasses, golf club. Real faces only with consent (Discord)
- Design: two variants in docs/design/CONCEPT.md (A Sprint, B Scoreboard), the user decides after a draft. Rules against AI look as text (ADR 0004)
- Hosting: static via GitHub Pages (0 €), domain optional later; consider legal notice/privacy policy and brand name
