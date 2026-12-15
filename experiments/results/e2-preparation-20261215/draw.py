"""Rebuild the D-028 plan from the repository root. Writes JSON to stdout."""

import hashlib
import json
import random
from pathlib import Path

results = Path("experiments/results")
previous = results / "e2-routing-20261214/candidate-indices.json"
pilot = results / "e2-local-p04-ec7311a/B1-records.jsonl"
early = results / "gate3-lite/alce-pilot-records.jsonl"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def records(path):
    return list(map(json.loads, path.read_text().splitlines()))


assert sha(previous) == "ac24840b5ba1328a1353b4faf78f29e43a10b74bb24509d5107e7f93bf3de2e7"
plan = json.loads(previous.read_bytes())
spec = plan["ASQA"]
src = Path("experiments/data") / spec["source"]
assert sha(src) == spec["sha256"]
data = json.loads(src.read_bytes())
rows = data["data"] if isinstance(data, dict) else data
positions = {row["sample_id"]: i for i, row in enumerate(rows)}
assert len(positions) == len(rows) == 948


def exposed(path, count):
    seen = set()
    for row in records(path):
        idx = positions[row["sample_id"]]
        assert rows[idx]["question"] == row["question"] and row["analysis_id"]
        assert row.get("sample_idx", idx) == idx and idx not in seen
        seen.add(idx)
    assert len(seen) == count
    return seen


later = exposed(pilot, 120)
earlier = exposed(early, 20)
assert sorted(later) == spec["excluded"]
assert len(later & earlier) == 5 and len(earlier.intersection(spec["indices"])) == 10
excluded = sorted(later | earlier)
pool = sorted(set(range(len(rows))) - set(excluded))
assert len(pool) == 813 and plan["seed"] == 42
spec.update(
    eligible=len(pool),
    excluded=excluded,
    indices=sorted(random.Random(42).sample(pool, 400)),  # noqa: S311 - reproducible draw
)
plan["status"] = "D-028 local preparation only. Formal collection deferred."
plan["prior_files"] = {str(p): sha(p) for p in (previous, pilot, early)}
print(json.dumps(plan, indent=2))
