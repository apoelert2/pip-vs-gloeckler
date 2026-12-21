"""Elapsed time, tokens and API-equivalent cost of the Claude Code sessions in this project.

Reads Claude Code's local transcripts (incl. subagents). On a subscription this is not billed;
it shows what the same tokens would cost at API list prices.
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

# $/1M tokens: input, output, cache write 5m, cache write 1h, cache read (Claude API list prices, 2026-11)
PRICES = {
    "claude-opus-5-5": (4, 20, 5, 8, 0.20),
    "claude-sonnet-5-5": (2, 10, 2.5, 4, 0.10),
    "claude-haiku-5-5": (0.10, 0.50, 0.125, 0.20, 0.01),
}
DIR = Path.home() / ".claude/projects" / str(Path(__file__).resolve().parents[1]).replace("/", "-")


def main(since=None):
    seen, tot, first = set(), {}, None
    for f in DIR.rglob("*.jsonl"):
        for line in f.open():
            r = json.loads(line)
            ts = r.get("timestamp")
            if ts and (since is None or ts >= since):
                first = min(first or ts, ts)
            m = r.get("message")
            if r.get("type") != "assistant" or not isinstance(m, dict) or "usage" not in m or m.get("id") in seen:
                continue
            if since and ts < since:
                continue
            seen.add(m["id"])  # one API response is logged as several rows
            u, t = m["usage"], tot.setdefault(m.get("model", "?"), [0] * 5)
            cc = u.get("cache_creation") or {}
            w1h = cc.get("ephemeral_1h_input_tokens", 0)
            w5m = cc.get("ephemeral_5m_input_tokens", u.get("cache_creation_input_tokens", 0) - w1h)
            for i, v in enumerate((u.get("input_tokens", 0), u.get("output_tokens", 0), w5m, w1h, u.get("cache_read_input_tokens", 0))):
                t[i] += v
    start = datetime.fromisoformat(first.replace("Z", "+00:00"))
    mins = (datetime.now(timezone.utc) - start).total_seconds() / 60
    print(f"Start {start.astimezone():%H:%M}, vergangen {int(mins // 60)}h {int(mins % 60):02d}m")
    cost = 0.0
    for model, t in sorted(tot.items()):
        c = sum(n * p for n, p in zip(t, PRICES.get(model, (0,) * 5))) / 1e6
        cost += c
        print(f"{model:18} in {t[0]:>8,} out {t[1]:>8,} cache-write {t[2] + t[3]:>9,} cache-read {t[4]:>11,}  ~${c:.2f}")
    print(f"Summe ~${cost:.2f} (API-Listenpreis)")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
