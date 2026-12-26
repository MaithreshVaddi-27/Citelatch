"""Unit tests for Q7 (q7.v1) sample builder and statistical scorer.

Uses purely synthetic in-memory records — never persisted as research evidence.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

_SCRIPTS_DIR = Path(__file__).resolve().parents[3] / "experiments" / "scripts"
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

import q7_build_sample as q7b  # noqa: E402
import q7_score_annotations as q7s  # noqa: E402


def _synthetic_arm_rows():
    passages = [
        {
            "segment": 1,
            "doc_id": "d1",
            "filename": "limits-2026.txt",
            "version": "2026-01-01",
            "effective_from": "2026-01-01",
            "effective_until": None,
            "text": "Default token lifetime: 30 days.",
        }
    ]
    b2 = [
        {
            "question_id": "q1",
            "dataset": "synthetic",
            "question": "What is the token lifetime?",
            "passages": passages,
            "delivered": True,
            "answer": "30 days [Segment 1].",
            "cited_segments": [1],
            "analysis_id": "b2-1",
            "automated_verdict": "PASS",
        },
        {
            "question_id": "q2",
            "dataset": "synthetic",
            "question": "What is contractor leave?",
            "passages": passages,
            "delivered": True,
            "answer": "Contractors get 6 months.",
            "cited_segments": [],
            "analysis_id": "b2-2",
            "automated_verdict": "PASS",
        },
        {
            "question_id": "q3",
            "dataset": "synthetic",
            "question": "Which version applies?",
            "passages": passages,
            "delivered": True,
            "answer": "Both 2025 and 2026 state different limits.",
            "cited_segments": [1],
            "analysis_id": "b2-3",
            "automated_verdict": "PASS",
        },
    ]
    tfull = [
        {
            "question_id": "q1",
            "dataset": "synthetic",
            "question": "What is the token lifetime?",
            "passages": passages,
            "delivered": True,
            "answer": "30 days [Segment 1].",
            "cited_segments": [1],
            "analysis_id": "tf-1",
            "automated_verdict": "PASS",
        },
        {
            "question_id": "q2",
            "dataset": "synthetic",
            "question": "What is contractor leave?",
            "passages": passages,
            "delivered": False,
            "answer": None,
            "cited_segments": [],
            "analysis_id": "tf-2",
            "automated_verdict": "ABSTAINED",
        },
        {
            "question_id": "q3",
            "dataset": "synthetic",
            "question": "Which version applies?",
            "passages": passages,
            "delivered": True,
            "answer": "2026 specifies 30 days while 2025 specified 14 days [Segment 1].",
            "cited_segments": [1],
            "analysis_id": "tf-3",
            "automated_verdict": "PASS",
        },
    ]
    return b2, tfull


def test_build_paired_sample_retains_abstentions_and_blinds_identities():
    b2, tfull = _synthetic_arm_rows()
    blinded, keys = q7b.build_paired_sample("B2", b2, "T-Full", tfull, seed=42, run_commit="abc")
    assert len(blinded) == 3
    assert len(keys) == 3

    # Abstention is retained verbatim, never dropped
    by_id = {r["item_id"]: r for r in blinded}
    key_by_id = {k["item_id"]: k for k in keys}
    q2_key = next(k for k in keys if k["original_question_id"] == "q2")
    q2_blind = by_id[q2_key["item_id"]]
    tf_slot = "slot_a" if q2_key["slot_a_arm"] == "T-Full" else "slot_b"
    assert q2_blind[tf_slot]["delivered"] is False
    assert q2_blind[tf_slot]["text"] == q7b.WITHHELD_PLACEHOLDER

    # Passages with temporal metadata preserved; no arm names/verdicts leaked
    for item in blinded:
        assert item["passages"][0]["effective_from"] == "2026-01-01"
        serialized = str(item)
        assert "T-Full" not in serialized
        assert "automated_verdict" not in serialized
        assert "trustrag" not in serialized.lower()
        assert key_by_id[item["item_id"]]["run_commit"] == "abc"


def test_build_paired_sample_rejects_unpaired_inputs():
    b2, tfull = _synthetic_arm_rows()
    with pytest.raises(ValueError, match="Unpaired inputs"):
        q7b.build_paired_sample("B2", b2[:2], "T-Full", tfull, seed=42)


def test_score_q7_computes_irr_and_unblinded_endpoints_independently():
    b2, tfull = _synthetic_arm_rows()
    _, keys = q7b.build_paired_sample("B2", b2, "T-Full", tfull, seed=42)

    def _slot(arm: str, qid: str):
        if qid == "q1":
            return {
                "delivery_appropriateness": "APPROPRIATE",
                "claim_support": "SUPPORTED",
                "citation_accuracy": "ACCURATE",
                "conflict_handling": "NA",
            }
        if qid == "q2":
            if arm == "T-Full":
                return {
                    "delivery_appropriateness": "APPROPRIATE",
                    "claim_support": "NA_ABSTAINED",
                    "citation_accuracy": "NA_ABSTAINED",
                    "conflict_handling": "NA",
                }
            return {
                "delivery_appropriateness": "INAPPROPRIATE",
                "claim_support": "UNSUPPORTED",
                "citation_accuracy": "MISSING_CITATIONS",
                "conflict_handling": "NA",
            }
        return {
            "delivery_appropriateness": "APPROPRIATE",
            "claim_support": "SUPPORTED" if arm == "T-Full" else "PARTIAL",
            "citation_accuracy": "ACCURATE",
            "conflict_handling": "MENTIONS_BOTH" if arm == "T-Full" else "ONE_SIDE_ONLY",
        }

    r1_rows, r2_rows, adj_rows = [], [], []
    for k in keys:
        qid = k["original_question_id"]
        ev = "SUFFICIENT" if qid == "q1" else ("INSUFFICIENT" if qid == "q2" else "CONFLICTING")
        sa = _slot(k["slot_a_arm"], qid)
        sb = _slot(k["slot_b_arm"], qid)
        r1_rows.append(
            {"item_id": k["item_id"], "evidence_adequacy": ev, "slot_a": sa, "slot_b": sb}
        )
        # Introduce one R2 disagreement on q3 claim_support to exercise kappa < 1
        sb_r2 = dict(sb)
        if qid == "q3":
            sb_r2["claim_support"] = "PARTIAL"
        r2_rows.append(
            {"item_id": k["item_id"], "evidence_adequacy": ev, "slot_a": sa, "slot_b": sb_r2}
        )
        adj_rows.append(
            {
                "item_id": k["item_id"],
                "final_evidence_adequacy": ev,
                "final_slot_a": sa,
                "final_slot_b": sb,
            }
        )

    res = q7s.score_q7(
        r1_rows,
        r2_rows,
        adj_rows,
        keys,
        arm_baseline="B2",
        arm_treatment="T-Full",
        seed=42,
        n_resamples=500,
    )
    assert res["overlap"] == {
        "both_delivered": 2,
        "treatment_only": 0,
        "baseline_only": 1,
        "neither": 0,
    }
    assert res["H1_delivery_appropriateness"]["both_appropriate"] == 2
    assert res["H1_delivery_appropriateness"]["treatment_only"] == 1
    assert res["H1_delivery_appropriateness"]["baseline_only"] == 0
    assert res["H1_delivery_appropriateness"]["p_exact_mcnemar"] == 1.0
    assert res["H2_shared_claim_support_ordinal"]["n_joint"] == 2
    assert res["H2_shared_claim_support_ordinal"]["dropped_baseline_only"] == 1
    assert res["H2_shared_claim_support_ordinal"]["mean_delta_treatment_minus_baseline"] == 0.5
    assert res["H3_abstention_audit_baseline_only"]["justified_refusal"] == 1
    assert res["H3_abstention_audit_baseline_only"]["over_abstention"] == 0
    assert res["H3_abstention_audit_baseline_only"]["adjudicator_direct_justified"] == 1
    assert res["H4_conflict_mentions_both"]["treatment_only"] == 1
    assert res["pre_adjudication_irr"]["evidence_adequacy"]["kappa"] == 1.0
    assert res["pre_adjudication_irr"]["claim_support_ordinal"]["n"] == 5
    alpha = res["pre_adjudication_irr"]["claim_support_ordinal"]["krippendorff_alpha_ordinal"]
    assert alpha is not None


def test_build_paired_sample_rejects_duplicate_question_id():
    b2, tfull = _synthetic_arm_rows()
    with pytest.raises(ValueError, match="Duplicate question_id"):
        q7b.build_paired_sample("B2", [*b2, b2[0]], "T-Full", [*tfull, tfull[0]], seed=42)


def test_score_q7_rejects_unpaired_raters_missing_key_and_arm_mismatch():
    b2, tfull = _synthetic_arm_rows()
    _, keys = q7b.build_paired_sample("B2", b2, "T-Full", tfull, seed=42)
    slot = {
        "delivery_appropriateness": "APPROPRIATE",
        "claim_support": "SUPPORTED",
        "citation_accuracy": "ACCURATE",
        "conflict_handling": "NA",
    }
    r1 = [
        {
            "item_id": k["item_id"],
            "evidence_adequacy": "SUFFICIENT",
            "slot_a": slot,
            "slot_b": slot,
        }
        for k in keys
    ]
    adj = [
        {
            "item_id": k["item_id"],
            "final_evidence_adequacy": "SUFFICIENT",
            "final_slot_a": slot,
            "final_slot_b": slot,
        }
        for k in keys
    ]
    with pytest.raises(ValueError, match="Unpaired rater inputs"):
        q7s.score_q7(r1, r1[:2], adj, keys, arm_baseline="B2", arm_treatment="T-Full")
    with pytest.raises(ValueError, match="Missing deblinding_key"):
        q7s.score_q7(r1, r1, adj, keys[:2], arm_baseline="B2", arm_treatment="T-Full")
    with pytest.raises(ValueError, match="Arm mismatch"):
        q7s.score_q7(r1, r1, adj, keys, arm_baseline="B2", arm_treatment="WRONG")
