"""Deterministic scoring and mocked live-report tests for the baseline CLI."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from argparse import Namespace
from pathlib import Path
from types import SimpleNamespace

import pytest

from .test_ragas_runner import ragas_runner

SCRIPT = Path(__file__).resolve().parents[4] / "scripts" / "eval" / "run_baseline_eval.py"
spec = importlib.util.spec_from_file_location("run_baseline_eval", SCRIPT)
assert spec and spec.loader
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


def chunk(text, document_id="policy", version_id="v1"):
    return {"document_id": document_id, "version_id": version_id, "text": text}


def judgment(snippet, document_id="policy", version_id="v1"):
    return {"document_id": document_id, "version_id": version_id, "snippet": snippet}


def score(candidates, gold, k=5, **provenance):
    snapshot = {
        "stage": "reranked_kb_pre_integrity",
        "attempt_id": "initial",
        "corpus_id": "pinned-corpus",
        "candidates": candidates,
        **provenance,
    }
    return runner.score_retrieval(snapshot, gold, corpus_id="pinned-corpus", k=k)


def test_rank_and_denominator_preserve_misses_and_duplicates():
    hit = chunk("Tokens last THIRTY DAYS.")
    gold = [judgment("thirty days"), judgment("THIRTY DAYS"), judgment("valid ID required")]
    result = score([chunk("irrelevant"), hit, hit], gold)
    assert (result["recall_at_k"], result["hit_rate_at_k"], result["rr_at_k"]) == (0.5, 1, 0.5)
    assert result["retrieval_attempt_id"] == "initial"


def test_identical_text_in_wrong_document_or_version_does_not_match():
    result = score(
        [chunk("thirty days", "other"), chunk("thirty days", version_id="v2")],
        [judgment("thirty days")],
    )
    assert (result["recall_at_k"], result["hit_rate_at_k"], result["rr_at_k"]) == (0, 0, 0)


def test_multiple_hits_share_rank_and_duplicates_still_consume_positions():
    first = chunk("thirty days and valid ID required")
    candidates = [chunk("irrelevant"), first, first, chunk("archived")]
    gold = [judgment(s) for s in ("thirty days", "valid ID required", "archived")]
    assert score(candidates, gold, k=1)["rr_at_k"] == 0
    assert score(candidates, gold, k=2)["rr_at_k"] == 0.5
    assert score(candidates, gold, k=3)["recall_at_k"] == pytest.approx(2 / 3)
    assert score(candidates, gold, k=4)["recall_at_k"] == 1


@pytest.mark.parametrize(
    ("candidates", "gold", "provenance", "reason", "recall"),
    [
        ([], [judgment("text")], {}, None, 0),
        (None, [judgment("text")], {}, "rank_snapshot_unavailable", None),
        (None, [], {}, "no_positive_judgments", None),
        ([], None, {}, "gold_identity_unresolved", None),
        ([], [judgment("text", version_id=None)], {}, "gold_identity_unresolved", None),
        ([], [judgment("text")], {"stage": "fused"}, "rank_snapshot_unavailable", None),
        ([], [judgment("text")], {"attempt_id": None}, "rank_snapshot_unavailable", None),
        ([], [judgment("text")], {"corpus_id": "other"}, "corpus_identity_mismatch", None),
        (
            [chunk("text", version_id=None)],
            [judgment("text")],
            {},
            "candidate_identity_unavailable",
            None,
        ),
    ],
)
def test_empty_missing_and_untrusted_inputs_are_distinct(
    candidates, gold, provenance, reason, recall
):
    result = score(candidates, gold, **provenance)
    assert result["recall_at_k"] == recall
    assert result["retrieval_exclusion"] == reason


def test_cutoff_must_be_positive():
    with pytest.raises(ValueError, match="positive"):
        score([], [], k=0)


def test_frozen_baseline_requires_matching_uploaded_files_and_versions():
    from datetime import UTC, datetime

    from app.services.kb_service import serialize_doc

    corpus = runner.DATASET_DEFAULT.parents[1] / "fixtures" / "corpus"
    docs = [
        serialize_doc(
            {
                "_id": str(i),
                "knowledge_base_id": "kb",
                "filename": path.name,
                "file_size": path.stat().st_size,
                "content_hash": hashlib.sha256(path.read_bytes()).hexdigest(),
                "version": "2.0",
                "ingestion_status": "completed",
                "created_at": datetime.now(UTC),
            }
        ).model_dump()
        for i, path in enumerate(sorted(corpus.glob("*.*")))
        if path.suffix in {".txt", ".md"}
    ]
    bound = runner.baseline_documents(docs, "kb")
    assert len(bound) == 7
    assert bound[docs[0]["filename"]]["version_id"] == "2.0"
    for change in (
        {"content_hash": "changed"},
        {"filename": docs[1]["filename"]},
        {"id": docs[1]["id"]},
        {"version": None},
        {"ingestion_status": "pending"},
        {"knowledge_base_id": "different"},
    ):
        with pytest.raises(ValueError):
            runner.baseline_documents([docs[0] | change, *docs[1:]], "kb")
    with pytest.raises(ValueError):
        runner.baseline_documents(docs[:-1], "kb")


@pytest.fixture
def clock(monkeypatch):
    now = [0.0]

    def advance(seconds):
        now[0] += seconds

    monkeypatch.setattr(runner, "time", SimpleNamespace(monotonic=lambda: now[0], sleep=advance))
    return advance


def row(query_id="q", expected="completed", *, gold=True):
    return {
        "id": query_id,
        "query_class": "factual",
        "query": query_id,
        "expected_outcome": expected,
        "gold_evidence": [{"document": "policy", "snippet": "thirty days"}] if gold else [],
        "gold_answer_keywords": ["thirty days"],
    }


def test_cli_keeps_mixed_versions_local(monkeypatch, tmp_path):
    dataset = tmp_path / "mixed.jsonl"
    dataset.write_text("\n".join(json.dumps(row(q)) for q in ("a", "b")), encoding="utf-8")
    monkeypatch.setattr(
        sys,
        "argv",
        [
            str(SCRIPT),
            "--kb-id",
            "fixture",
            "--dataset",
            str(dataset),
            "--out-dir",
            str(tmp_path),
            "--token",
            "aaa.bbb.ccc",
            "--delay-seconds",
            "0",
            "--post-experiment",
        ],
    )

    def request(method, base, path, token, payload, **kwargs):
        assert not path.endswith("/experiments")
        if method == "POST":
            return {"id": payload["query"], "status": "completed"}
        version = "1.32" if "/a/" in path else "1.33"
        return {"analysis": {"config_snapshot": {"config_version": version}}}

    monkeypatch.setattr(runner, "api_request", request)
    assert runner.main() == 2
    report = json.loads(next(tmp_path.glob("*.json")).read_text())
    assert report["config_version"] == "mixed"
    assert report["server_config_versions_seen"] == ["1.32", "1.33"]
    assert report["incomplete_queries"] == 0


def test_cli_exports_every_attempt_with_separate_latency_samples(monkeypatch, tmp_path, clock):
    rows = [
        row("submission"),
        row("timeout"),
        row("observation"),
        row("outage"),
        row("failed"),
        row("abstained", "abstained", gold=False),
        row("completed"),
    ]
    dataset = tmp_path / "fixtures.jsonl"
    dataset.write_text("\n".join(map(json.dumps, rows)), encoding="utf-8")
    out = tmp_path / "out"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            str(SCRIPT),
            "--kb-id",
            "fixture",
            "--dataset",
            str(dataset),
            "--out-dir",
            str(out),
            "--token",
            "aaa.bbb.ccc",  # JWT-shaped (runner validates token shape upfront)
            "--poll-timeout",
            "2",
            "--poll-interval",
            "1",
            "--delay-seconds",
            "0",
            "--post-experiment",
        ],
    )

    def request(method, base, path, token, payload, **kwargs):
        if method == "POST":
            query = payload["query"]
            if query == "submission":
                raise runner.ApiError("submission could not be confirmed")
            clock(0.125)
            return {"id": query, "status": "pending"}
        query = path.split("/")[4]
        if path.endswith("/detail"):
            if query == "completed":
                raise runner.ApiError("detail unavailable")
            return {
                "analysis": {},
                "trace": [
                    {"timestamp": "2026-12-08T00:00:00Z"},
                    {"timestamp": "2026-12-08T00:00:00.100Z"},
                ],
            }
        if query == "timeout":
            return {"id": query, "status": "processing"}
        if query == "observation":
            raise runner.ApiError("poll read failed")
        if query == "outage":
            return {"id": query, "status": "failed", "diagnosis": {"type": "RETRIEVAL_OUTAGE"}}
        return {
            "id": query,
            "status": query,
            "answer": "Thirty days." if query == "completed" else None,
        }

    monkeypatch.setattr(runner, "api_request", request)
    assert runner.main() == 2
    artifact, samples = ragas_runner.load_samples(next(out.glob("*.json")))
    assert artifact["dataset_sha256"] == hashlib.sha256(dataset.read_bytes()).hexdigest()
    assert artifact["incomplete_queries"] == 4
    assert [sample["query_id"] for sample in samples] == [r["id"] for r in rows]
    assert all(s["retrieved_contexts"] is None for s in samples)
    # Reference is populated from gold data so the RAGAS runner does not skip
    # every sample (previously always None -> all faithfulness scores None).
    assert all(s["reference"] == "thirty days" for s in samples)
    by_id = {r["query_id"]: r for r in artifact["queries"]}
    assert {key: r["outcome"] for key, r in by_id.items()} == {
        "submission": "submission_error",
        "timeout": "observation_timeout",
        "observation": "observation_error",
        "outage": "retrieval_outage",
        "failed": "failed",
        "abstained": "abstained",
        "completed": "completed",
    }
    assert by_id["timeout"]["status"] == "processing"
    assert by_id["observation"]["analysis_id"] == "observation"
    assert by_id["completed"]["analysis_id"] == "completed"
    assert by_id["completed"]["detail_error"] == "detail unavailable"
    assert by_id["completed"]["trace_span_ms"] is None
    assert by_id["completed"]["evaluation_sample"]["response"] == "Thirty days."
    assert by_id["abstained"]["outcome_match"] is True
    assert by_id["abstained"]["abstention_correctness"] is None
    agg = artifact["aggregate"]
    assert agg["latency"]["acceptance_ms"]["count"] == 6
    assert agg["latency"]["observed_terminal_ms"]["count"] == 4
    assert agg["latency"]["observed_terminal_ms"]["p50_ms"] == 1125
    assert agg["latency"]["trace_span_ms"]["count"] == 3
    assert agg["latency"]["trace_span_ms"]["p50_ms"] == 100
    assert agg["recall_at_k"] is None
    assert agg["eligibility"]["recall_at_k"] == {
        "scored": 0,
        "excluded": {"rank_snapshot_unavailable": 6, "no_positive_judgments": 1},
    }
    assert agg["outcome_match_rate"] == 0.5
    assert agg["eligibility"]["outcome_match"]["scored"] == 4
    assert sum(agg["outcomes"].values()) == agg["n_queries"] == len(rows)


def test_immediate_terminal_does_not_use_evidence_as_provenance(monkeypatch, clock):
    calls = []

    def request(method, base, path, token, payload, **kwargs):
        calls.append(path)
        if not path.endswith("/detail"):
            return {"id": "a", "status": "completed", "answer_cited": "Thirty days. [Segment 1]"}
        return {"evidence": [{"id": "e", "text": "thirty days"}]}

    monkeypatch.setattr(runner, "api_request", request)
    args = Namespace(
        kb_id="fixture",
        api_url="test",
        poll_timeout=4,
        poll_interval=1,
        top_k=5,
        judge_profile=None,
    )
    result, _ = runner.run_query(args, "test", row(), None)
    assert calls == ["/api/v1/analyses", "/api/v1/analyses/a/detail"]
    assert result["observed_terminal_ms"] == 0
    assert result["cited_segments"] == [1]
    assert result["citation_correctness"] is None
    assert result["recall_at_k"] is None


def test_trace_timestamps_with_no_timezone_are_interpreted_as_utc():
    assert (
        runner.parse_trace_span_ms(
            [
                {"timestamp": "bad"},
                {"timestamp": "2026-12-08T00:00:00"},
                {"timestamp": "2026-12-08T00:00:00.250Z"},
            ]
        )
        == 250
    )


def test_judge_error_preserves_terminal_and_unchecked_is_not_judged(monkeypatch, clock):
    def request(method, base, path, token, payload, **kwargs):
        if not path.endswith("/detail"):
            return {"id": "a", "status": "completed"}
        return {
            "claims": [
                {"state": "UNCHECKED", "text": "unchecked", "evidence_ids": ["e"]},
                {"state": "SUPPORTED", "text": "supported", "evidence_ids": ["e"]},
                {"state": "NEUTRAL", "text": "neutral", "evidence_ids": ["e"]},
            ],
            "evidence": [{"id": "e", "text": "source"}],
        }

    def judge(profile, evidence, claim):
        assert evidence == "source"
        assert claim != "unchecked"
        if claim == "neutral":
            raise runner.ApiError("judge unavailable")
        return "SUPPORTED"

    monkeypatch.setattr(runner, "api_request", request)
    monkeypatch.setattr(runner, "local_judge_label", judge)
    args = Namespace(kb_id="fixture", api_url="test", poll_timeout=4, poll_interval=1, top_k=5)
    result, _ = runner.run_query(args, "test", row(), {"model": "mock"})
    assert result["outcome"] == "completed"
    assert result["judge_claim_agreement"] == 1
    assert [c["claim"] for c in result["judge_claims"]] == ["supported"]
    assert result["judge_exclusions"] == {"no_semantic_verifier_label": 1, "judge_error": 1}
    assert result["judge_error"] == "judge unavailable"
    assert result["semantic_support"] is None


def test_runner_captures_token_usage_and_verification_timings(monkeypatch, clock):
    usage = {"prompt_tokens": 90, "completion_tokens": 20, "total_tokens": 110, "calls": 2}

    def request(method, base, path, token, payload, **kwargs):
        if not path.endswith("/detail"):
            return {
                "id": "a",
                "status": "completed",
                "token_usage": usage,
                "llm_provider": "mlx",
                "llm_model": "generator",
                "config_snapshot": {
                    "verification_provider": "mlx",
                    "verification_model": "verifier",
                },
            }
        return {
            "trace": [
                {
                    "event": "claims.verified",
                    "data": {
                        "latency_ms": 150,
                        "decomposition_ms": 40,
                        "claim_retrieval_ms": 10,
                        "nli_ms": 100,
                    },
                }
            ]
        }

    monkeypatch.setattr(runner, "api_request", request)
    args = Namespace(kb_id="fixture", api_url="test", poll_timeout=4, poll_interval=1, top_k=5)
    result, _ = runner.run_query(args, "test", row(), None)
    assert result["token_usage"] == usage
    assert result["llm_model"] == "generator"
    assert result["verification_model"] == "verifier"
    assert result["verification_timings_ms"] == {
        "latency_ms": 150,
        "decomposition_ms": 40,
        "claim_retrieval_ms": 10,
        "nli_ms": 100,
    }
