"""E3-scoped scoring contract: binary unsupported P/R/F1 vs TRUE labels."""

import importlib.util
from pathlib import Path

_SPEC = importlib.util.spec_from_file_location(
    "ragtruth_scope_scoring",
    Path(__file__).resolve().parents[4] / "experiments" / "scripts" / "ragtruth_scope_scoring.py",
)
mod = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(mod)


def test_score_matches_hand_computed_prf():
    records = [
        {
            "claims": [
                {"text": "Alpha.", "state": "SUPPORTED"},
                {"text": "Beta", "state": "NEUTRAL"},
                {"text": "Gamma", "state": "CONTRADICTED"},
                {"text": "Delta", "state": "SUPPORTED"},
                {"text": "Unmatched claim", "state": "NEUTRAL"},
            ]
        }
    ]
    labels = {"alpha": True, "beta": False, "gamma": False, "delta": True}
    # gold unsupported: beta, gamma. pred unsupported: beta, gamma -> perfect.
    out = mod.score(records, labels)
    assert out["n_claims"] == 5 and out["n_matched_true"] == 4
    assert out["coverage"] == 0.8
    assert out["precision_unsupported"] == 1.0
    assert out["recall_unsupported"] == 1.0
    assert out["f1_unsupported"] == 1.0
    assert out["accuracy"] == 1.0


def test_score_misses_count_as_fn():
    records = [{"claims": [{"text": "Beta", "state": "SUPPORTED"}]}]
    out = mod.score(records, {"beta": False})  # gold unsupported, pred supported
    assert out["recall_unsupported"] == 0.0
    assert out["accuracy"] == 0.0
