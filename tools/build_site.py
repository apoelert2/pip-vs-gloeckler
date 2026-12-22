"""Merge extracted predictions and verdicts into site/data.json for the static dashboard."""
import json
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
sys.path.insert(0, str(ROOT))
from pipeline import speaker_of  # noqa: E402  same overlap rule as the transcript the LLM saw
SOURCE = RESULTS / "predictions_thinking"  # chosen over predictions/: more found, leaves doubtful speakers open


def seconds(mmss):
    """'65:10' or '1:05:10' -> seconds; anything unparsable -> 0 (start of episode)."""
    total = 0
    try:
        for part in (mmss or "").split(":"):
            total = total * 60 + int(part)
    except ValueError:
        return 0
    return total


def words(text):
    return re.findall(r"\w+", text.lower())


def locate(quote, segments):
    """Find the quote in the whisper segments -> (seconds, segment), or None if not found.

    The LLM's own 'time' is the start of the speaker's turn (label() merges segments), which can be minutes early.
    Within a segment the time is interpolated by word position; 2 s lead so the jump lands just before the quote.
    """
    q = words(quote)
    flat = [(w, seg, i, len(ws)) for seg in segments for ws in [words(seg["text"])] for i, w in enumerate(ws)]
    m = SequenceMatcher(None, [f[0] for f in flat], q, autojunk=False).find_longest_match(0, len(flat), 0, len(q))
    if not q or m.size < min(len(q), 5):
        return None  # shortcut: needs 5 consecutive matching words; paraphrased quotes stay unverified
    _, seg, i, n = flat[max(0, m.a - m.b)]  # step back to where the quote itself starts
    return max(0, int(seg["start"] + (seg["end"] - seg["start"]) * i / n) - 2), seg


def mmss(t):
    return f"{t // 60}:{t % 60:02d}"


def build():
    episodes = {e["id"]: e for e in json.loads((RESULTS / "episodes.json").read_text())}
    # reviewed speaker maps for episodes where the two extraction runs disagreed (docs/adr/0002)
    reviewed = json.loads((RESULTS / "speakers.json").read_text())
    rows, stats = [], {"verified": 0, "moved": 0, "unverified": 0, "reassigned": 0}
    for f in sorted(SOURCE.glob("*.json")):
        ep = episodes[f.stem]
        if ep.get("number") is None:
            continue  # specials (bonus 2022-01-03) are compilations of earlier clips: predictions would count twice
        verdicts_file = RESULTS / "verdicts" / f.name
        verdicts = {v["index"]: v for v in json.loads(verdicts_file.read_text())["verdicts"]} if verdicts_file.exists() else {}
        transcript = ROOT / "data" / "transcript" / f.name
        segments = json.loads(transcript.read_text()) if transcript.exists() else []
        diar = ROOT / "data" / "diar" / f.name
        turns = json.loads(diar.read_text()) if diar.exists() else []
        smap = reviewed.get(ep["id"], {}).get("map")
        for i, p in enumerate(json.loads(f.read_text()).get("predictions", [])):
            v = verdicts.get(i, {})
            hit = locate(p.get("quote", ""), segments)
            found = hit and hit[0]
            speaker = p.get("speaker")
            if smap:  # reviewed episode: the voice at the quote decides; unfound quotes can't be attributed
                new = smap.get(speaker_of(hit[1], turns), "unklar") if hit else "unklar"
                stats["reassigned"] += new != speaker
                speaker = new
            if speaker not in ("Pip", "Glöckler") or p.get("hedging") == "Scherz":
                continue  # jokes and unattributed claims are not scored
            at = seconds(p.get("time")) if found is None else found
            stats["unverified" if found is None else "verified"] += 1
            stats["moved"] += found is not None and abs(found - seconds(p.get("time"))) > 30
            rows.append({
                "episode": ep["id"], "index": i, "number": ep.get("number"), "title": ep["title"], "time": mmss(at), "time_checked": found is not None, "speaker": speaker, "year": p.get("about_year"),
                "claim": p.get("claim", ""), "quote": p.get("quote", ""), "topic": p.get("topic", "Sonstiges"),
                "hedging": p.get("hedging", ""), "deadline": p.get("deadline"),
                "audio": f"{ep['url']}#t={at}",  # media fragment: jumps to the moment
                "status": v.get("status", "offen"), "near_miss": v.get("near_miss", False),
                **{k: v[k] for k in ("target", "actual", "unit") if k in v}, "reason": v.get("reason", ""), "source": v.get("source", ""),
            })
    (ROOT / "site" / "data.json").write_text(json.dumps(rows, ensure_ascii=False, allow_nan=False))  # NaN would break the page
    print(len(rows), "predictions ->", ROOT / "site" / "data.json")
    print(f"time markers: {stats['verified']} found in transcript ({stats['moved']} moved > 30 s), {stats['unverified']} not found; {stats['reassigned']} speakers changed by review")


if __name__ == "__main__":
    segs = [{"start": 100.0, "end": 110.0, "text": "Hallo zusammen, heute geht es um Prognosen."},
            {"start": 110.0, "end": 120.0, "text": "Ich glaube, Microsoft wird kein gutes Jahr haben, sagt Pip."}]
    assert locate("Ich glaube, Microsoft wird kein gutes Jahr haben", segs) == (108, segs[1])
    assert locate("glaube Microsoft wird kein gutes", segs)[0] == 109  # quote starting mid-segment: interpolated
    assert locate("Amazon kauft Netflix im Sommer", segs) is None and mmss(3910) == "65:10"
    turns = [{"start": 100.0, "end": 111.0, "speaker": "SPEAKER_00"}, {"start": 111.0, "end": 120.0, "speaker": "SPEAKER_01"}]
    hit = locate("glaube Microsoft wird kein gutes", segs)
    assert {"SPEAKER_01": "Pip"}.get(speaker_of(hit[1], turns)) == "Pip"  # reviewed episodes: voice at the quote decides
    assert seconds("1:02:03") == 3723 and seconds("65:10") == 3910 and seconds(None) == seconds("x") == 0
    build()
