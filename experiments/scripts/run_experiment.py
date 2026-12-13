#!/usr/bin/env python3
"""E0 experiment runner: identical-budget arm presets over run_baseline_eval.py.

Arm switches are server-side env vars (VERIFICATION_ENABLED,
TEMPORAL_FILTER_ENABLED, MAX_CLAIM_RETRIEVALS, RERANKER_ENABLED,
RECOVERY_MAX_ATTEMPTS, FUSED_DECOMPOSE_VERIFY — see
apps/api/app/config/model_config.py). The API server reads them per call,
but the server PROCESS environment is fixed at launch: restart the API
(e.g. via scripts/serve.py, which inherits this shell's env) with the arm
env exported before running. This wrapper stamps the arm + env into the
output directory manifest so a run can never silently use the wrong arm.

Usage:
  VERIFICATION_ENABLED=0 RERANKER_ENABLED=0 RECOVERY_MAX_ATTEMPTS=0 \
    apps/api/.venv/bin/python scripts/serve.py serve   # in the server shell
  apps/api/.venv/bin/python experiments/scripts/run_experiment.py \
      --arm B1 --kb-id <id> --token <jwt> ...
Any extra args are passed through to run_baseline_eval.py unchanged.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
BASELINE_RUNNER = REPO / "scripts" / "eval" / "run_baseline_eval.py"

# Single-factor steps B1 -> B2 -> B3 -> T-Full (same generator/chunker/index;
# only the named switch changes). Reranker ON from B2 so B3/T-Full deltas
# isolate verification/recovery, not retrieval.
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
    "T-Full": {  # B3 + fused verify + claim-targeted retrieval + recovery + temporal
        "VERIFICATION_ENABLED": "1",
        "RERANKER_ENABLED": "1",
        "RECOVERY_MAX_ATTEMPTS": "2",
        "FUSED_DECOMPOSE_VERIFY": "1",
        "TEMPORAL_FILTER_ENABLED": "1",
    },
    # Single-factor ablations off T-Full:
    "T-no-temporal": {
        "VERIFICATION_ENABLED": "1",
        "RERANKER_ENABLED": "1",
        "RECOVERY_MAX_ATTEMPTS": "2",
        "FUSED_DECOMPOSE_VERIFY": "1",
        "TEMPORAL_FILTER_ENABLED": "0",
    },
    "T-no-claim-retrieval": {
        "VERIFICATION_ENABLED": "1",
        "RERANKER_ENABLED": "1",
        "RECOVERY_MAX_ATTEMPTS": "2",
        "FUSED_DECOMPOSE_VERIFY": "1",
        "TEMPORAL_FILTER_ENABLED": "1",
        "MAX_CLAIM_RETRIEVALS": "0",
    },
    "T-no-recovery": {
        "VERIFICATION_ENABLED": "1",
        "RERANKER_ENABLED": "1",
        "RECOVERY_MAX_ATTEMPTS": "0",
        "FUSED_DECOMPOSE_VERIFY": "1",
        "TEMPORAL_FILTER_ENABLED": "1",
    },
    "T-Full-local": {  # T-Full with two-step NLI verification (no fused LLM call):
        # on single-server local runs the generator must not be its own
        # verifier, so the fused decompose+verify path is off (E2-scoped).
        "VERIFICATION_ENABLED": "1",
        "RERANKER_ENABLED": "1",
        "RECOVERY_MAX_ATTEMPTS": "2",
        "FUSED_DECOMPOSE_VERIFY": "0",
        "TEMPORAL_FILTER_ENABLED": "1",
    },
    "T-recovery-1": {  # recovery dose-response midpoint (E6: 0 / 1 / 2 attempts)
        "VERIFICATION_ENABLED": "1",
        "RERANKER_ENABLED": "1",
        "RECOVERY_MAX_ATTEMPTS": "1",
        "FUSED_DECOMPOSE_VERIFY": "1",
        "TEMPORAL_FILTER_ENABLED": "1",
    },
}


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
    return [
        f"{k}={v} (shell has {env.get(k)!r})"
        for k, v in preset_env(arm).items()
        if env.get(k) != v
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
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arm", required=True, choices=sorted(ARM_PRESETS))
    parser.add_argument("--out-dir", default=None, help="default: experiments/results/<arm>")
    parser.add_argument("--dry-run", action="store_true", help="print command + env, run nothing")
    args, passthrough = parser.parse_known_args(argv)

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

    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = {
        "arm": args.arm,
        "env": env,
        "shell_env_matched": not mismatches,
        "started_at": datetime.now(UTC).isoformat(),
        "command": redact_command(cmd),
    }
    (out_dir / "arm-manifest.json").write_text(json.dumps(stamp, indent=2) + "\n", encoding="utf-8")
    child_env = {**os.environ, **env}
    return subprocess.run(cmd, env=child_env, check=False).returncode


if __name__ == "__main__":
    raise SystemExit(main())
