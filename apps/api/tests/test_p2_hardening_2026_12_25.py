"""Regression tests for P2 backend & security hardening (F-09, F-10, F-11, F-13, F-16, F-17)."""

from __future__ import annotations

import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from bson import ObjectId
from starlette.requests import Request


def test_f09_terminal_diagnoses_do_not_trigger_recovery():
    from app.config import get_model_config
    from app.rag.agent.graph.edges import should_recover
    from app.rag.agent.graph.nodes.recovery import _select_recovery_strategy

    cfg = get_model_config()
    for diag in ("VERIFICATION_UNAVAILABLE", "GENERATION_DEGENERATE"):
        state = {
            "attempts": 0,
            "verdict_status": "FAIL",
            "diagnosis_type": diag,
            "deadline_monotonic": None,
        }
        assert _select_recovery_strategy(state, cfg) == "none"
        assert should_recover(state) == "end"


def test_f10_chunking_strategy_reloads_on_config_change():
    from app.rag.ingestion import chunking_strategies as cs

    cs.clear_chunking_strategy()
    try:
        with patch.object(cs, "_get_strategy_from_config", return_value="sliding_window"):
            s1 = cs.get_chunking_strategy()
            assert isinstance(s1, cs.SlidingWindowStrategy)
        with patch.object(cs, "_get_strategy_from_config", return_value="sliding_window"):
            assert cs.get_chunking_strategy() is s1
        with patch.object(cs, "_get_strategy_from_config", return_value="semantic"):
            s2 = cs.get_chunking_strategy()
            assert isinstance(s2, cs.SemanticChunkingStrategy)
            assert s2 is not s1
    finally:
        cs.clear_chunking_strategy()


@pytest.mark.asyncio
async def test_f11_reingest_deletes_stale_trailing_qdrant_points():
    from app.rag.ingestion.pipeline import index_parsed_chunks

    doc_id = "64ee39d09c6292376e191983"
    kb_id = "64ee39d09c6292376e191982"
    mock_client = MagicMock()
    mock_client.upsert = AsyncMock()
    mock_client.delete = AsyncMock()

    mock_collection = MagicMock()
    mock_collection.find_one = AsyncMock(
        return_value={"_id": ObjectId(doc_id), "user_id": ObjectId("64ee39d09c6292376e191981")}
    )
    mock_collection.update_one = AsyncMock()
    mock_collection.delete_many = AsyncMock()
    mock_collection.insert_many = AsyncMock()

    mock_embeddings = MagicMock()
    mock_embeddings.aembed_documents = AsyncMock(return_value=[[0.1] * 384, [0.2] * 384])

    chunks = [
        {"text": "first", "page": 1, "chunk_index": 0, "character_offset": 0},
        {"text": "second", "page": 1, "chunk_index": 1, "character_offset": 10},
    ]

    with (
        patch("app.rag.ingestion.pipeline.init_kb_collection", AsyncMock()),
        patch("app.rag.ingestion.pipeline.get_embedding_model", return_value=mock_embeddings),
        patch("app.rag.ingestion.pipeline.get_collection", return_value=mock_collection),
        patch("app.rag.ingestion.pipeline.get_qdrant_client", AsyncMock(return_value=mock_client)),
    ):
        await index_parsed_chunks(doc_id_str=doc_id, kb_id_str=kb_id, chunks=chunks)

    mock_client.upsert.assert_called_once()
    mock_client.delete.assert_called_once()
    selector = mock_client.delete.call_args.kwargs["points_selector"]
    conds = selector.filter.must
    assert any(c.key == "document_id" and c.match.value == doc_id for c in conds)
    assert any(c.key == "chunk_index" and c.range.gte == 2 for c in conds)


