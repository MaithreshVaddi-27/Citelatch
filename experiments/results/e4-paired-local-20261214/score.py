"""Reproduce the paired E4 descriptive summary from the repository root."""

import csv
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, "experiments/scripts")
from arm_manifest import read_arms, sample_indices, sha256_file
from e4_wikicontradict_live import present
from gate3_lite_score import wilson

folder = Path(__file__).parent
plan = json.loads((folder / "plan.json").read_bytes())
src = Path(plan["source"])
assert sha256_file(src) == plan["sha256"]
with src.open(newline="", encoding="utf-8") as f:
    source = list(csv.DictReader(f))
ids = [source[i]["question_ID"] for i in sample_indices(len(source), 30, plan["seed"])]
assert ids == plan["ids"]
gold = {r["question_ID"]: r for r in source}
arms, full = read_arms(
    [f"{arm}={folder}/{arm}-records.jsonl" for arm in ("B2", "T-Full")], "question_ID", src
)
assert len({r["analysis_id"] for rows in arms.values() for r in rows}) == 60
assert len({r["kb_id"] for rows in arms.values() for r in rows}) == 30
completed = {}
mentions = {}
report = {"scope": "Descriptive paired pilot. Lexical mentions only.", "assigned_per_arm": len(ids)}
for arm, rows in arms.items():
    stamp = json.loads((folder / f"{arm}-records.manifest.json").read_bytes())
    assert stamp["env"] == plan["arms"][arm] and stamp["freeze"]["harness"] == plan["harness"]
    assert [r["question_ID"] for r in rows] == ids
    completed[arm] = set()
    mentions[arm] = {}
    for r in rows:
        idx = r["question_ID"]
        assert all(
            r[k] == gold[idx][k] for k in ("question", "answer1", "answer2", "contradictType")
        )
        assert r["document_sha256"] == plan["documents"][idx]
        count = sum(present(gold[idx][k], r["answer"]) for k in ("answer1", "answer2"))
        category = ("neither_present", "one_side_only", "both_present")[count]
        assert (
            r[category]
            and sum(r[k] for k in ("neither_present", "one_side_only", "both_present")) == 1
        )
        if r["status"] == "completed":
            completed[arm].add(idx)
            mentions[arm][idx] = category
    n = len(completed[arm])
    report[arm] = {
        "completed": n,
        "completion_wilson95": wilson(n, len(ids)),
        "abstained": len(ids) - n,
        "abstention_diagnoses": Counter(
            (r.get("diagnosis") or {}).get("type", "unknown")
            for r in rows
            if r["status"] == "abstained"
        ),
        "mentions_on_completions": Counter(mentions[arm].values()),
    }
b, t = completed["B2"], completed[full]
shared = b & t
report["delivery_ids"] = {
    "both": sorted(shared),
    "B2_only": sorted(b - t),
    "T-Full_only": sorted(t - b),
    "neither": sorted(set(ids) - (b | t)),
}
for arm in arms:
    report[arm]["mentions_on_shared_completions"] = Counter(mentions[arm][i] for i in shared)
print(json.dumps(report, indent=2, sort_keys=True))
