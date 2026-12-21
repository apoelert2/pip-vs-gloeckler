from datetime import datetime, timedelta, timezone

import pipeline
from pipeline import label, select_items

pipeline.YEARS = range(2021, 2022)  # test data covers one Silvester only

# weekly episodes Nov 2021 - Feb 2022, one keyword episode outside the +-3 window
start = datetime(2021, 11, 1, tzinfo=timezone.utc)
items = [(start + timedelta(days=7 * i), f"Folge {i}", "u") for i in range(16)]
items.append((datetime(2022, 1, 30, tzinfo=timezone.utc), "Predictions Review", "u"))
items.append((datetime(2022, 1, 29, tzinfo=timezone.utc), "Earnings Preview", "u"))
items.append((datetime(2022, 3, 30, tzinfo=timezone.utc), "Predictions zu spät", "u"))
sel = [t for _, t, _ in select_items(items)]
assert sel[:3] == ["Folge 6", "Folge 7", "Folge 8"], sel  # last 3 on/before Silvester
assert sel[3:6] == ["Folge 9", "Folge 10", "Folge 11"], sel  # first 3 after
assert "Predictions Review" in sel and "Predictions zu spät" not in sel and len(sel) == 7, sel

segs = [{"start": 0, "end": 4, "text": "Hallo"}, {"start": 4, "end": 6, "text": "Pip."},
        {"start": 6, "end": 9, "text": "Moin."}, {"start": 70, "end": 72, "text": "Stille?"}]
turns = [{"start": 0, "end": 6.5, "speaker": "A"}, {"start": 6.5, "end": 10, "speaker": "B"}]
assert label(segs, turns) == "[00:00] A: Hallo Pip.\n[00:06] B: Moin.\n[01:10] ?: Stille?", label(segs, turns)
print("ok")
