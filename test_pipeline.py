from datetime import datetime, timedelta, timezone

import pipeline
from pipeline import label, select_items

pipeline.YEARS = range(2021, 2022)  # test data covers one New Year only

# weekly episodes Nov 2021 - Feb 2022, one keyword episode outside the +-3 window
start = datetime(2021, 11, 1, tzinfo=timezone.utc)
items = [(start + timedelta(days=7 * i), f"Episode {i}", "u") for i in range(16)]
items.append((datetime(2022, 1, 30, tzinfo=timezone.utc), "Predictions Review", "u"))
items.append((datetime(2022, 1, 29, tzinfo=timezone.utc), "Earnings Preview", "u"))
items.append((datetime(2022, 3, 30, tzinfo=timezone.utc), "Predictions zu spät", "u"))
sel = [t for _, t, _ in select_items(items)]
assert sel[:3] == ["Episode 6", "Episode 7", "Episode 8"], sel  # last 3 on/before New Year's Eve
assert sel[3:6] == ["Episode 9", "Episode 10", "Episode 11"], sel  # first 3 after
assert "Predictions Review" in sel and "Predictions zu spät" not in sel and len(sel) == 7, sel

segs = [{"start": 0, "end": 4, "text": "Hallo"}, {"start": 4, "end": 6, "text": "Pip."},
        {"start": 6, "end": 9, "text": "Moin."}, {"start": 70, "end": 72, "text": "Stille?"}]
turns = [{"start": 0, "end": 6.5, "speaker": "A"}, {"start": 6.5, "end": 10, "speaker": "B"}]
assert label(segs, turns) == "[00:00] A: Hallo Pip.\n[00:06] B: Moin.\n[01:10] ?: Stille?", label(segs, turns)
print("ok")

# --- fallbacks: disk cleanup only touches finished episodes, DeepSeek 402 switches to Claude
import json  # noqa: E402
import tempfile  # noqa: E402
import urllib.error  # noqa: E402
from pathlib import Path  # noqa: E402
from types import SimpleNamespace  # noqa: E402

with tempfile.TemporaryDirectory() as tmp:
    pipeline.ROOT = pipeline.DATA = Path(tmp)
    pipeline.EPISODES = Path(tmp) / "episodes.json"
    eps = [{"id": "done", "date": "2025-01-01", "title": "t"}, {"id": "open", "date": "2025-01-02", "title": "t"}]
    pipeline.EPISODES.write_text(json.dumps(eps))
    for stage in ("audio", "transcript", "diar", "predictions"):
        for ep in eps:
            if stage == "audio" or ep["id"] == "done":
                pipeline.path(stage, ep).parent.mkdir(parents=True, exist_ok=True)
                pipeline.path(stage, ep).write_text("{}")
    free = iter([0] + [10**12] * 9)  # low until one file is gone
    pipeline.shutil = SimpleNamespace(disk_usage=lambda _: SimpleNamespace(free=next(free)))
    pipeline.free_space()
    assert not pipeline.path("audio", eps[0]).exists() and pipeline.path("audio", eps[1]).exists()

    pipeline.shutil = SimpleNamespace(disk_usage=lambda _: SimpleNamespace(free=0))
    try:
        pipeline.free_space()
        raise AssertionError("must stop when disk stays full")
    except SystemExit:
        pass

    pipeline.secret = lambda _: "k"
    pipeline.label = lambda *_: "text"
    pipeline.path("predictions", eps[0]).unlink()

    def no_money(*_):
        raise urllib.error.HTTPError("u", 402, "Payment Required", {}, None)
    pipeline.deepseek = no_money
    pipeline.claude = lambda _: ({"predictions": []}, {"model": "claude-sonnet"})
    pipeline.extract()
    assert json.loads(pipeline.path("predictions", eps[0]).read_text())["usage"]["model"] == "claude-sonnet"
print("fallbacks ok")