@pytest.mark.asyncio
async def test_f13_web_search_failure_and_empty_emit_trace_events():
    from app.rag.agent.graph.nodes import retrieval as ret_node

    events: list[tuple[str, dict]] = []

    async def fake_trace(aid, event_type, payload):
        events.append((event_type, payload))

    base_state = {
        "analysis_id": "64ee39d09c6292376e191999",
        "kb_id": "64ee39d09c6292376e191982",
        "query": "test query",
        "current_query": "test query",
        "web_search_enabled": True,
        "attempts": 0,
        "recovery_strategy": None,
        "chunks": [],
        "evidence_ids": [],
    }

    with (
        patch("app.rag.agent.graph.add_trace_event", AsyncMock(side_effect=fake_trace)),
        patch(
            "app.rag.agent.graph.retrieve_hybrid_chunks",
            AsyncMock(
                return_value=[
                    {"chunk_id": "c1", "text": "evidence", "document_id": "d1", "page": 1}
                ]
            ),
        ),
        patch("app.rag.agent.graph.rerank_candidate_chunks", AsyncMock(return_value=[])),
        patch("app.rag.agent.graph.audit_evidence_integrity", AsyncMock(return_value=[])),
        patch(
            "app.rag.agent.graph.execute_mcp_tool",
            AsyncMock(side_effect=RuntimeError("tavily boom")),
        ),
    ):
        await ret_node.retrieval_node(dict(base_state))

    assert any(e[0] == "web_search.started" for e in events)
    assert any(e[0] == "web_search.failed" and "tavily boom" in e[1]["error"] for e in events)

    events.clear()
    with (
        patch("app.rag.agent.graph.add_trace_event", AsyncMock(side_effect=fake_trace)),
        patch(
            "app.rag.agent.graph.retrieve_hybrid_chunks",
            AsyncMock(
                return_value=[
                    {"chunk_id": "c1", "text": "evidence", "document_id": "d1", "page": 1}
                ]
            ),
        ),
        patch("app.rag.agent.graph.rerank_candidate_chunks", AsyncMock(return_value=[])),
        patch("app.rag.agent.graph.audit_evidence_integrity", AsyncMock(return_value=[])),
        patch("app.rag.agent.graph.execute_mcp_tool", AsyncMock(return_value=[])),
    ):
        await ret_node.retrieval_node(dict(base_state))

    assert any(e[0] == "web_search.started" for e in events)
    assert any(e[0] == "web_search.completed" and e[1]["sources"] == [] for e in events)


def _make_request(peer: str, xff: str | None = None) -> Request:
    headers = []
    if xff is not None:
        headers.append((b"x-forwarded-for", xff.encode("latin-1")))
    scope = {
        "type": "http",
        "method": "POST",
        "path": "/api/v1/auth/login",
        "headers": headers,
        "client": (peer, 12345),
    }
    return Request(scope)


@pytest.mark.asyncio
async def test_f16_login_uses_proxy_aware_client_key_and_atomic_bump(monkeypatch):
    from app.api.v1 import auth as auth_api
    from app.api.v1.schemas.auth import UserLogin, UserResponse
    from app.services import auth_service

    monkeypatch.setenv("TRUSTED_PROXIES", "10.0.0.1/32")
    monkeypatch.setattr(auth_api._auth_limiter, "enabled", False)
    req = _make_request("10.0.0.1", "203.0.113.7, 10.0.0.1")
    fake_user = UserResponse(
        id="u1",
        email="a@example.com",
        full_name="A",
        is_active=True,
        created_at=datetime.now(UTC),
    )
    mock_auth = AsyncMock(return_value=("tok", fake_user))
    response = MagicMock()
    with patch.object(auth_api.auth_service, "authenticate_user", mock_auth):
        await auth_api.login(req, response, UserLogin(email="a@example.com", password="pw"))
    assert mock_auth.await_args.args[2] == "203.0.113.7"

    # Atomic bump uses find_one_and_update + $max window_expires (never shrinks)
    store: dict[str, dict] = {}
    mock_coll = MagicMock()
    later = datetime.now(UTC) + timedelta(hours=5)

    async def fake_fau(query, update, upsert=False, return_document=None):
        doc_id = query["_id"]
        doc = store.setdefault(doc_id, {"_id": doc_id, "count": 0, "window_expires": later})
        doc["count"] += update["$inc"]["count"]
        doc.update(update.get("$set", {}))
        return dict(doc)

    async def fake_u1(query, update):
        doc = store[query["_id"]]
        for k, v in update.get("$max", {}).items():
            if k not in doc or v > doc[k]:
                doc[k] = v

    mock_coll.find_one_and_update = AsyncMock(side_effect=fake_fau)
    mock_coll.update_one = AsyncMock(side_effect=fake_u1)

    await auth_service._bump_failure_counter(
        mock_coll, "a@example.com|203.0.113.7", 60, 5, datetime.now(UTC), "203.0.113.7"
    )
    assert store["a@example.com|203.0.113.7"]["count"] == 1
    assert store["a@example.com|203.0.113.7"]["window_expires"] == later


