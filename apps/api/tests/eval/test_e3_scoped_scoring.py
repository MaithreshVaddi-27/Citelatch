"""E3-scoped scoring: unsupported-claim rate + arm aggregation."""

import importlib.util
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "experiments" / "scripts"))
_SPEC = importlib.util.spec_from_file_location(
    "e3_scoped_scoring",
    Path(__file__).resolve().parents[4] / "experiments" / "scripts" / "e3_scoped_scoring.py",
)
mod = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(mod)


def test_unsupported_claim_rate():
    claims = [{"state": "SUPPORTED"}, {"state": "NEUTRAL"}, {"state": "supported"}]
    assert mod.unsupported_claim_rate(claims) == 1 / 3
    assert mod.unsupported_claim_rate([]) is None


def test_score_arm_counts_and_means():
    records = [
        {
            "source_id": "1",
            "status": "completed",
            "answer": "A",
            "served_contexts": ["A"],
            "claims": [{"state": "SUPPORTED"}, {"state": "CONTRADICTED"}],
        },
        {
            "source_id": "2",
            "status": "abstained",
            "answer": "",
            "served_contexts": [],
            "claims": [],
        },
    ]
    out = mod.score_arm(records, support_fn=lambda a, c: 0.4)
    agg = out["aggregate"]
    assert agg["completed"] == 1 and agg["abstained"] == 1
    assert agg["unsupported_claim_rate_mean"] == 0.5
    assert agg["emb_support_mean_maxcos"] == 0.4
