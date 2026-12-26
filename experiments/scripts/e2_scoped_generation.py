#!/usr/bin/env python3
"""E2-scoped generation (LOCAL): ALCE ASQA subset through the live pipeline.

Default n=120 is the development pilot. Larger draws exclude both prior pilots.
Verified arms require a distinct cached MLX_VERIFICATION_MODEL.
Per item: fresh KB with ONE merged document (top-10 GTR docs, `## DOC k`
separators), one analysis via MLX (models.yaml budgets). The arm is NOT
chosen here: the running server must already carry the arm preset env
(experiments/scripts/run_experiment.py ARM_PRESETS; restart server per arm).
This script verifies shell env vs preset and refuses to run on mismatch.

Records (JSONL, checkpointed by sample_idx): answer, claims, segment
provenance, served contexts, status/diagnosis/reliability -- everything
e2_scoped_scoring.py needs offline. Scoped pilot, NOT official ALCE n=400:
subset + local proxy scoring, labelled as such (LOCAL-SCOPED-EVAL-PLAN.md).

Usage (from repo root, server running with arm env):
  apps/api/.venv/bin/python experiments/scripts/e2_scoped_generation.py \
      <creds.json> <arm> [n] [out.jsonl]
"""

import json
import sys
from pathlib import Path

from _common import DATA, RESULTS
from arm_manifest import make_manifest, run_scoped, sample_indices, sha256_file
from run_experiment import check_server_env, preset_env
from scoped_live import mlx_model, mlx_verifier, run_item

SEED, N_ITEMS = 42, 120
APPROVED_SAMPLE = RESULTS / "e2-preparation-20261215" / "approved-indices.json"
APPROVED_SHA256 = "b6907cb4943fd44371925aaf6b9210e314b1769b68287013df6ef2257d4a72d5"


def asqa_indices(src, size, count):
    if count <= N_ITEMS:
        return sample_indices(size, count, SEED)
    return approved_indices("ASQA", src, size, count)


def approved_indices(dataset, src, size, count):
    if sha256_file(APPROVED_SAMPLE) != APPROVED_SHA256:
        raise ValueError("Approved sample file changed")
    plan = json.loads(APPROVED_SAMPLE.read_bytes())[dataset]
    if size != plan["population"] or sha256_file(src) != plan["sha256"]:
        raise ValueError(f"{dataset} source differs from the approved draw")
    pool = sorted(set(range(size)) - set(plan["excluded"]))
    ids = [pool[i] for i in sample_indices(len(pool), count, SEED)]
    if count == len(plan["indices"]) and ids != plan["indices"]:
        raise ValueError(f"Draw differs from the approved {dataset} indices")
    return ids


def merged_doc(item: dict, top_k: int = 10) -> str:
    parts = []
    for k, doc in enumerate((item.get("docs") or [])[:top_k], start=1):
        parts.append(f"## DOC {k}\n{doc.get('title', '')}\n{doc.get('text', '')}")
    return "\n\n".join(parts)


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
    src = DATA / "alce" / "asqa_eval_gtr_top100.json"
    data = json.loads(src.read_text(encoding="utf-8"))
    items = data["data"] if isinstance(data, dict) else data
    model = mlx_model()

    env = preset_env(arm)
    ids = asqa_indices(src, len(items), n_items)
    inputs = [src, APPROVED_SAMPLE] if n_items > N_ITEMS else [src]
    manifest = make_manifest(arm, env, ids, inputs, SEED, model, verifier=mlx_verifier(env))

    def generate(idx):
        item = items[idx]
        result = run_item(
            creds,
            f"e2-asqa-{idx}",
            "E2-scoped ASQA generation",
            "docs.txt",
            merged_doc(item),
            item["question"],
            model,
        )
        return {"sample_idx": idx, "sample_id": item.get("sample_id"), **result}

    out_path = (
        Path(sys.argv[4]) if len(sys.argv) > 4 else RESULTS / "e2scoped" / f"{arm}-records.jsonl"
    )
    return run_scoped(out_path, manifest, "sample_idx", generate)


if __name__ == "__main__":
    raise SystemExit(main())