def test_f17_pytorch_reranker_is_cached(monkeypatch):
    from app.llm import model_registry

    model_registry._reranker_cache.clear()
    fake_ce_cls = MagicMock(side_effect=lambda *a, **kw: object())
    fake_st = SimpleNamespace(CrossEncoder=fake_ce_cls)
    fake_cfg = SimpleNamespace(
        reranker_enabled=True,
        reranker_use_onnx=False,
        reranker_model="BAAI/bge-reranker-base",
    )
    fake_settings = SimpleNamespace(hf_token=None)
    monkeypatch.setitem(sys.modules, "sentence_transformers", fake_st)
    try:
        with (
            patch.object(model_registry, "get_model_config", return_value=fake_cfg),
            patch.object(model_registry, "get_settings", return_value=fake_settings),
            patch("app.core.system.hardware.get_optimal_torch_device", return_value="cpu"),
        ):
            r1 = model_registry.get_reranker()
            r2 = model_registry.get_reranker()
        assert r1 is r2
        assert fake_ce_cls.call_count == 1
    finally:
        model_registry._reranker_cache.clear()


@pytest.mark.asyncio
async def test_f12_self_heal_skips_failed_docs_and_uses_raw_sparse_text():
    """F-12: Self-heal skips failed/incomplete docs and passes raw text to BM25 sparse."""
    from bson import ObjectId

    from app.rag.agent.graph.nodes.retrieval import retrieval_node

    good_doc = ObjectId("64ee39d09c6292376e191981")
    bad_doc = ObjectId("64ee39d09c6292376e191982")

    class _FakeCursor:
        def __init__(self, docs):
            self._docs = docs

        def __aiter__(self):
            async def _gen():
                for d in self._docs:
                    yield d

            return _gen()

    chunks_coll = MagicMock()
    chunks_coll.count_documents = AsyncMock(return_value=2)
    chunks_coll.find.return_value.sort.return_value = _FakeCursor(
        [
            {
                "document_id": good_doc,
                "chunk_index": 0,
                "text": "Raw policy text",
                "zone": "body",
                "user_id": "u1",
                "page": 1,
                "character_offset": 0,
            },
            {
                "document_id": bad_doc,
                "chunk_index": 0,
                "text": "Failed partial text",
                "zone": "body",
                "user_id": "u1",
                "page": 1,
                "character_offset": 0,
            },
        ]
    )
    docs_coll = MagicMock()
    docs_coll.find = MagicMock(
        return_value=_FakeCursor(
            [
                {"_id": good_doc, "filename": "policy.md", "ingestion_status": "completed"},
                {"_id": bad_doc, "filename": "broken.md", "ingestion_status": "failed"},
            ]
        )
    )
    kb_coll = MagicMock()
    kb_coll.find_one = AsyncMock(return_value={})
    kb_coll.update_one = AsyncMock()
    evidence_coll = MagicMock()
    evidence_coll.insert_many = AsyncMock(
        return_value=MagicMock(inserted_ids=[ObjectId("64ee39d09c6292376e191985")])
    )

    mock_qdrant = MagicMock()
    mock_qdrant.collection_exists = AsyncMock(return_value=True)
    mock_qdrant.get_collection = AsyncMock(return_value=MagicMock(points_count=0))
    mock_qdrant.upsert = AsyncMock()
    mock_embed = MagicMock()
    mock_embed.embed_documents = MagicMock(return_value=[[0.1] * 8])
    sparse_mock = MagicMock(return_value={"indices": [1], "values": [0.5]})

    def fake_coll(name):
        return {
            "document_chunks": chunks_coll,
            "documents": docs_coll,
            "knowledge_bases": kb_coll,
            "evidence": evidence_coll,
        }[str(name).split(".")[-1]]

    with (
        patch("app.rag.agent.graph.add_trace_event", AsyncMock()),
        patch(
            "app.rag.agent.graph.retrieve_hybrid_chunks",
            AsyncMock(
                side_effect=[[], [{"text": "Raw policy text", "document_id": str(good_doc)}]]
            ),
        ),
        patch("app.rag.agent.graph.rerank_candidate_chunks", side_effect=lambda _q, c, **kw: c),
        patch(
            "app.rag.agent.graph.audit_evidence_integrity",
            side_effect=lambda c: [{**s, "integrity_status": "VERIFIED"} for s in c],
        ),
        patch("app.rag.agent.graph.get_collection", side_effect=fake_coll),
        patch("app.persistence.qdrant.get_qdrant_client", AsyncMock(return_value=mock_qdrant)),
        patch("app.persistence.qdrant.init_kb_collection", AsyncMock()),
        patch("app.llm.model_registry.get_embedding_model", return_value=mock_embed),
        patch("app.rag.agent.graph.nodes.retrieval.generate_sparse_vector", sparse_mock),
        patch("app.rag.ingestion.pipeline.hashlib_qdrant_id", return_value="pt-1"),
    ):
        await retrieval_node(
            {
                "analysis_id": "64ee39d09c6292376e191983",
                "kb_id": "64ee39d09c6292376e191984",
                "query": "policy",
                "current_query": "policy",
                "answer": None,
                "chunks": [],
                "evidence_ids": [],
                "attempts": 0,
                "verdict_status": "FAIL",
                "recovery_strategy": None,
            }
        )

    assert len(mock_qdrant.upsert.await_args.kwargs["points"]) == 1
    assert mock_qdrant.upsert.await_args.kwargs["points"][0].payload["document_id"] == str(good_doc)
    sparse_mock.assert_called_once_with("Raw policy text", zone="body")


