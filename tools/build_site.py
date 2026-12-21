"""Merge extracted predictions and verdicts into site/data.json for the static dashboard."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"


def seconds(mmss):
    """'65:10' or '1:05:10' -> seconds; anything unparsable -> 0 (start of episode)."""
    total = 0
    try:
        for part in (mmss or "").split(":"):
            total = total * 60 + int(part)
    except ValueError:
        return 0
    return total


def build():
    episodes = {e["id"]: e for e in json.loads((RESULTS / "episodes.json").read_text())}
    rows = []
    for f in sorted((RESULTS / "predictions").glob("*.json")):
        ep = episodes[f.stem]
        verdicts_file = RESULTS / "verdicts" / f.name
        verdicts = {v["index"]: v for v in json.loads(verdicts_file.read_text())} if verdicts_file.exists() else {}
        for i, p in enumerate(json.loads(f.read_text()).get("predictions", [])):
            if p.get("speaker") not in ("Pip", "Glöckler") or p.get("hedging") == "Scherz":
                continue  # jokes and unattributed claims are not scored
            v = verdicts.get(i, {})
            rows.append({
                "episode": ep["id"], "number": ep.get("number"), "title": ep["title"], "time": p.get("time", ""), "speaker": p["speaker"], "year": p.get("about_year"),
                "claim": p.get("claim", ""), "quote": p.get("quote", ""), "topic": p.get("topic", "Sonstiges"),
                "hedging": p.get("hedging", ""), "deadline": p.get("deadline"),
                "audio": f"{ep['url']}#t={seconds(p.get('time'))}",  # media fragment: jumps to the moment
                "status": v.get("status", "offen"), "reason": v.get("reason", ""), "source": v.get("source", ""),
            })
    (ROOT / "site" / "data.json").write_text(json.dumps(rows, ensure_ascii=False))
    print(len(rows), "predictions ->", ROOT / "site" / "data.json")


if __name__ == "__main__":
    assert seconds("1:02:03") == 3723 and seconds("65:10") == 3910 and seconds(None) == seconds("x") == 0
    build()
