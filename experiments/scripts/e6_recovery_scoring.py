"""Score the three fresh local recovery fixture arms. Outcome match measures delivery policy."""

import argparse
import json
import math
from itertools import combinations
from pathlib import Path

from _common import REPO, ST, bootstrap_ci, write_summary
from arm_manifest import progress, sha256_file
from gate3_lite_score import pct, wilson
from run_experiment import preset_env

ARMS = ("T-no-recovery", "T-recovery-1", "T-Full")
DATASET = REPO / "apps/api/tests/eval/datasets/baseline_v1.jsonl"


def read_fixture(root):
    gold = [json.loads(line) for line in DATASET.read_text().splitlines() if line.strip()]
    ids = [row["id"] for row in gold]
    if len(ids) != 27 or len(set(ids)) != 27:
        raise ValueError("Expected 27 unique baseline fixture IDs")
    arms = {}
    reference = None
    for arm in ARMS:
        folder = root / arm
        manifest = json.loads((folder / "arm-manifest.json").read_text())
        (path,) = folder.glob(f"{arm}_*.json")
        if not manifest["complete"] or sha256_file(path) != manifest["records_sha256"]:
            raise ValueError(f"Incomplete or changed results for {arm}")
        result = json.loads(path.read_text())
        rows = result["queries"]
        freeze = manifest["freeze"].copy()
        freeze.pop("generated_at", None)
        version = str(freeze["configs"]["summary"]["config_version"])
        if (
            manifest["arm"] != arm
            or manifest["env"] != preset_env(arm)
            or manifest["exit_code"] != 0
            or not manifest["shell_env_matched"]
            or manifest["inputs"] != {DATASET.name: sha256_file(DATASET)}
            or manifest["expected_ids"] != ids
            or manifest["actual_n"] != len(ids)
            or manifest["server_config_versions_seen"] != [version]
            or result["server_config_versions_seen"] != [version]
            or result["config_name"] != arm
            or not result["kb_id"]
            or not progress(manifest, rows, "query_id")
            or not manifest["complete"]
        ):
            raise ValueError(f"Invalid fixture arm {arm}")
        identity = (
            freeze,
            manifest["model"],
            manifest["provider"],
            result["kb_id"],
            result["top_k"],
        )
        if reference is not None and reference != identity:
            raise ValueError("Fixture arms differ beyond recovery settings")
        reference = identity
        for row, target in zip(rows, gold, strict=True):
            if (
                row["query_id"] != target["id"]
                or row["expected_outcome"] != target["expected_outcome"]
                or row["outcome_match"] is not (row["status"] == target["expected_outcome"])
                or not math.isfinite(row["observed_terminal_ms"])
                or row["observed_terminal_ms"] < 0
            ):
                raise ValueError(f"Invalid query record in {arm}")
        arms[arm] = rows
    return arms


def summarize(arms):
    rates, matches, times, comparisons = {}, {}, {}, {}
    for arm, rows in arms.items():
        n = len(rows)
        matches[arm] = [r["outcome_match"] for r in rows]
        times[arm] = [r["observed_terminal_ms"] for r in rows]
        hits = sum(matches[arm])
        completed = sum(r["status"] == "completed" for r in rows)
        rates[arm] = {
            "n": n,
            "completed": completed,
            "completed_fraction": completed / n,
            "matches": hits,
            "match_fraction": hits / n,
            "match_wilson95": wilson(hits, n),
            "terminal_p50_ms": pct(times[arm], 0.5),
            "terminal_p95_ms": pct(times[arm], 0.95),
        }
    for low, high in combinations(ARMS, 2):
        hi, lo = matches[high], matches[low]
        delta = bootstrap_ci(hi, lo)
        latency = bootstrap_ci(times[high], times[low])
        comparisons[f"{high} minus {low}"] = {
            **ST.mcnemar_test(hi, lo),
            "match_delta": delta["mean_diff"],
            "match_ci95": [delta["ci_low"], delta["ci_high"]],
            "cohens_h": 2
            * (math.asin(math.sqrt(sum(hi) / len(hi))) - math.asin(math.sqrt(sum(lo) / len(lo)))),
            "mean_terminal_delta_ms": latency["mean_diff"],
            "terminal_delta_ci95_ms": [latency["ci_low"], latency["ci_high"]],
        }
    return {
        "scope": "Local fixture pilot. A is the higher retry cap. Latency is descriptive.",
        "bootstrap": {"seed": 42, "resamples": 10000},
        "arms": rates,
        "comparisons": comparisons,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    write_summary(summarize(read_fixture(args.root)), args.out, "E6-fixture-outcome-v1")