@pytest.mark.asyncio
async def test_f14_retriever_applies_kb_filter_and_claims_checks_owner():
    """F-14: dense/sparse query_points send knowledge_base_id filter; claims checks user_id."""
    from bson import ObjectId

    from app.rag.retrieval import retriever
    from app.services import claims_evidence

    mock_client = SimpleNamespace(query_points=AsyncMock(return_value=SimpleNamespace(points=[])))
    mock_embed = MagicMock()
    mock_embed.embed_query = MagicMock(return_value=[0.1, 0.2])
    with (
        patch.object(retriever, "get_qdrant_client", AsyncMock(return_value=mock_client)),
        patch.object(retriever, "_get_collection_dimension", AsyncMock(return_value=2)),
        patch.object(retriever, "get_embedding_model", return_value=mock_embed),
        patch.object(
            retriever,
            "generate_sparse_vector",
            return_value={"indices": [1], "values": [1.0]},
        ),
    ):
        await retriever.dense_search("q", "kb-xyz", top_k=5)
        await retriever.sparse_search("q", "kb-xyz", top_k=5)

    for call in mock_client.query_points.await_args_list:
        qf = call.kwargs["query_filter"]
        assert qf.must[0].key == "knowledge_base_id"
        assert qf.must[0].match.value == "kb-xyz"

    analyses_coll = MagicMock()
    analyses_coll.find_one = AsyncMock(return_value=None)
    claims_coll = MagicMock()
    with patch.object(
        claims_evidence,
        "_get_collection",
        side_effect=lambda name: analyses_coll if str(name).endswith("analyses") else claims_coll,
    ):
        res = await claims_evidence.list_analysis_claims(
            str(ObjectId("64ee39d09c6292376e191983")),
            user_id_str=str(ObjectId("64ee39d09c6292376e191999")),
        )
    assert res == []
    claims_coll.find.assert_not_called()


