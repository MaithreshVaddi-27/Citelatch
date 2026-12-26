#!/usr/bin/env python3
"""Risk-coverage (AUARC) for Gate-3-lite legs from stored runner artifacts.

Correctness = keyword-hit-any against gold answer keywords (the pilot's
correctness proxy). Confidence = the system's OWN stored scores:
claims_with_evidence_rate (primary) then citation_correctness (tiebreak) —
self-referential by construction, so AUARC here measures whether the
system's internal signals rank its errors last, NOT calibrated confidence.

Usage:
  apps/api/.venv/bin/python experiments/scripts/gate3_auarc.py \
      experiments/results/gate3-lite \
      apps/api/tests/eval/datasets/baseline_v1.jsonl \
      experiments/results/gate3-lite/auarc.json
"""

import json
import sys
from pathlib import Path


def selective_curve(rows: list[tuple[float, float, bool]]) -> dict:
    """rows: (evidence_rate, citation, correct). Returns AUARC + curve points."""
    scored = sorted(rows, key=lambda r: (-r[0], -r[1]))
    n = len(scored)
    if n == 0:
        return {"n_scored": 0, "auarc": None, "curve": []}
    curve = []
    correct_so_far = 0
    risk_area = 0.0
    for i, (_, _, correct) in enumerate(scored, start=1):
        correct_so_far += int(correct)
        coverage = i / n
        risk = 1.0 - correct_so_far / i
        curve.append({"coverage": round(coverage, 4), "selective_accuracy": round(1 - risk, 4)})
        risk_area += risk / n  # rectangle rule over uniform coverage steps
    return {
        "n_scored": n,
        "overall_accuracy": round(sum(int(r[2]) for r in scored) / n, 4),
        "auarc_risk": round(risk_area, 4),
        "curve": curve,
    }


def main() -> int:
    root, dataset_path, out_path = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    gold: dict[str, list[str]] = {}
    for line in dataset_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        gold[row["id"]] = [str(k).lower() for k in row.get("gold_answer_keywords", [])]

    results: dict[str, dict] = {}
    for artifact in sorted(root.rglob("*.json")):
        if artifact.name.startswith(("summary", "auarc")) or any(
            "rejected" in part for part in artifact.parts
        ):
            continue
        try:
            art = json.loads(artifact.read_text(encoding="utf-8"))
        except Exception:
            continue
        if "queries" not in art:
            continue
        rows: list[tuple[float, float, bool]] = []
        for q in art["queries"]:
            keywords = gold.get(q.get("query_id"), [])
            if not keywords:
                continue
            resp = ((q.get("evaluation_sample") or {}).get("response") or "").lower()
            hit = bool(resp and any(k in resp for k in keywords))
            rows.append(
                (
                    float(q.get("claims_with_evidence_rate") or 0.0),
                    float(q.get("citation_correctness") or 0.0),
                    hit,
                )
            )
        results[art.get("config_name") or artifact.parent.name] = selective_curve(rows)

    out_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    for name, curve in results.items():
        print(name, "n=", curve["n_scored"], "acc=", curve["overall_accuracy"], "AUARC(risk)=", curve["auarc_risk"])
    print(f"wrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
