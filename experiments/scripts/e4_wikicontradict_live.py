#!/usr/bin/env python3
"""E4-full (scoped): live-pipeline conflict behaviour on WikiContradict.

Seeded sample (seed 42, n=30) of the 253-item RAG-QA file. Per item: fresh KB
containing only merged_context (the two contradictory passages), one analysis
via the HTTP API (MLX Llama-3.2-3B, models.yaml budgets). Scores the DELIVERED
answer lexically: both gold answers present / exactly one side / neither, plus
pipeline outcome (completed/abstained/failed) and diagnosis. Lexical presence
is a weak proxy (short answers like "No."/"Yes." collide with common words) —
labelled as such; human judgement is E5 work.

Requires the API stack + MLX server. Checkpointed: completed question_IDs in
the records JSONL are skipped on rerun. JWT is read from the creds file and
never printed.

Usage (from repo root):
  python experiments/scripts/e4_wikicontradict_live.py CREDS [n] [out.jsonl] [--arm B2|T-Full]
"""

import argparse
import csv
import json
import re
from pathlib import Path

from _common import DATA, RESULTS
from app.rag.generation.context import strip_citation_markers
from arm_manifest import make_manifest, run_scoped, sample_indices
from run_experiment import check_server_env, preset_env
from scoped_live import mlx_model, mlx_verifier, run_item

SEED, N_ITEMS = 42, 30


def present(needle: str, text: str) -> bool:
    n = re.sub(r"[^a-z0-9 ]", " ", (needle or "").lower()).strip()
    t = re.sub(r"[^a-z0-9 ]", " ", strip_citation_markers(text or "").lower())
    return bool(n) and re.search(rf"(?<![a-z0-9]){re.escape(n)}(?![a-z0-9])", t) is not None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("creds", type=Path)
    parser.add_argument("n", type=int, nargs="?", default=N_ITEMS)
    parser.add_argument("out", type=Path, nargs="?")
    parser.add_argument("--arm", choices=("B2", "T-Full"))
    args = parser.parse_args()
    if args.arm and (mismatches := check_server_env(args.arm)):
        parser.error("Server launch environment mismatch: " + ", ".join(mismatches))
    env = preset_env(args.arm) if args.arm else {}
    creds = json.loads(args.creds.read_text(encoding="utf-8"))
    src = DATA / "wikicontradict" / "WikiContradict_dataset_v1_rag_qa.csv"
    with src.open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    model = mlx_model()

    items = {row["question_ID"]: row for row in rows}
    if len(items) != len(rows):
        raise ValueError("Duplicate WikiContradict question IDs")
    ids = [rows[i]["question_ID"] for i in sample_indices(len(rows), args.n, SEED)]
    manifest = make_manifest(
        args.arm or "E4-default", env, ids, [src], SEED, model, verifier=mlx_verifier(env)
    )

    def generate(idx):
        row = items[idx]
        result = run_item(
            creds,
            f"e4-wc-{idx}",
            "E4 WikiContradict live pilot",
            "merged.txt",
            row["merged_context"],
            row["question"],
            model,
            # A local verification round with individual fallbacks can outlast five minutes.
            timeout=1200,
        )
        answer = result.get("answer", "")
        a1, a2 = present(row["answer1"], answer), present(row["answer2"], answer)
        return {
            "question_ID": idx,
            "contradictType": row["contradictType"],
            "answer1": row["answer1"],
            "answer2": row["answer2"],
            "both_present": bool(a1 and a2),
            "one_side_only": bool(a1 ^ a2),
            "neither_present": bool(not a1 and not a2),
            **result,
        }

    filename = f"{args.arm}-records.jsonl" if args.arm else "wikicontradict-live-records.jsonl"
    out_path = args.out or RESULTS / "e4" / filename
    return run_scoped(out_path, manifest, "question_ID", generate)


if __name__ == "__main__":
    raise SystemExit(main())
