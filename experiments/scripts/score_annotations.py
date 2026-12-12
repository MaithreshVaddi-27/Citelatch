#!/usr/bin/env python3
"""Score filled Gate-4 annotations: agreement + unblinded system comparison.

Inputs: filled annotation-sample.csv (ann1_*/ann2_*/adjudicated_* columns
per ANNOTATION_KIT.md) and the de-blinding key CSV. Reports per-dimension
Cohen's kappa (categorical: wrong_version, abstention) and mean absolute
difference/N (numeric: atomic_precision), raw agreement, and — after
unblinding — adjudicated atomic precision by system.

Usage:
  apps/api/.venv/bin/python experiments/scripts/score_annotations.py \
      experiments/results/gate3-lite/annotation-sample.csv \
      experiments/results/gate3-lite/annotation-key.csv
"""

import csv
import json
import sys
from collections import Counter
from pathlib import Path


def cohens_kappa(pairs: list[tuple[str, str]]) -> dict:
    n = len(pairs)
    if n == 0:
        return {"n": 0, "kappa": None, "agreement": None}
    agree = sum(1 for a, b in pairs if a == b)
    po = agree / n
    a_counts = Counter(a for a, _ in pairs)
    b_counts = Counter(b for _, b in pairs)
    pe = sum((a_counts.get(k, 0) / n) * (b_counts.get(k, 0) / n) for k in set(a_counts) | set(b_counts))
    kappa = None if abs(1 - pe) < 1e-12 else round((po - pe) / (1 - pe), 4)
    return {"n": n, "kappa": kappa, "agreement": round(po, 4)}


def numeric_diff(pairs: list[tuple[float, float]]) -> dict:
    if not pairs:
        return {"n": 0, "mae": None}
    mae = sum(abs(a - b) for a, b in pairs) / len(pairs)
    return {"n": len(pairs), "mae": round(mae, 4)}


def main() -> int:
    sample_path, key_path = Path(sys.argv[1]), Path(sys.argv[2])
    with sample_path.open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    with key_path.open(newline="", encoding="utf-8") as fh:
        key = {r["item_id"]: r for r in csv.DictReader(fh)}

    categorical = ["wrong_version", "abstention", "citation_entailment"]
    report: dict[str, dict] = {}
    for dim in categorical:
        pairs = [
            (r[f"ann1_{dim}"].strip(), r[f"ann2_{dim}"].strip())
            for r in rows
            if r.get(f"ann1_{dim}", "").strip() and r.get(f"ann2_{dim}", "").strip()
        ]
        report[dim] = cohens_kappa(pairs)

    numeric_pairs = []
    for r in rows:
        try:
            numeric_pairs.append((float(r["ann1_atomic_precision"]), float(r["ann2_atomic_precision"])))
        except (KeyError, TypeError, ValueError):
            continue
    report["atomic_precision"] = numeric_diff(numeric_pairs)

    # Unblinded: adjudicated atomic precision by system (answer_a/answer_b).
    # The kit scores the ANSWER as presented; per-system means need per-answer
    # scoring — approximated here by the item-level adjudicated precision
    # split by which system occupied slot A (documented approximation).
    by_system: dict[str, list[float]] = {"trustrag": [], "original": []}
    for r in rows:
        entry = key.get(r["item_id"])
        raw = (r.get("adjudicated_atomic_precision") or "").strip()
        if not entry or not raw:
            continue
        try:
            value = float(raw)
        except ValueError:
            continue
        by_system[entry["system_a"]].append(value)
    report["adjudicated_atomic_precision_by_system_a"] = {
        system: {
            "n": len(values),
            "mean": round(sum(values) / len(values), 4) if values else None,
        }
        for system, values in by_system.items()
    }
    report["n_items"] = len(rows)
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
