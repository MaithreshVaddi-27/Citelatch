#!/usr/bin/env python3
"""E0 experiment runner: identical-budget arm presets over run_baseline_eval.py.

Arm switches are server-side env vars (VERIFICATION_ENABLED,
TEMPORAL_FILTER_ENABLED, MAX_CLAIM_RETRIEVALS, RERANKER_ENABLED,
RECOVERY_MAX_ATTEMPTS, FUSED_DECOMPOSE_VERIFY — see
apps/api/app/config/model_config.py). The API server reads them per call,
but the server PROCESS environment is fixed at launch: restart the API
(e.g. via scripts/serve.py, which inherits this shell's env) with the arm
env exported before running. This wrapper stamps the arm + env into the
output manifest. The fixture runner reports server config versions only.

Usage:
  VERIFICATION_ENABLED=0 RERANKER_ENABLED=0 RECOVERY_MAX_ATTEMPTS=0 \
    apps/api/.venv/bin/python scripts/serve.py serve   # in the server shell
  apps/api/.venv/bin/python experiments/scripts/run_experiment.py \
      --arm B1 --out-dir <fresh-dir> -- --kb-id <id> --token <jwt> \
      --llm-provider mlx --llm-model <cached-model>
For other local backends pass --generator-weights before the separator.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arm_manifest import make_manifest, progress, sha256_file, write_manifest

REPO = Path(__file__).resolve().parent.parent.parent
BASELINE_RUNNER = REPO / "scripts" / "eval" / "run_baseline_eval.py"

# B1 to B2 isolates reranking. The full system changes multiple factors.
ARM_PRESETS: dict[str, dict[str, str]] = {
    "B1": {  # vanilla hybrid, no verification, no recovery
        "VERIFICATION_ENABLED": "0",
        "RERANKER_ENABLED": "0",
        "RECOVERY_MAX_ATTEMPTS": "0",
    },
    "B2": {  # B1 + reranker
        "VERIFICATION_ENABLED": "0",
        "RERANKER_ENABLED": "1",
        "RECOVERY_MAX_ATTEMPTS": "0",
    },
    "B3": {  # B2 + single-pass NLI (two-step, no claim-targeted retrieval/recovery)
        "VERIFICATION_ENABLED": "1",
        "RERANKER_ENABLED": "1",
        "RECOVERY_MAX_ATTEMPTS": "0",
        "FUSED_DECOMPOSE_VERIFY": "0",
        "MAX_CLAIM_RETRIEVALS": "0",
    },
    "T-Full": {
        "VERIFICATION_ENABLED": "1",
        "RERANKER_ENABLED": "1",
        "RECOVERY_MAX_ATTEMPTS": "2",
        "FUSED_DECOMPOSE_VERIFY": "1",
        "TEMPORAL_FILTER_ENABLED": "1",
    },
}
for name, override in {
    "T-no-temporal": {"TEMPORAL_FILTER_ENABLED": "0"},
    "T-no-claim-retrieval": {"MAX_CLAIM_RETRIEVALS": "0"},
    "T-no-reranker": {"RERANKER_ENABLED": "0"},
    "T-no-recovery": {"RECOVERY_MAX_ATTEMPTS": "0"},
    "T-recovery-1": {"RECOVERY_MAX_ATTEMPTS": "1"},
    "T-Full-local": {"FUSED_DECOMPOSE_VERIFY": "0"},
}.items():
    ARM_PRESETS[name] = ARM_PRESETS["T-Full"] | override

ARM_KEYS = set().union(*ARM_PRESETS.values())


def preset_env(arm: str) -> dict[str, str]:
    if arm not in ARM_PRESETS:
        raise ValueError(f"unknown arm {arm!r}; choices: {sorted(ARM_PRESETS)}")
    return dict(ARM_PRESETS[arm])


def check_server_env(arm: str, environ: dict[str, str] | None = None) -> list[str]:
    """Return mismatches between this process env and the arm preset.

    The runner cannot read the server's env; this checks the env that a
    server launched from this shell would inherit, which is the documented
    launch mode. Empty list = this shell matches the arm.
    """
    env = environ if environ is not None else os.environ
    expected = preset_env(arm)
    return [
        f"{k}={expected.get(k, '<unset>')} (shell has {env.get(k)!r})"
        for k in sorted(ARM_KEYS)
        if env.get(k) != expected.get(k)
    ]


def redact_command(parts: list[str]) -> list[str]:
    """Strip secret values (--token/--password) from a command for logs/manifests."""
    out: list[str] = []
    skip_next = False
    for part in parts:
        if skip_next:
            out.append("<redacted>")
            skip_next = False
        elif part in ("--token", "--password"):
            out.append(part)
            skip_next = True
        elif part.startswith(("--token=", "--password=")):
            out.append(part.split("=", 1)[0] + "=<redacted>")
        else:
            out.append(part)
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--arm", required=True, choices=sorted(ARM_PRESETS))
    parser.add_argument("--out-dir", default=None, help="default: experiments/results/<arm>")
    parser.add_argument("--dry-run", action="store_true", help="print command + env, run nothing")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--generator-weights", type=Path)
    args, passthrough = parser.parse_known_args(argv)
    if passthrough[:1] == ["--"]:
        passthrough = passthrough[1:]
    inputs = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    inputs.add_argument(
        "--dataset", type=Path, default=REPO / "apps/api/tests/eval/datasets/baseline_v1.jsonl"
    )
    inputs.add_argument("--llm-model")
    inputs.add_argument("--llm-provider")
    run, _ = inputs.parse_known_args(passthrough)
    if any(x.split("=")[0] in {"--out-dir", "--config-name"} for x in passthrough):
        parser.error("The arm wrapper owns --out-dir and --config-name")

    env = preset_env(args.arm)
    mismatches = check_server_env(args.arm)
    out_dir = Path(args.out_dir) if args.out_dir else REPO / "experiments" / "results" / args.arm

    cmd = [
        sys.executable,
        str(BASELINE_RUNNER),
        "--config-name",
        args.arm,
        "--out-dir",
        str(out_dir),
        *passthrough,
    ]
    print(f"arm={args.arm} env={env}")
    if mismatches:
        print(
            "WARNING: shell env does not match arm (server must be restarted "
            f"with these exports): {mismatches}",
            file=sys.stderr,
        )
    print("command:", " ".join(redact_command(cmd)))
    if args.dry_run:
        return 0

    if mismatches:
        parser.error("Refusing to run with a mismatched arm environment")
    if not run.llm_model or (run.llm_provider != "mlx" and not args.generator_weights):
        parser.error("Specify --llm-model and either --llm-provider mlx or --generator-weights")
    ids = [json.loads(line)["id"] for line in run.dataset.read_text().splitlines() if line.strip()]
    stamp = make_manifest(
        args.arm, env, ids, [run.dataset], args.seed, run.llm_model, args.generator_weights
    )
    out_dir.mkdir(parents=True, exist_ok=True)
    if any(out_dir.iterdir()):
        parser.error("Use an empty output directory to preserve prior runs")
    path = out_dir / "arm-manifest.json"
    stamp.update(
        started_at=datetime.now(UTC).isoformat(),
        command=redact_command(cmd),
        shell_env_matched=True,
        provider=run.llm_provider,
    )
    with path.open("x", encoding="utf-8") as out:
        json.dump(stamp, out, indent=2)
    rc = subprocess.run(cmd, check=False).returncode  # noqa: S603 - fixed Python runner
    files = list(out_dir.glob(f"{args.arm}_*.json"))
    if len(files) == 1:
        result = json.loads(files[0].read_text())
        progress(stamp, result["queries"], "query_id")
        stamp["records_sha256"] = sha256_file(files[0])
        stamp["server_config_versions_seen"] = result["server_config_versions_seen"]
        versions = stamp["server_config_versions_seen"]
        stamp["complete"] = (
            stamp["complete"]
            and len(versions) == 1
            and rc == 0
            and result["config_name"] == args.arm
        )
    stamp["exit_code"] = rc
    write_manifest(path, stamp)
    return rc or (0 if stamp["complete"] else 2)


if __name__ == "__main__":
    raise SystemExit(main())
