"""Validate the E4 continuation, request attribution, input identities and manifest."""

import hashlib
import json
from collections import Counter
from pathlib import Path

folder = Path(__file__).parent


def read(path):
    return json.loads(path.read_bytes())


def lines(path):
    return list(map(json.loads, path.read_text().splitlines()))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


plan = read(folder / "plan.json")
info = plan["continuation"]
prior = Path(info["prior"])
for name, h in info["original_files"].items():
    assert digest(prior / name) == h
assert digest(prior / "B2-records.jsonl") == digest(folder / "B2-records.jsonl")
original = lines(prior / "T-Full-records.jsonl")
full = lines(folder / "T-Full-records.jsonl")
assert len(original) == 19 and len(full) == 30
assert sorted(x["question_ID"] for x in full[19:]) == info["unsubmitted"]
for before, after in zip(original, full[:19], strict=True):
    if before["question_ID"] == "151":
        assert before["error"] == "Observed MLX roles do not match the arm"
        before["observer_flag"] = before.pop("error")
    assert before == after
events = lines(folder / "trace.jsonl")
g, v = plan["model_pins"]
assert [(e["kind"], e["model"]) for e in events[313:323]] == [
    ("request", v),
    ("request", g),
    ("served", v),
    ("loaded", g),
    ("served", g),
    ("request", v),
    ("loaded", v),
    ("served", v),
    ("request", v),
    ("served", v),
]
assert full[17]["question_ID"] == "145" and full[17]["status"] == "abstained"
assert full[18]["question_ID"] == "151" and full[18]["observation_slice"] == [314, 323]
assert full[19]["observation_slice"][0] == info["prior_events"] + 1
counts = Counter()
active = None
for event in events:
    k = event["kind"]
    if k == "loaded":
        active = event["model"]
        assert event["revision"] == plan["model_pins"][active]["revision"]
    elif k == "served":
        assert event["model"] == active
    else:
        assert k == "request" and event["temperature"] == 0
    counts[k] += 1
cursor = 0
for arm in ("B2", "T-Full"):
    records = lines(folder / (arm + "-records.jsonl"))
    docs = read(folder / (arm + "-documents.json"))
    for r, doc in zip(records, docs, strict=True):
        begin, end = r["observation_slice"]
        assert begin >= cursor and all(e["kind"] == "loaded" for e in events[cursor:begin])
        cursor = end
        idx = r["question_ID"]
        assert r["kb_id"] == doc["knowledge_base_id"] and doc["question_ID"] == idx
        assert r["document_sha256"] == doc["content_hash"] == plan["documents"][idx]
        assert doc["chunk_count"] > 0 and doc["ingestion_status"] == "completed"
        requested = [e["model"] for e in events[begin:end] if e["kind"] == "request"]
        returned = [
            e["model"]
            for i, e in enumerate(events[begin:end], begin)
            if e["kind"] == "served" and i != 315
        ]
        assert requested[0] == g and set(requested) <= {g, v}
        if arm == "B2":
            assert requested == [g] and not r["claims"]
        elif r["claims"]:
            assert v in requested
        if arm == "T-Full" and idx == "145":
            assert returned.count(g) == requested.count(g)
            assert returned.count(v) + 1 + 3 == requested.count(v)
        else:
            assert requested == returned, (arm, idx)
assert cursor == len(events) and counts["request"] - counts["served"] == 3
for name, h in read(folder / "manifest.json")["files"].items():
    assert digest(folder / name) == h
print(dict(counts))
