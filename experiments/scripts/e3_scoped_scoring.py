#!/usr/bin/env python3
"""E3-scoped LOCAL scoring (labelled proxies, NOT official Span-F1).

Per arm over RAGTruth-QA scoped records (e3_scoped_generation.py):
- completed/abstained/failed counts
- unsupported-claim rate: fraction of claims with state != SUPPORTED
  (T-Full internal signal where verification ran; descriptive)
- EMB support proxy: mean max-cosine(answer sentence, served contexts),
  continuous and threshold-free (same proxy as E2-scoped)
Paired bootstrap T-Full minus B2 on support over items completed in both.

Char Span-F1 vs human labels is intentionally absent: gold spans index the
original RAGTruth responses, not these generations (see
LOCAL-SCOPED-EVAL-PLAN.md). The detector harness _already_ scores the
original responses against gold spans (ragtruth_detection.py).

Usage:
  apps/api/.venv/bin/python experiments/scripts/e3_scoped_scoring.py \
      --record B2=experiments/results/e3scoped/B2-records.jsonl \
      --record T-Full=experiments/results/e3scoped/T-Full-records.jsonl \
      --out experiments/results/e3scoped/summary.json
"""

import argparse
import json
from pathlib import Path

from _common import bootstrap_ci
from e2_scoped_scoring import mean_max_cosine


def unsupported_claim_rate(claims: list[dict]) -> float | None:
    if not claims:
        return None
    bad = sum(1 for c in claims if str(c.get("state", "")).upper() != "SUPPORTED")
    return bad / len(claims)


def score_arm(records: list[dict], support_fn) -> dict:
    per_item = []
    for rec in records:
        claims = rec.get("claims") or []
        per_item.append(
            {
                "source_id": rec.get("source_id"),
                "status": rec.get("status"),
                "n_claims": len(claims),
                "unsupported_claim_rate": unsupported_claim_rate(claims),
                "emb_support_mean_maxcos": support_fn(rec.get("answer") or "", rec.get("served_contexts") or []),
            }
        )
    done = [p for p in per_item if p["status"] == "completed"]
    rates = [p["unsupported_claim_rate"] for p in done if p["unsupported_claim_rate"] is not None]
    supports = [p["emb_support_mean_maxcos"] for p in done]
    agg = {
        "n": len(per_item),
        "completed": len(done),
        "abstained": sum(1 for p in per_item if p["status"] == "abstained"),
        "failed": sum(1 for p in per_item if p["status"] == "failed"),
        "unsupported_claim_rate_mean": (sum(rates) / len(rates)) if rates else None,
        "emb_support_mean_maxcos": (sum(supports) / len(supports)) if supports else None,
    }
    return {"aggregate": agg, "per_item": per_item}


def paired_support(per_item_a: list[dict], per_item_b: list[dict]) -> dict:
    b = {p["source_id"]: p for p in per_item_b if p["status"] == "completed"}
    xs, ys = [], []
    for p in per_item_a:
        if p["status"] == "completed" and p["source_id"] in b:
            xs.append(p["emb_support_mean_maxcos"])
            ys.append(b[p["source_id"]]["emb_support_mean_maxcos"])
    if len(xs) < 2:
        return {"n_paired_completed": len(xs), "mean_diff": None}
    return {"n_paired_completed": len(xs), **bootstrap_ci(ys, xs)}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record", action="append", required=True, metavar="ARM=PATH")
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args()

    arms: dict[str, dict] = {}
    for spec in args.record:
        arm, _, path = spec.partition("=")
        records = [json.loads(l) for l in Path(path).read_text(encoding="utf-8").splitlines() if l.strip()]
        arms[arm] = score_arm(records, mean_max_cosine)

    comparisons = {}
    if "T-Full" in arms and "B2" in arms:
        comparisons["T-Full minus B2 (emb_support_mean_maxcos)"] = paired_support(
            arms["B2"]["per_item"], arms["T-Full"]["per_item"]
        )
    summary = {
        "scope": "E3-scoped LOCAL pilot: unsupported-claim rate + EMB support proxy; NOT official RAGTruth Span-F1",
        "arms": {a: v["aggregate"] for a, v in arms.items()},
        "comparisons": comparisons,
    }
    text = json.dumps(summary, indent=2)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
