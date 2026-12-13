#!/usr/bin/env python3
"""E3-scoped scoring: pipeline claim states vs TRUE gold sentence labels.

Scoped proxy defined in CLOUD-GPU-PLAN.md (generation Span-F1 vs RAGTruth
human spans is not executable on new generations: gold spans index the
ORIGINAL dataset responses). Here gold = TRUE entailment of each generated
claim sentence against its source sentences, produced on the rented GPU.

Inputs:
- runner result JSON (queries[] with claims[{text, state, ...}])
- TRUE labels JSONL: {"text": <claim text>, "entailed": bool} per line
Predicted unsupported := state != SUPPORTED (NEUTRAL/CONTRADICTED/UNCHECKED).
Reports P/R/F1 for the unsupported class, accuracy, and label coverage.
This is a labelled proxy endpoint, not official RAGTruth Span-F1.
"""

import argparse
import json
import re
from pathlib import Path

def _prf(y_pred: list[bool], y_true: list[bool]) -> tuple[float, float, float]:
    tp = sum(1 for p, t in zip(y_pred, y_true) if p and t)
    fp = sum(1 for p, t in zip(y_pred, y_true) if p and not t)
    fn = sum(1 for p, t in zip(y_pred, y_true) if not p and t)
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
    return prec, rec, f1


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").strip().lower()).rstrip(".")


def score(records: list[dict], true_labels: dict[str, bool]) -> dict:
    y_true: list[bool] = []  # True = unsupported (gold)
    y_pred: list[bool] = []
    matched = total = 0
    for rec in records:
        for claim in rec.get("claims") or []:
            total += 1
            gold_entailed = true_labels.get(norm(claim.get("text", "")))
            if gold_entailed is None:
                continue
            matched += 1
            y_true.append(not gold_entailed)
            y_pred.append(str(claim.get("state", "")).upper() != "SUPPORTED")
    precision, recall, f1 = _prf(y_pred, y_true)
    acc = sum(p == t for p, t in zip(y_pred, y_true)) / len(y_true) if y_true else None
    return {
        "n_claims": total,
        "n_matched_true": matched,
        "coverage": (matched / total) if total else None,
        "unsupported_prevalence_gold": (sum(y_true) / len(y_true)) if y_true else None,
        "precision_unsupported": precision,
        "recall_unsupported": recall,
        "f1_unsupported": f1,
        "accuracy": acc,
        "note": "E3-scoped proxy: pipeline states vs TRUE gold on generated claims; NOT official RAGTruth Span-F1",
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--runner-result", required=True, type=Path)
    ap.add_argument("--true-labels", required=True, type=Path)
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args()

    records = json.loads(args.runner_result.read_text(encoding="utf-8")).get("queries") or []
    labels = {}
    for line in args.true_labels.read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            labels[norm(row["text"])] = bool(row["entailed"])
    out = score(records, labels)
    text = json.dumps(out, indent=2)
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
