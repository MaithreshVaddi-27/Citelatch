"""Targeted regression tests for backend & security hardening (2026-12-25)."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import numpy as np
import pytest

from app.config.settings import Settings
from app.rag.verification.verdict import (
    DiagnosisType,
    Thresholds,
    VerdictStatus,
    verdict_from_state,
)
from app.security.exceptions import AuthenticationError
from app.security.security import create_service_token


def test_staging_rejects_placeholder_jwt_secret():
    """F-15: .env.example placeholder JWT_SECRET must fail in staging and production."""
    placeholder = "REPLACE_WITH_64_HEX_CHARS_GENERATED_BY_SECRETS_TOKEN_HEX"
    for env in ("staging", "production"):
        with pytest.raises(ValueError, match="placeholder"):
            Settings(
                app_env=env,
                jwt_secret=placeholder,
                qdrant_api_key="test-key-if-prod" if env == "production" else "",
            )


def test_staging_disables_wildcard_cors_regex():
    """S-01: Wildcard preview-host credentialed CORS regex must be dev-only."""
    from fastapi.middleware.cors import CORSMiddleware

    from app.main import create_app

    for env, expect_regex in (("development", True), ("staging", False), ("production", False)):
        s = Settings(
            app_env=env,
            jwt_secret="x" * 40,
            qdrant_api_key="k" if env == "production" else "",
            cors_origins="https://app.example.com",
        )
        with patch("app.main.get_settings", return_value=s):
            app = create_app()
        cors_mw = [m for m in app.user_middleware if m.cls is CORSMiddleware]
        assert cors_mw, f"CORSMiddleware missing for {env}"
        has_regex = bool(cors_mw[0].kwargs.get("allow_origin_regex"))
        assert has_regex is expect_regex, f"{env}: expected allow_origin_regex={expect_regex}"


@pytest.mark.asyncio
async def test_mcp_revocation_fails_closed_when_mongo_disconnected():
    """F-20: Revocation check must deny external service tokens if Mongo is down."""
    from app.mcp import server as mcp_server

    token = create_service_token("worker", permissions=["llm:chat"])
    with patch.object(mcp_server.mongodb_mod, "is_connected", return_value=False):
        with pytest.raises(AuthenticationError, match="revocation check unavailable"):
            await mcp_server.handle_tool_call(
                "local_llm_status", {"provider": "both", "service_token": token}
            )


@pytest.mark.asyncio
async def test_mcp_local_llm_status_enforces_permission():
    """F-20: local_llm_status must require llm:chat for scoped tokens."""
    from app.mcp import server as mcp_server

    token = create_service_token("worker", permissions=["search:read"])
    revoked_coll = MagicMock()
    revoked_coll.find_one = MagicMock(side_effect=AssertionError("should not hit db"))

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


def test_verdict_from_state_preserves_empty_kb_failure():
    """F-06: Empty-KB diagnosis must not be overwritten with generic claim message."""
    state = {
        "answer": "This knowledge base has no indexed document content.",
        "query": "test",
        "chunks": [],
        "claims": [],
        "diagnosis_type": "RETRIEVAL_FAILURE",
        "diagnosis_failures": ["Knowledge base contains 0 indexed chunks"],
    }
    res = verdict_from_state(
        state,
        Thresholds(
            minimum_evidence_coverage=0.80,
            maximum_contradiction_rate=0.20,
            abstain_below=0.50,
        ),
    )
    assert res.verdict_status == VerdictStatus.FAIL
    assert res.diagnosis_type == DiagnosisType.RETRIEVAL_FAILURE
    assert res.diagnosis_failures == ["Knowledge base contains 0 indexed chunks"]


def test_embedding_dim_mismatch_raises_value_error():
    """F-05: Emitted vector width must match engine.embedding_dim."""
    from app.rag.embedding.engine import ONNXBGEEmbeddings

    eng = object.__new__(ONNXBGEEmbeddings)
    eng._is_bge = False
    eng._query_instruction = ""
    eng.max_seq_length = 128
    eng.embedding_dim = 384
    eng.output_names = ["embeddings"]
    eng.tokenizer = lambda *a, **kw: {
        "input_ids": np.ones((1, 4), dtype=np.int64),
        "attention_mask": np.ones((1, 4), dtype=np.int64),
    }
    mock_session = MagicMock()
    mock_session.run.return_value = [np.zeros((1, 128), dtype=np.float32)]
    eng.session = mock_session

    with pytest.raises(ValueError, match="Embedding dimension mismatch"):
        eng._encode_batch(["hello"], is_query=True)


@pytest.mark.asyncio
async def test_host_docker_internal_treated_as_local():
    """F-01: Docker host.docker.internal Mongo URI must not force w=majority."""
    from app.persistence.mongodb import client as mongo_client

    captured = {}

    class FakeDB:
        async def command(self, _name):
            return {"ok": 1}

    class FakeClient:
        def __init__(self, uri, **kwargs):
            captured["uri"] = uri
            captured["kwargs"] = kwargs

        def __getitem__(self, _name):
            return FakeDB()

        def close(self):
            return None

    s = Settings(
        app_env="development",
        jwt_secret="x" * 40,
        mongodb_uri="mongodb://host.docker.internal:27017",
        mongodb_database="test_db",
    )
    with (
        patch.object(mongo_client, "get_settings", return_value=s),
        patch.object(mongo_client, "AsyncIOMotorClient", FakeClient),
    ):
        await mongo_client.connect_db()
    await mongo_client.disconnect_db()
    assert "w" not in captured["kwargs"]
    assert "retryWrites" not in captured["kwargs"]