# --- thinking re-extraction stops at the budget
with tempfile.TemporaryDirectory() as tmp:
    pipeline.ROOT = pipeline.DATA = Path(tmp)
    pipeline.EPISODES = Path(tmp) / "episodes.json"
    pipeline.EPISODES.write_text(json.dumps([{"id": "a", "date": "2025-01-01", "title": "t"}, {"id": "b", "date": "2025-01-02", "title": "t"}]))
    for s in ("transcript", "diar"):
        for i in "ab":
            pipeline.path(s, {"id": i}).parent.mkdir(parents=True, exist_ok=True)
            pipeline.path(s, {"id": i}).write_text("[]")
    pricey = {"prompt_cache_miss_tokens": 10**8, "completion_tokens": 0, "at": "2026-12-22T02:00:00+00:00"}  # $30 at peak
    calls = []
    pipeline.deepseek = lambda *a, **k: (calls.append(1) or ({"predictions": []}, pricey))
    try:
        pipeline.extract_thinking()
        raise AssertionError("must stop once the budget is spent")
    except SystemExit:
        pass
    assert len(calls) == 1 and pipeline.path("predictions_thinking", {"id": "a"}).exists()
    assert pipeline.deepseek_cost(pricey, pipeline.datetime(2026, 12, 26, 2, tzinfo=pipeline.timezone.utc)) == 15  # Saturday: half
print("thinking budget ok")

# --- verify: only URLs the search returned are kept as source; odd status falls back to "offen"
import io  # noqa: E402


def fake_answer(content, urls):
    resp = {"choices": [{"message": {"content": content, "server_tool_calls": [
        {"calls": [{"sources": [{"url": u} for u in urls]}]}]}}], "usage": {"completion_tokens": 1}}
    return lambda *a, **k: io.BytesIO(json.dumps(resp).encode())


real_urlopen = pipeline.urllib.request.urlopen
try:
    pipeline.urllib.request.urlopen = fake_answer('```json\n{"status": "falsch", "reason": "r", "source": "https://a.de/x#2"}\n```', ["https://a.de/x#1"])
    v, _ = pipeline.deepseek_verify("p", "k")
    assert v == {"status": "falsch", "near_miss": False, "reason": "r", "source": "https://a.de/x#2"}, v
    pipeline.urllib.request.urlopen = fake_answer('{"status": "falsch", "near_miss": true, "target": 25000, "actual": 22000, "unit": "Abos", "reason": "r"}', [])
    v = pipeline.deepseek_verify("p", "k")[0]
    assert v["near_miss"] is True and (v["target"], v["actual"], v["unit"]) == (25000, 22000, "Abos"), v
    pipeline.urllib.request.urlopen = fake_answer('{"status": "falsch", "target": "viel", "actual": 3, "reason": "r"}', [])
    assert "target" not in pipeline.deepseek_verify("p", "k")[0]  # non-numeric values are dropped
    pipeline.urllib.request.urlopen = fake_answer('{"status": "falsch", "target": 10, "actual": NaN, "reason": "r"}', [])
    assert "target" not in pipeline.deepseek_verify("p", "k")[0]  # NaN would break data.json in the browser
    pipeline.urllib.request.urlopen = fake_answer('{"status": "eingetroffen", "near_miss": true, "reason": "r"}', [])
    assert pipeline.deepseek_verify("p", "k")[0]["near_miss"] is False  # near miss only qualifies a miss
    pipeline.urllib.request.urlopen = fake_answer('{"status": "vielleicht", "reason": "r", "source": "https://erfunden.de"}', ["https://a.de/x"])
    v, _ = pipeline.deepseek_verify("p", "k")
    assert v["status"] == "offen" and v["source"] == "", v
    resp = {"choices": [{"message": {"content": '{"status": "falsch", "reason": "r", "source": "https://b.de/p"}',
            "server_tool_calls": [{"calls": [{"action": {"type": "open_page", "url": "https://b.de/p#1"}}]}]}}]}
    pipeline.urllib.request.urlopen = lambda *a, **k: io.BytesIO(json.dumps(resp).encode())
    assert pipeline.deepseek_verify("p", "k")[0]["source"] == "https://b.de/p"  # a page the model opened counts
finally:
    pipeline.urllib.request.urlopen = real_urlopen
print("verify ok")
