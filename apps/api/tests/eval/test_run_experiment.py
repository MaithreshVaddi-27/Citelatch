"""Unit tests for experiments/scripts/run_experiment.py arm presets (E0)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[4] / "experiments" / "scripts" / "run_experiment.py"
spec = importlib.util.spec_from_file_location("run_experiment", SCRIPT)
assert spec and spec.loader
run_experiment = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run_experiment)


def test_baseline_switches():
    b1, b2, b3, tf = (run_experiment.preset_env(a) for a in ("B1", "B2", "B3", "T-Full"))
    # B1->B2: only reranker flips on.
    assert {k for k in b1.keys() | b2.keys() if b1.get(k) != b2.get(k)} == {"RERANKER_ENABLED"}
    assert b2["RERANKER_ENABLED"] == "1" and b1["RERANKER_ENABLED"] == "0"
    # B2->B3: verification on, fused off, claim retrieval off; recovery stays 0.
    assert b3["VERIFICATION_ENABLED"] == "1"
    assert b3["FUSED_DECOMPOSE_VERIFY"] == "0"
    assert b3["MAX_CLAIM_RETRIEVALS"] == "0"
    assert b3["RECOVERY_MAX_ATTEMPTS"] == "0"
    # T-Full: fused on, recovery 2, temporal on.
    assert tf["FUSED_DECOMPOSE_VERIFY"] == "1"
    assert tf["RECOVERY_MAX_ATTEMPTS"] == "2"
    assert tf["TEMPORAL_FILTER_ENABLED"] == "1"


def test_ablations_differ_from_tfull_by_one_factor():
    tf = run_experiment.preset_env("T-Full")
    for arm, key in (
        ("T-no-reranker", "RERANKER_ENABLED"),
        ("T-no-temporal", "TEMPORAL_FILTER_ENABLED"),
        ("T-no-claim-retrieval", "MAX_CLAIM_RETRIEVALS"),
        ("T-no-recovery", "RECOVERY_MAX_ATTEMPTS"),
        ("T-recovery-1", "RECOVERY_MAX_ATTEMPTS"),
    ):
        env = run_experiment.preset_env(arm)
        diffs = {k for k in tf.keys() | env.keys() if tf.get(k) != env.get(k)}
        # MAX_CLAIM_RETRIEVALS absent in T-Full preset means yaml default (>0);
        # ablation sets it to 0 — still a single-factor change.
        assert diffs == {key}, (arm, diffs)
        assert env[key] in ("0", "1")  # recovery dose-response: 0 / 1 / 2 (T-Full)


def test_recovery_arms_hold_verification_mode_and_reject_stale_overrides():
    full = run_experiment.preset_env("T-Full")
    for cap, arm in enumerate(("T-no-recovery", "T-recovery-1", "T-Full")):
        env = run_experiment.preset_env(arm)
        assert env == {**full, "RECOVERY_MAX_ATTEMPTS": str(cap)}
        assert run_experiment.check_server_env(arm, env) == []
        env["MAX_CLAIM_RETRIEVALS"] = "0"
        assert run_experiment.check_server_env(arm, env)


def test_unknown_arm_rejected():
    import pytest

    with pytest.raises(ValueError, match="unknown arm"):
        run_experiment.preset_env("B9")


def test_check_server_env_flags_mismatch():
    env = {"VERIFICATION_ENABLED": "1", "RERANKER_ENABLED": "1", "RECOVERY_MAX_ATTEMPTS": "2"}
    assert run_experiment.check_server_env("B1", env)  # mismatches reported, not silent
    full = dict(run_experiment.preset_env("B1"))
    assert run_experiment.check_server_env("B1", full) == []


def test_redact_command_strips_secrets():
    cmd = ["python", "runner.py", "--token", "eyJsecret", "--password=abc", "--kb-id", "kb1"]
    red = run_experiment.redact_command(cmd)
    assert "eyJsecret" not in red and "abc" not in " ".join(red)
    assert red[-1] == "kb1" and "--token" in red
