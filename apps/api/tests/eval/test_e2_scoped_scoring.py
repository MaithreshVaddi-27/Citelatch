"""E2-scoped scoring pure functions: STR-EM semantics + arm aggregation."""

import importlib.util
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "experiments" / "scripts"))

_SPEC = importlib.util.spec_from_file_location(
    "e2_scoped_scoring",
    Path(__file__).resolve().parents[4] / "experiments" / "scripts" / "e2_scoped_scoring.py",
)
mod = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(mod)


def test_normalize_and_presence():
    assert mod.normalize_answer("The Eiffel Tower!") == "eiffel tower"
    assert mod.exact_presence(["Paris"], "The capital is Paris.") is True
    assert mod.exact_presence(["London"], "The capital is Paris.") is False
    assert mod.exact_presence([""], "anything") is False


def test_str_metrics_hit_requires_all_pairs():
    qa = [{"short_answers": ["Paris"]}, {"short_answers": ["France", "French Republic"]}]
    em, hit = mod.str_metrics("Paris is in France.", qa)
    assert em == 1.0 and hit == 1.0
    em, hit = mod.str_metrics("Paris only.", qa)
    assert em == 0.5 and hit == 0.0


def test_score_arm_aggregates_completed_only():
    records = [
        {
            "sample_idx": 0,
            "status": "completed",
            "answer": "Paris [Segment 1]",
            "served_contexts": ["Paris is in France."],
        },
        {"sample_idx": 1, "status": "abstained", "answer": "", "served_contexts": []},
    ]
    alce = {
        0: {"qa_pairs": [{"short_answers": ["Paris"]}]},
        1: {"qa_pairs": [{"short_answers": ["X"]}]},
    }
    out = mod.score_arm(records, alce, support_fn=lambda a, c: 0.5)
    agg = out["aggregate"]
    assert agg["completed"] == 1 and agg["abstained"] == 1
    assert agg["str_em"] == 1.0
    assert agg["citation_existence"] == 1.0
