"""Reproduce the diagnostic from the repository root with apps/api/.venv/bin/python."""

import hashlib
import json
import sys
from collections import Counter
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, "apps/api")
sys.path.insert(0, "experiments/scripts")
from app.rag.verification.coercion import reconcile_verdict_with_explanation
from gate3_lite_score import wilson

folder = Path(__file__).parent
plan = json.loads((folder / "plan.json").read_bytes())
source = Path(plan["source"]).read_bytes()
assert hashlib.sha256(source).hexdigest() == plan["sha256"]
items = json.loads(source)["rows"]
predictions = list(map(json.loads, (folder / "predictions.jsonl").read_text().splitlines()))
n = plan["n"]
assert len(predictions) == len(items) == n
tables = {"raw": {}, "with_checks": {}}
reconciled, uncited = [], []
for i, (x, row) in enumerate(zip(items, predictions, strict=True)):
    sample = x["row"]
    assert i == x["row_idx"] == row["index"] and row["id"] == sample["id"]
    gold = plan["labels"][sample["label"]]
    order = row["order"]
    assert (
        order
        and len(set(order)) == len(order)
        and set(order) <= set(range(len(sample["evidence"])))
    )
    result = row["observed"]
    raw = result["verdict"]
    with redirect_stdout(sys.stderr):
        checked = reconcile_verdict_with_explanation(raw, result["explanation"])
    if checked != raw:
        reconciled.append(i)
    if checked in {"SUPPORTED", "CONTRADICTED"} and not any(
        1 <= k <= len(order) for k in result["supporting_segments"]
    ):
        checked = "UNCHECKED"
        uncited.append(i)
    for key, decision in (("raw", raw), ("with_checks", checked)):
        tables[key].setdefault(gold, Counter())[decision] += 1

summary = {"assigned": n, "reconciled": reconciled, "uncited": uncited}
for key, matrix in tables.items():
    hits = sum(row[gold] for gold, row in matrix.items())
    checked_n = n - sum(row["UNCHECKED"] for row in matrix.values())
    summary[key] = {
        "confusion": matrix,
        "matches": hits,
        "match_wilson95": wilson(hits, n),
        "checked": checked_n,
        "coverage_wilson95": wilson(checked_n, n),
    }
print(json.dumps(summary, indent=2, sort_keys=True))
