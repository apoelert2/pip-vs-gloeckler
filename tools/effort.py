"""Project effort: active time, tokens and estimated cost (Claude Code sessions + DeepSeek extraction).

Claude numbers come from Claude Code's local transcripts (incl. subagents). On a subscription this is not
billed; it shows what the same tokens would cost at API list prices. `--site` writes site/effort.json.
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# $/1M tokens: input, output, cache write 5m, cache write 1h, cache read (Claude API list prices, 2026-11)
PRICES = {
    "claude-opus-5-5": (4, 20, 5, 8, 0.20),
    "claude-sonnet-5-5": (2, 10, 2.5, 4, 0.10),
    "claude-haiku-5-5": (0.10, 0.50, 0.125, 0.20, 0.01),
}
# $/1M tokens: input cache hit, input cache miss, output. deepseek-flash PEAK price (user screenshot of the
# DeepSeek pricing page, 2026-12-21); peak is the conservative choice since off-peak hours are unknown.
# shortcut: assumes the alias deepseek-chat is served by deepseek-flash; check usage.served_model after the run
DEEPSEEK_PRICE = (0.006, 0.3, 1.2)
IDLE = 600  # seconds; longer gaps between actions are breaks, not work
TRANSCRIPTS = Path.home() / ".claude/projects" / str(ROOT).replace("/", "-")


def claude_usage():
    seen, tot, stamps = set(), {}, []
    for f in TRANSCRIPTS.rglob("*.jsonl"):
        for line in f.open():
            r = json.loads(line)
            if r.get("timestamp"):
                stamps.append(datetime.fromisoformat(r["timestamp"].replace("Z", "+00:00")))
            m = r.get("message")
            if r.get("type") != "assistant" or not isinstance(m, dict) or "usage" not in m or m.get("id") in seen:
                continue
            seen.add(m["id"])  # one API response is logged as several rows
            u, t = m["usage"], tot.setdefault(m.get("model", "?"), [0] * 5)
            cc = u.get("cache_creation") or {}
            w1h = cc.get("ephemeral_1h_input_tokens", 0)
            w5m = cc.get("ephemeral_5m_input_tokens", u.get("cache_creation_input_tokens", 0) - w1h)
            for i, v in enumerate((u.get("input_tokens", 0), u.get("output_tokens", 0), w5m, w1h, u.get("cache_read_input_tokens", 0))):
                t[i] += v
    stamps.sort()
    active = sum(min((b - a).total_seconds(), IDLE) for a, b in zip(stamps, stamps[1:]) if (b - a).total_seconds() < IDLE)
    return tot, stamps[0], active


def deepseek_usage():
    hit = miss = outs = 0
    for f in (ROOT / "results" / "predictions").glob("*.json"):
        u = json.loads(f.read_text()).get("usage", {})
        if u.get("model", "deepseek-chat") == "deepseek-chat":
            hit += u.get("prompt_cache_hit_tokens", 0)
            miss += u.get("prompt_cache_miss_tokens", u.get("prompt_tokens", 0))
            outs += u.get("completion_tokens", 0)
    cost = (hit * DEEPSEEK_PRICE[0] + miss * DEEPSEEK_PRICE[1] + outs * DEEPSEEK_PRICE[2]) / 1e6
    return hit + miss, outs, cost


def main():
    tot, start, active = claude_usage()
    c_cost = sum(sum(n * p for n, p in zip(t, PRICES.get(m, (0,) * 5))) / 1e6 for m, t in tot.items())
    c_in = sum(t[0] + t[2] + t[3] + t[4] for t in tot.values())
    c_out = sum(t[1] for t in tot.values())
    d_in, d_out, d_cost = deepseek_usage()
    print(f"Start {start.astimezone():%Y-%m-%d %H:%M}, active {int(active // 3600)}h {int(active % 3600 // 60):02d}m")
    for model, t in sorted(tot.items()):
        print(f"{model:18} in {t[0]:>8,} out {t[1]:>8,} cache-write {t[2] + t[3]:>9,} cache-read {t[4]:>11,}")
    print(f"Claude total ~${c_cost:.2f} (API list price); DeepSeek in {d_in:,} out {d_out:,}, ~${d_cost:.3f} (peak price)")
    if "--site" in sys.argv:
        (ROOT / "site" / "effort.json").write_text(json.dumps({
            "start": start.isoformat(), "updated": datetime.now(timezone.utc).isoformat(), "active_minutes": round(active / 60),
            "claude": {"tokens_in": c_in, "tokens_out": c_out, "cost_usd": round(c_cost, 2)},
            "deepseek": {"tokens_in": d_in, "tokens_out": d_out, "cost_usd": round(d_cost, 3)},
        }))


if __name__ == "__main__":
    main()
