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
# $/1M tokens: input cache hit, input cache miss, output. deepseek-flash peak price (DeepSeek pricing page, 2026-12-21).
# Off-peak is half. Peak: Mon-Fri 01:00-04:00 and 06:00-10:00 UTC. The old alias deepseek-chat is billed as flash.
DEEPSEEK_PRICE = (0.006, 0.3, 1.2)
DEEPSEEK_MODELS = ("deepseek-flash", "deepseek-chat")


def peak(t):
    # shortcut: ignores Chinese public holidays (off-peak there), so it can only overestimate
    return t.weekday() < 5 and (1 <= t.hour < 4 or 6 <= t.hour < 10)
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
    tokens_in = outs = 0
    cost = 0.0
    for f in (ROOT / "results" / "predictions").glob("*.json"):
        u = json.loads(f.read_text()).get("usage", {})
        if u.get("model", "deepseek-chat") not in DEEPSEEK_MODELS:
            continue  # Claude fallback is counted with the Claude sessions
        at = datetime.fromisoformat(u["at"]) if "at" in u else datetime.fromtimestamp(f.stat().st_mtime, timezone.utc)
        hit, miss = u.get("prompt_cache_hit_tokens", 0), u.get("prompt_cache_miss_tokens", u.get("prompt_tokens", 0))
        out = u.get("completion_tokens", 0)
        factor = 1 if peak(at) else 0.5
        cost += factor * (hit * DEEPSEEK_PRICE[0] + miss * DEEPSEEK_PRICE[1] + out * DEEPSEEK_PRICE[2]) / 1e6
        tokens_in, outs = tokens_in + hit + miss, outs + out
    return tokens_in, outs, cost


def main():
    tot, start, active = claude_usage()
    c_cost = sum(sum(n * p for n, p in zip(t, PRICES.get(m, (0,) * 5))) / 1e6 for m, t in tot.items())
    c_in = sum(t[0] + t[2] + t[3] + t[4] for t in tot.values())
    c_out = sum(t[1] for t in tot.values())
    d_in, d_out, d_cost = deepseek_usage()
    print(f"Start {start.astimezone():%Y-%m-%d %H:%M}, active {int(active // 3600)}h {int(active % 3600 // 60):02d}m")
    for model, t in sorted(tot.items()):
        print(f"{model:18} in {t[0]:>8,} out {t[1]:>8,} cache-write {t[2] + t[3]:>9,} cache-read {t[4]:>11,}")
    print(f"Claude total ~${c_cost:.2f} (API list price); DeepSeek in {d_in:,} out {d_out:,}, ~${d_cost:.3f}")
    if "--site" in sys.argv:
        (ROOT / "site" / "effort.json").write_text(json.dumps({
            "start": start.isoformat(), "updated": datetime.now(timezone.utc).isoformat(), "active_minutes": round(active / 60),
            "claude": {"tokens_in": c_in, "tokens_out": c_out, "cost_usd": round(c_cost, 2)},
            "deepseek": {"tokens_in": d_in, "tokens_out": d_out, "cost_usd": round(d_cost, 3)},
        }))


if __name__ == "__main__":
    assert peak(datetime(2026, 12, 22, 2, tzinfo=timezone.utc)) and not peak(datetime(2026, 12, 22, 5, tzinfo=timezone.utc))
    assert not peak(datetime(2026, 12, 26, 2, tzinfo=timezone.utc))  # Saturday
    main()
