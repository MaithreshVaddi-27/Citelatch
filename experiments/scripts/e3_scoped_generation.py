#!/usr/bin/env python3
"""E3-scoped generation (LOCAL): RAGTruth-QA subset through the live pipeline.

Seeded sample (seed 42, default n=100) of RAGTruth QA *test* sources.
Per item: fresh KB with the item's source_info text (gate3 pattern), one
analysis via MLX. Arm chosen by server env preset (run_experiment.py),
verified before any API call -- same guard as e2_scoped_generation.py.

Endpoints are proxies (LOCAL-SCOPED-EVAL-PLAN.md): char Span-F1 vs human
labels is NOT computed on new generations (gold spans index the original
dataset responses). Records persist answer/claims/provenance for
e3_scoped_scoring.py (unsupported-claim rate + EMB support proxy).

Usage (repo root, server running with arm env):
  apps/api/.venv/bin/python experiments/scripts/e3_scoped_generation.py \
      <creds.json> <arm> [n] [out.jsonl]
"""

import json
import sys
from pathlib import Path

from _common import DATA, RESULTS, _to_text
from arm_manifest import make_manifest, run_scoped, sample_indices
from run_experiment import check_server_env, preset_env
from scoped_live import mlx_model, mlx_verifier, run_item

SEED, N_ITEMS = 42, 100


def _source_text(source_record) -> str:
    info = source_record.get("source_info") if isinstance(source_record, dict) else None
    if isinstance(info, dict):
        return str(info.get("passages") or "")
    return _to_text(info)


def _question(source_record) -> str:
    info = source_record.get("source_info") if isinstance(source_record, dict) else None
    return str(info.get("question") or "") if isinstance(info, dict) else ""


def qa_test_items() -> tuple[dict, list[dict]]:
    # Schema (verified vs gate3_ragtruth_qa.py): response.jsonl has no
    # task_type/question; both live on source_info records.
    src = {}
    for line in open(DATA / "ragtruth" / "source_info.jsonl"):
        d = json.loads(line)
        src[d["source_id"]] = d
    seen: dict[str, dict] = {}
    for line in open(DATA / "ragtruth" / "response.jsonl"):
        d = json.loads(line)
        rec = src.get(d.get("source_id")) or {}
        if d.get("split") == "test" and rec.get("task_type") == "QA":
            seen.setdefault(
                d["source_id"],
                {
                    "source_id": d["source_id"],
                    "question": _question(rec),
                    "source_text": _source_text(rec),
                },
            )
    return src, sorted(seen.values(), key=lambda x: x["source_id"])


def main() -> int:
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    creds = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    arm = sys.argv[2]
    n_items = int(sys.argv[3]) if len(sys.argv) > 3 else N_ITEMS
    mismatches = check_server_env(arm)
    if mismatches:
        print(f"REFUSING arm={arm}: server-launch env mismatch:\n" + "\n".join(mismatches))
        return 2
    _, all_items = qa_test_items()
    model = mlx_model()

    selected = [all_items[i] for i in sample_indices(len(all_items), n_items, SEED)]
    items = {item["source_id"]: item for item in selected}
    inputs = [DATA / "ragtruth" / name for name in ("source_info.jsonl", "response.jsonl")]
    env = preset_env(arm)
    manifest = make_manifest(arm, env, list(items), inputs, SEED, model, verifier=mlx_verifier(env))

    def generate(idx):
        item = items[idx]
        return {
            "source_id": idx,
            **run_item(
                creds,
                f"e3-rt-{idx}",
                "E3-scoped RAGTruth-QA generation",
                "source.txt",
                item["source_text"],
                item["question"],
                model,
            ),
        }

    out_path = (
        Path(sys.argv[4]) if len(sys.argv) > 4 else RESULTS / "e3scoped" / f"{arm}-records.jsonl"
    )
    return run_scoped(out_path, manifest, "source_id", generate)


if __name__ == "__main__":
    raise SystemExit(main())
