#!/usr/bin/env python3
"""E2-scoped LOCAL scoring (labelled proxies, NOT official ALCE P/R).

Per arm over seeded ASQA subset records (e2_scoped_generation.py):
- completed/abstained/failed counts (completed% reported beside rates)
- STR-EM / STR-HIT: short-answer presence over qa_pairs after citation removal
- citation existence: fraction of answer sentences carrying [Segment n]/[n]
- EMB support proxy: mean max-cosine(answer sentence, served-context
  sentences) -- continuous, threshold-free, labelled proxy only.
Paired bootstrap (primary T-Full vs B2) on per-item STR-EM and support.

Usage:
  apps/api/.venv/bin/python experiments/scripts/e2_scoped_scoring.py \
      --alce-data experiments/data/alce/asqa_eval_gtr_top100.json \
      --record B2="$RUN/B2-records.jsonl" \
      --record T-Full-local="$RUN/T-Full-local-records.jsonl" \
      --out "$RUN/summary.json"
"""

import argparse
import json
import re
import string
from pathlib import Path

from _common import bootstrap_ci, embed, split_sentences, write_summary
from app.rag.generation.context import strip_citation_markers
from arm_manifest import read_arms


def normalize_answer(s: str) -> str:
    """SQuAD-style normalization mirroring ALCE utils.normalize_answer."""
    s = (s or "").lower()
    s = "".join(ch for ch in s if ch not in set(string.punctuation))
    s = re.sub(r"\b(a|an|the)\b", " ", s)
    return " ".join(s.split())


def exact_presence(short_answers: list[str], text: str) -> bool:
    n_text = normalize_answer(text)
    return any(normalize_answer(sa) and normalize_answer(sa) in n_text for sa in short_answers)


def str_metrics(answer: str, qa_pairs: list[dict]) -> tuple[float, float]:
    """Score answer prose without giving credit for citation numbers.

    >>> str_metrics("Unknown [Segment 2] [2].", [{"short_answers": ["2"]}])
    (0.0, 0.0)
    >>> str_metrics("2 [Segment 1].", [{"short_answers": ["2"]}])
    (1.0, 1.0)
    """
    if not qa_pairs:
        return 0.0, 0.0
    answer = strip_citation_markers(answer)
    hits = [exact_presence(qp.get("short_answers") or [], answer) for qp in qa_pairs]
    em = sum(hits) / len(hits)
    return em, 1.0 if em == 1.0 else 0.0


def citation_existence(answer: str) -> float:
    sents = [s for s in split_sentences(answer or "") if s.strip()]
    if not sents:
        return 0.0
    cited = sum(1 for s in sents if re.search(r"\[(Segment\s+)?\d+\]", s))
    return cited / len(sents)


def mean_max_cosine(answer: str, contexts: list[str]) -> float:
    """Threshold-free EMB support proxy: mean per-sentence max-cosine."""

    clean = re.sub(r"\[(Segment\s+)?\d+\]", "", answer or "")
    sents = [s.strip() for s in split_sentences(clean) if s.strip()]
    ctx_sents = [s.strip() for c in contexts for s in split_sentences(c) if s.strip()]
    if not sents or not ctx_sents:
        return 0.0
    sims = embed(sents) @ embed(ctx_sents).T
    return float(sims.max(axis=1).mean())


def coverage_check(baseline, full, expected_ids):
    """Apply the two coverage limits to one 400-question dataset at a time."""
    expected = set(expected_ids)
    if len(expected_ids) != 400 or len(expected) != 400:
        raise ValueError("Coverage requires one approved 400-question draw")
    delivered = []
    for rows in (baseline, full):
        if len(rows) != 400 or {r["sample_idx"] for r in rows} != expected:
            raise ValueError("Incomplete or mismatched coverage sample")
        if any(r["status"] not in ("completed", "abstained") for r in rows):
            raise ValueError("Nonterminal or failed record in coverage sample")
        delivered.append({r["sample_idx"] for r in rows if r["status"] == "completed"})
    b, t = delivered
    shared = len(b & t)
    loss = len(b) - len(t)
    return {
        "shared": shared,
        "B2_only": len(b - t),
        "T-Full_only": len(t - b),
        "neither": len(expected - (b | t)),
        "delivery_loss": loss,
        "coverage_passed": shared >= 320 and loss <= 20,
    }


def score_arm(records: list[dict], alce_by_idx: dict[int, dict], support_fn) -> dict:
    per_item = []
    for rec in records:
        item = alce_by_idx.get(rec["sample_idx"], {})
        if not item.get("qa_pairs"):
            raise ValueError("ASQA proxy requires reference qa_pairs for every item")
        answer = rec.get("answer") or ""
        em, hit = str_metrics(answer, item.get("qa_pairs") or [])
        per_item.append(
            {
                "sample_idx": rec["sample_idx"],
                "status": rec.get("status"),
                "str_em": em,
                "str_hit": hit,
                "citation_existence": citation_existence(answer),
                "emb_support_mean_maxcos": support_fn(answer, rec.get("served_contexts") or []),
            }
        )
    done = [p for p in per_item if p["status"] == "completed"]
    agg = {
        "n": len(per_item),
        "completed": len(done),
        "completed_fraction": len(done) / len(records) if records else None,
        "abstained": sum(1 for p in per_item if p["status"] == "abstained"),
        "failed": sum(1 for p in per_item if p["status"] == "failed"),
    }
    for key in ("str_em", "str_hit", "citation_existence", "emb_support_mean_maxcos"):
        vals = [p[key] for p in done]
        agg[key] = sum(vals) / len(vals) if vals else None
    return {"aggregate": agg, "per_item": per_item}


def paired(per_item_a: list[dict], per_item_b: list[dict], key: str) -> dict:
    """Bootstrap B-A over items completed in both arms, aligned by sample_idx."""
    b = {p["sample_idx"]: p for p in per_item_b if p["status"] == "completed"}
    xs, ys = [], []
    for p in per_item_a:
        if p["status"] == "completed" and p["sample_idx"] in b:
            xs.append(p[key])
            ys.append(b[p["sample_idx"]][key])
    if len(xs) < 2:
        return {"n_paired_completed": len(xs), "mean_diff": None}
    return {"n_paired_completed": len(xs), **bootstrap_ci(ys, xs)}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--alce-data", required=True, type=Path)
    ap.add_argument("--record", action="append", required=True, metavar="ARM=PATH")
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--holm-family", help="Prespecified family covering all paired contrasts here")
    args = ap.parse_args()

    data = json.loads(args.alce_data.read_text(encoding="utf-8"))
    items = data["data"] if isinstance(data, dict) else data
    alce_by_idx = dict(enumerate(items))

    records_by_arm, full = read_arms(args.record, "sample_idx", args.alce_data)
    arms = {}
    for arm, records in records_by_arm.items():
        arms[arm] = score_arm(records, alce_by_idx, mean_max_cosine)

    comparisons = {}
    for key in ("str_em", "emb_support_mean_maxcos"):
        comparisons[f"{full} minus B2 ({key})"] = paired(
            arms["B2"]["per_item"], arms[full]["per_item"], key
        )
    summary = {
        "scope": "E2-scoped LOCAL pilot: STR-EM/HIT exact, EMB proxy, unofficial",
        "arms": {a: v["aggregate"] for a, v in arms.items()},
        "comparisons": comparisons,
    }
    write_summary(summary, args.out, args.holm_family)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
