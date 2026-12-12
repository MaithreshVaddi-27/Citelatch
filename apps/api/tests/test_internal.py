"""
Unit tests for internal service endpoint input contracts.

Covers the M-2 hardening: strict Pydantic bodies reject malformed
service-triggered ingestion with 422 instead of 500s on missing keys.
"""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from app.api.v1.internal import InternalDocumentIngest


def test_internal_document_ingest_accepts_valid_body():
    body = InternalDocumentIngest(
        filename="service-api.md",
        file_size=128,
        content_hash="abc123",
        user_id="64ee39d09c6292376e191981",
    )
    assert body.filename == "service-api.md"
    assert body.effective_from is None


def test_internal_document_ingest_rejects_bad_user_id():
    with pytest.raises(ValidationError):
        InternalDocumentIngest(
            filename="service-api.md",
            file_size=128,
            content_hash="abc123",
            user_id="not-an-object-id",
        )


def test_internal_document_ingest_rejects_missing_keys():
    with pytest.raises(ValidationError):
        InternalDocumentIngest(filename="service-api.md", file_size=128)


@pytest.mark.asyncio
async def test_internal_search_bound_user_cannot_search_foreign_kb(monkeypatch):
    """bound_user_id token (no bound_kb_id) must not search other users' KBs."""
    from fastapi import HTTPException

    import app.api.v1.internal as internal
    from app.security.exceptions import NotFoundError

    async def fake_get_kb(kb_id, user_id):
        raise NotFoundError("no such KB for user")

    monkeypatch.setattr(internal, "get_kb", fake_get_kb)
    service = {
        "sub": "svc",
        "bound_user_id": "64ee39d09c6292376e191981",
        "permissions": ["search:read"],
    }
    with pytest.raises(HTTPException) as exc_info:
        await internal.internal_search(
            kb_id="64ee39d09c6292376e191982",
            query="tokens",
            top_k=5,
            current_service=service,
        )
    assert exc_info.value.status_code == 403


@pytest.mark.asyncio
async def test_internal_search_bound_user_own_kb_passes(monkeypatch):
    import app.api.v1.internal as internal

    async def fake_get_kb(kb_id, user_id):
        return {"id": kb_id, "user_id": user_id}

    async def fake_retrieve(*args, **kwargs):
        return []

    monkeypatch.setattr(internal, "get_kb", fake_get_kb)
    monkeypatch.setattr(internal, "retrieve_hybrid_chunks", fake_retrieve)
    service = {
        "sub": "svc",
        "bound_user_id": "64ee39d09c6292376e191981",
        "permissions": ["search:read"],
    }
    result = await internal.internal_search(
        kb_id="64ee39d09c6292376e191982",
        query="tokens",
        top_k=5,
        current_service=service,
    )
    assert result["results"] == []


def test_internal_document_ingest_rejects_negative_size():
    with pytest.raises(ValidationError):
        InternalDocumentIngest(
            filename="service-api.md",
            file_size=-5,
            content_hash="abc123",
            user_id="64ee39d09c6292376e191981",
        )
