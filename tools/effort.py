"""Project effort: active time, tokens and estimated cost (Claude Code sessions + DeepSeek extraction).

Claude numbers come from Claude Code's local transcripts (incl. subagents). On a subscription this is not
billed; it shows what the same tokens would cost at API list prices. `--site` writes site/effort.json.
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from pipeline import deepseek_cost, peak  # noqa: E402  one price table for pipeline budget and this report
# $/1M tokens: input, output, cache write 5m, cache write 1h, cache read (Claude API list prices, 2026-11)
PRICES = {
    "claude-opus-5-5": (4, 20, 5, 8, 0.20),
    "claude-sonnet-5-5": (2, 10, 2.5, 4, 0.10),
    "claude-haiku-5-5": (0.10, 0.50, 0.125, 0.20, 0.01),
}
DEEPSEEK_MODELS = ("deepseek-flash", "deepseek-chat")  # deepseek-chat: old alias, billed as flash
IDLE = 600  # seconds; longer gaps between actions are breaks, not work
TRANSCRIPTS = Path.home() / ".claude/projects" / str(ROOT).replace("/", "-")


def claude_usage():
    seen, tot, stamps, nudges = set(), {}, [], 0
    for f in TRANSCRIPTS.rglob("*.jsonl"):
        for line in f.open():
            r = json.loads(line)
            if r.get("timestamp"):
                stamps.append(datetime.fromisoformat(r["timestamp"].replace("Z", "+00:00")))
            m = r.get("message")
            nudges += is_intervention(r)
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
    return tot, stamps[0], active, nudges


def is_intervention(r):
    """A prompt the user typed (turnOrigin human) or a stop ([Request interrupted]); not tool results or notifications."""
    if r.get("type") != "user" or r.get("isMeta") or r.get("toolUseResult"):
        return False
    c = r["message"]["content"]
    text = c if isinstance(c, str) else next((b.get("text", "") for b in c if b.get("type") == "text"), "")
    return r.get("turnOrigin") == "human" or text.startswith("[Request interrupted by user")


def deepseek_usage():
    tokens_in = outs = 0
    cost = 0.0
    for f in [*(ROOT / "results").glob("predictions/*.json"), *(ROOT / "results").glob("predictions_thinking/*.json"),
              *(ROOT / "results").glob("verdicts/*.json")]:
        d = json.loads(f.read_text())
        u = d.get("usage", {})
        if u.get("model", "deepseek-chat") not in DEEPSEEK_MODELS:
            continue  # Claude fallback is counted with the Claude sessions
        at = datetime.fromisoformat(u["at"]) if "at" in u else datetime.fromtimestamp(f.stat().st_mtime, timezone.utc)
        cost += d["cost_usd"] if "cost_usd" in d else deepseek_cost(u, at)  # verdicts: summed per call, many calls per file
        tokens_in += u.get("prompt_cache_hit_tokens", 0) + u.get("prompt_cache_miss_tokens", u.get("prompt_tokens", 0))
        outs += u.get("completion_tokens", 0)
    return tokens_in, outs, cost


def main():
    tot, start, active, nudges = claude_usage()
    if "--interventions" in sys.argv:  # hidden on purpose: not printed or published until the user decides
        print(f"User interventions: {nudges}")
        return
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
    assert is_intervention({"type": "user", "turnOrigin": "human", "message": {"content": "ja"}})
    assert is_intervention({"type": "user", "message": {"content": [{"type": "text", "text": "[Request interrupted by user]"}]}})
    assert not is_intervention({"type": "user", "turnOrigin": "task_notification", "message": {"content": "<task-notification>"}})
    assert not is_intervention({"type": "user", "toolUseResult": {}, "message": {"content": [{"type": "tool_result"}]}})
    assert peak(datetime(2026, 12, 22, 2, tzinfo=timezone.utc)) and not peak(datetime(2026, 12, 22, 5, tzinfo=timezone.utc))
    assert not peak(datetime(2026, 12, 26, 2, tzinfo=timezone.utc))  # Saturday
    main()
