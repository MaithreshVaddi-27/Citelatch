"""Targeted regression tests for backend & security hardening (2026-12-25)."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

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
@pytest.mark.parametrize(
    ("uri", "expected_timeout", "expect_defaults"),
    [
        ("mongodb://host.docker.internal:27017", 3000, True),
        ("mongodb://localhost:27017", 3000, True),
        ("mongodb://u:localhost@db.example.com:27017/mydb", 10000, True),
        ("mongodb://my-localhost-proxy.example.com:27017/mydb", 10000, True),
        ("mongodb://127.0.0.1:27017/?w=1&retryWrites=false", 3000, False),
    ],
)
async def test_mongo_write_concern_preserved_across_hostnames(
    monkeypatch, uri, expected_timeout, expect_defaults
):
    """F-01: Never strip w='majority' / retryWrites based on hostname substrings."""
    from app.persistence.mongodb import client as mongo_client

    monkeypatch.delenv("DOCKER_MONGODB_URI", raising=False)
    captured = {}

    class FakeDB:
        async def command(self, _name):
            return {"ok": 1}

    class FakeClient:
        def __init__(self, actual_uri, **kwargs):
            captured["uri"] = actual_uri
            captured["kwargs"] = kwargs

        def __getitem__(self, _name):
            return FakeDB()

        def close(self):
            return None

    s = Settings(
        app_env="development",
        jwt_secret="x" * 40,
        mongodb_uri=uri,
        mongodb_database="test_db",
    )
    with (
        patch.object(mongo_client, "get_settings", return_value=s),
        patch.object(mongo_client, "AsyncIOMotorClient", FakeClient),
        patch.object(mongo_client, "_resolve_mongodb_uri", return_value=uri),
    ):
        await mongo_client.connect_db()
    await mongo_client.disconnect_db()
    assert captured["kwargs"]["serverSelectionTimeoutMS"] == expected_timeout
    if expect_defaults:
        assert captured["kwargs"]["w"] == "majority"
        assert captured["kwargs"]["retryWrites"] is True
    else:
        assert "w" not in captured["kwargs"]
        assert "retryWrites" not in captured["kwargs"]


@pytest.mark.asyncio
async def test_mongo_error_hint_uses_effective_uri(monkeypatch):
    """F-01/F-02: Connection failure message must report effective Docker URI host."""
    from pymongo.errors import ConnectionFailure

    from app.persistence.mongodb import client as mongo_client
    from app.security.exceptions import DatabaseError

    monkeypatch.setenv("DOCKER_MONGODB_URI", "mongodb://docker-mongo.internal:27017")

    class FailingDB:
        async def command(self, _name):
            raise ConnectionFailure("refused")

    class FailingClient:
        def __init__(self, _uri, **_kwargs):
            pass

        def __getitem__(self, _name):
            return FailingDB()

        def close(self):
            return None

    s = Settings(
        app_env="development",
        jwt_secret="x" * 40,
        mongodb_uri="mongodb://atlas-host.example.com:27017",
        mongodb_database="test_db",
    )
    with (
        patch.object(mongo_client, "get_settings", return_value=s),
        patch.object(mongo_client, "AsyncIOMotorClient", FailingClient),
        patch.object(mongo_client, "_CONNECT_MAX_ATTEMPTS", 1),
        pytest.raises(DatabaseError, match=r"docker-mongo\.internal"),
    ):
        await mongo_client.connect_db()


@pytest.mark.asyncio
async def test_live_standalone_mongodb_write_read_reconnect(monkeypatch, tmp_path):
    """F-01: Real standalone mongod accepts w='majority'+retryWrites and persists on reconnect."""
    import asyncio
    import shutil
    import socket
    import subprocess

    from motor.motor_asyncio import AsyncIOMotorClient

    from app.persistence.mongodb import client as mongo_client

    if shutil.which("mongod") is None:
        pytest.skip("mongod not installed")

    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()

    dbpath = tmp_path / "mongod"
    dbpath.mkdir()
    proc = subprocess.Popen(
        ["mongod", "--dbpath", str(dbpath), "--bind_ip", "127.0.0.1", "--port", str(port)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    uri = f"mongodb://127.0.0.1:{port}"
    try:
        for _ in range(40):
            if proc.poll() is not None:
                pytest.skip("mongod failed to start in this environment")
            try:
                probe = AsyncIOMotorClient(uri, serverSelectionTimeoutMS=500)
                await probe.admin.command("ping")
                probe.close()
                break
            except Exception:
                await asyncio.sleep(0.25)
        else:
            pytest.skip("mongod did not become ready in this environment")

        monkeypatch.delenv("DOCKER_MONGODB_URI", raising=False)
        s = Settings(
            app_env="development",
            jwt_secret="x" * 40,
            mongodb_uri=uri,
            mongodb_database="citelatch_live_repro",
        )
        with patch.object(mongo_client, "get_settings", return_value=s):
            await mongo_client.connect_db()
            coll = mongo_client.get_database()["repro"]
            inserted = await coll.insert_one({"k": "v1"})
            await coll.update_one({"_id": inserted.inserted_id}, {"$set": {"k": "v2"}})
            await mongo_client.disconnect_db()

            await mongo_client.connect_db()
            doc = await mongo_client.get_database()["repro"].find_one({"_id": inserted.inserted_id})
            assert doc is not None and doc["k"] == "v2"
            await mongo_client.disconnect_db()
    finally:
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait(timeout=5)


def test_resolve_mongodb_uri_preserves_atlas_and_maps_loopback_in_docker(monkeypatch):
    """F-02: Docker must preserve remote/Atlas URIs and map only loopback hosts."""
    from app.persistence.mongodb.client import _resolve_mongodb_uri

    monkeypatch.delenv("DOCKER_MONGODB_URI", raising=False)
    atlas = "mongodb+srv://user:pass@cluster0.example.mongodb.net/?retryWrites=true"
    assert _resolve_mongodb_uri(atlas, in_docker=True) == atlas
    assert (
        _resolve_mongodb_uri("mongodb://localhost:27017", in_docker=True)
        == "mongodb://host.docker.internal:27017"
    )
    assert (
        _resolve_mongodb_uri(
            "mongodb://u:localhost@127.0.0.1:27017/db?authSource=admin",
            in_docker=True,
        )
        == "mongodb://u:localhost@host.docker.internal:27017/db?authSource=admin"
    )
    # Multi-host or replicaSet URIs must remain verbatim
    rs_uri = "mongodb://localhost:27017/?replicaSet=rs0"
    assert _resolve_mongodb_uri(rs_uri, in_docker=True) == rs_uri
    # Outside Docker, loopback is never rewritten
    assert (
        _resolve_mongodb_uri("mongodb://localhost:27017", in_docker=False)
        == "mongodb://localhost:27017"
    )
    # Explicit DOCKER_MONGODB_URI always wins
    monkeypatch.setenv("DOCKER_MONGODB_URI", "mongodb://mongo:27017")
    assert _resolve_mongodb_uri(atlas, in_docker=True) == "mongodb://mongo:27017"


@pytest.mark.asyncio
async def test_lifespan_cold_start_discovers_active_provider_before_yield():
    """F-04: Empty cache for active local provider triggers discovery before serving."""
    from app.main import lifespan

    seed_calls: list[str] = []

    async def fake_seed(*, served_llamacpp=None):
        seed_calls.append("seeded")

    fake_app = MagicMock()
    fake_settings = Settings(
        app_env="development",
        jwt_secret="x" * 40,
        mongodb_uri="mongodb://localhost:27017",
        mongodb_database="test_db",
    )
    fake_cfg = MagicMock()
    fake_cfg.llm_provider = "ollama"
    fake_cfg.embedding_provider = "onnx"
    fake_cfg.reranker_enabled = False
    fake_cfg.embedding_model = "BAAI/bge-small-en-v1.5"
    fake_cfg.embedding_dimensionality = 384

    with (
        patch("app.main.configure_logging", MagicMock()),
        patch("app.main.get_settings", return_value=fake_settings),
        patch("app.main.get_model_config", return_value=fake_cfg),
        patch(
            "app.main.onnx_model_status",
            return_value={
                "embedding_onnx_present": True,
                "embedding_onnx_path": "/e.onnx",
                "reranker_onnx_present": True,
                "reranker_onnx_path": "/r.onnx",
            },
        ),
        patch("app.main.connect_db", AsyncMock()),
        patch("app.main.create_indexes", AsyncMock()),
        patch("app.main.disconnect_db", AsyncMock()),
        patch("app.main.close_local_llm_clients", AsyncMock()),
        patch("app.main.close_qdrant_client", AsyncMock()),
        patch("app.main.load_discovery_snapshot", MagicMock()),
        patch("app.main.get_discovered_llms", return_value=frozenset()),
        patch("app.main.seed_local_model_discovery", side_effect=fake_seed),
        patch("app.main.get_cached_hardware_profile", MagicMock(return_value={})),
        patch("app.main.get_embedding_model", MagicMock()),
        patch("app.core.system.memory.trim_memory", MagicMock()),
    ):
        async with lifespan(fake_app):
            assert seed_calls == ["seeded"]