@pytest.mark.asyncio
async def test_f20_unscoped_legacy_token_rejected_for_local_llm_status():
    """F-20: local_llm_status rejects unscoped legacy tokens (empty permissions)."""
    from app.mcp import server as mcp_server
    from app.security.exceptions import AuthenticationError
    from app.security.security import create_service_token

    token = create_service_token("legacy-worker", permissions=[])
    revoked_coll = MagicMock()

    async def _never_revoked(_q):
        return None

    revoked_coll.find_one = _never_revoked
    with (
        patch.object(mcp_server.mongodb_mod, "is_connected", return_value=True),
        patch.object(mcp_server, "get_collection", return_value=revoked_coll),
        pytest.raises(AuthenticationError, match="llm:chat"),
    ):
        await mcp_server.handle_tool_call(
            "local_llm_status", {"provider": "both", "service_token": token}
        )


def test_f19_registry_status_reports_missing_onnx_reranker(tmp_path: Path):
    """F-19: registry_status distinguishes configured reranker_enabled from available ONNX."""
    from app.llm import model_registry

    missing_onnx = str(tmp_path / "does-not-exist.onnx")
    fake_cfg = SimpleNamespace(
        config_version="1.39",
        llm_provider="ollama",
        llm_model="granite4.2:3b",
        embedding_model="BAAI/bge-small-en-v1.5",
        embedding_dimensionality=384,
        embedding_version="1",
        verification_provider="ollama",
        verification_model="granite4.2:3b",
        reranker_enabled=True,
        reranker_use_onnx=True,
        reranker_onnx_model_path=missing_onnx,
        reranker_model="cross-encoder/ms-marco-MiniLM-L-6-v2",
        embedding_cache_dir=".model_cache",
    )
    fake_settings = SimpleNamespace(search_provider="tavily", tavily_api_key="", gemini_api_key="")
    with (
        patch.object(model_registry, "get_model_config", return_value=fake_cfg),
        patch.object(model_registry, "get_settings", return_value=fake_settings),
    ):
        status = model_registry.registry_status()
    assert status["reranker_enabled"] is True
    assert status["reranker_available"] is False
    assert status["reranker_active"] is False


def test_f18_dense_query_logs_warning_when_truncated():
    """F-18: Long query exceeding 128 tokens emits a truncation warning."""
    import numpy as np

    from app.rag.embedding import engine as eng_mod

    wrapper = object.__new__(eng_mod.ONNXBGEEmbeddings)
    wrapper._is_bge = False
    wrapper._query_instruction = ""
    wrapper.max_seq_length = 512
    wrapper.embedding_dim = 4
    wrapper.embed_micro_batch_override = 1
    wrapper.output_names = ["embeddings"]
    fake_tok = MagicMock()
    fake_tok.encode.return_value = list(range(200))
    fake_tok.return_value = {
        "input_ids": np.zeros((1, 128), dtype=np.int64),
        "attention_mask": np.ones((1, 128), dtype=np.int64),
    }
    wrapper.tokenizer = fake_tok
    wrapper.session = MagicMock(run=MagicMock(return_value=[np.zeros((1, 4), dtype=np.float32)]))
    with patch.object(eng_mod.logger, "warning") as warn_mock:
        wrapper.embed_query("word " * 100)
    warn_mock.assert_called_once()
    assert "truncated" in warn_mock.call_args.args[0].lower()
