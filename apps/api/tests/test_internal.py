"""
Unit tests for internal service endpoint tenant binding.

Covers the M-2 hardening: a service token bound to one user must not search
other users' knowledge bases. (The former metadata-only ingest endpoint and
its schema tests were removed with the endpoint — see internal.py note.)
"""

from __future__ import annotations

import pytest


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
