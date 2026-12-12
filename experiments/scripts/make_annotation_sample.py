#!/usr/bin/env python3
"""Build the blinded Gate-4 annotation sample from Gate-3 pilot records.

Input: RAGTruth-QA pilot records JSONL (ours vs original response per item).
Output: annotator CSV (system identity stripped, A/B order randomised per
item with a fixed seed) + a separate key CSV mapping item->system for
post-hoc analysis. Annotators never see the key file.

Usage:
  apps/api/.venv/bin/python experiments/scripts/make_annotation_sample.py \
      experiments/results/gate3-lite/ragtruth-qa-records.jsonl \
      experiments/results/gate3-lite/annotation-sample.csv \
      experiments/results/gate3-lite/annotation-key.csv
"""

import csv
import json
import random
import sys
from pathlib import Path

SCORE_COLS = [
    "ann1_atomic_precision",
    "ann1_unsupported_claims",
    "ann1_citation_entailment",
    "ann1_wrong_version",
    "ann1_abstention",
    "ann2_atomic_precision",
    "ann2_unsupported_claims",
    "ann2_citation_entailment",
    "ann2_wrong_version",
    "ann2_abstention",
    "adjudicated_atomic_precision",
    "adjudicated_notes",
]


def main() -> int:
    records_path, sample_path, key_path = map(Path, sys.argv[1:4])
    records = [
        json.loads(l) for l in records_path.read_text(encoding="utf-8").splitlines() if l.strip()
    ]
    rng = random.Random(42)
    sample_rows, key_rows = [], []
    for rec in records:
        ours = rec.get("answer") or ""
        orig = rec.get("original_response") or ""
        if not ours.strip() or not orig.strip():
            continue
        item_id = f"rtqa-{rec['source_id']}"
        flip = rng.random() < 0.5
        answer_a, answer_b = (orig, ours) if flip else (ours, orig)
        sample_rows.append(
            {
                "item_id": item_id,
                "stratum": "factual_qa",
                "question": rec.get("question", ""),
                "evidence": "",
                "answer_a": answer_a[:4000],
                "answer_b": answer_b[:4000],
                **{c: "" for c in SCORE_COLS},
            }
        )
        key_rows.append(
            {
                "item_id": item_id,
                "system_a": "original" if flip else "trustrag",
                "system_b": "trustrag" if flip else "original",
                "source_id": rec["source_id"],
            }
        )
    for path, rows in ((sample_path, sample_rows), (key_path, key_rows)):
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=list(rows[0]) if rows else [])
            writer.writeheader()
            writer.writerows(rows)
    print(f"sample: {len(sample_rows)} items -> {sample_path}")
    print(f"key (KEEP FROM ANNOTATORS): {key_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
