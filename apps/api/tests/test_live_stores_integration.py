"""Opt-in live-store integration round-trip (P1-6).

Runs real MongoDB (write concern w="majority", retryWrites=True) and Qdrant
(collection create, upsert, kb-filtered dense+sparse query, stale delete)
checks when `RUN_LIVE_INTEGRATION=1` is set. Skipped by default in unit runs.
"""

from __future__ import annotations

import os
import uuid
from pathlib import Path

import pytest

LIVE_ENABLED = os.getenv("RUN_LIVE_INTEGRATION") == "1"

pytestmark = pytest.mark.skipif(
    not LIVE_ENABLED,
    reason="Set RUN_LIVE_INTEGRATION=1 with a reachable MongoDB (and optional Qdrant) to run",
)


@pytest.mark.asyncio
async def test_live_mongo_majority_write_concern_crud_roundtrip():
    """Verify w='majority' + retryWrites=True CRUD round-trip on live MongoDB."""
    from motor.motor_asyncio import AsyncIOMotorClient
    from pymongo.write_concern import WriteConcern

    uri = os.getenv("LIVE_MONGO_URI", "mongodb://127.0.0.1:27017")
    db_name = f"citelatch_live_it_{uuid.uuid4().hex[:8]}"
    client: AsyncIOMotorClient = AsyncIOMotorClient(
        uri,
        serverSelectionTimeoutMS=3000,
        retryWrites=True,
        w="majority",
    )
    try:
        db = client[db_name]
        assert db.write_concern == WriteConcern(w="majority")
        coll = db["integration_probe"]
        marker = uuid.uuid4().hex
        ins = await coll.insert_one({"marker": marker})
        found = await coll.find_one({"_id": ins.inserted_id})
        assert found is not None
        assert found["marker"] == marker
        upd = await coll.update_one({"_id": ins.inserted_id}, {"$set": {"marker": f"{marker}-v2"}})
        assert upd.modified_count == 1
        await coll.delete_one({"_id": ins.inserted_id})
        assert await coll.find_one({"_id": ins.inserted_id}) is None
    finally:
        await client.drop_database(db_name)
        client.close()


@pytest.mark.asyncio
async def test_live_qdrant_kb_filter_and_stale_delete(tmp_path: Path):
    """Verify real Qdrant upsert, knowledge_base_id filter, and trailing chunk delete."""
    from qdrant_client import AsyncQdrantClient, models

    qdrant_url = os.getenv("LIVE_QDRANT_URL", "").strip()
    client = (
        AsyncQdrantClient(url=qdrant_url, api_key=os.getenv("QDRANT_API_KEY") or None)
        if qdrant_url
        else AsyncQdrantClient(path=str(tmp_path / "qdrant"))
    )
    col_name = f"kb_it_{uuid.uuid4().hex[:8]}"
    kb_a = "kb-alpha"
    kb_b = "kb-beta"
    doc_id = "doc-1"
    try:
        await client.create_collection(
            collection_name=col_name,
            vectors_config={"": models.VectorParams(size=4, distance=models.Distance.COSINE)},
            sparse_vectors_config={
                "sparse-text": models.SparseVectorParams(modifier=models.Modifier.IDF)
            },
        )
        await client.upsert(
            collection_name=col_name,
            points=[
                models.PointStruct(
                    id=str(uuid.uuid4()),
                    vector={
                        "": [1.0, 0.0, 0.0, 0.0],
                        "sparse-text": models.SparseVector(indices=[1], values=[1.0]),
                    },
                    payload={"knowledge_base_id": kb_a, "document_id": doc_id, "chunk_index": 0},
                ),
                models.PointStruct(
                    id=str(uuid.uuid4()),
                    vector={
                        "": [1.0, 0.0, 0.0, 0.0],
                        "sparse-text": models.SparseVector(indices=[1], values=[1.0]),
                    },
                    payload={"knowledge_base_id": kb_a, "document_id": doc_id, "chunk_index": 2},
                ),
                models.PointStruct(
                    id=str(uuid.uuid4()),
                    vector={
                        "": [1.0, 0.0, 0.0, 0.0],
                        "sparse-text": models.SparseVector(indices=[1], values=[1.0]),
                    },
                    payload={"knowledge_base_id": kb_b, "document_id": "doc-2", "chunk_index": 0},
                ),
            ],
        )
        # Filter strictly returns kb_a points only
        kb_filter = models.Filter(
            must=[
                models.FieldCondition(
                    key="knowledge_base_id",
                    match=models.MatchValue(value=kb_a),
                )
            ]
        )
        res = await client.query_points(
            collection_name=col_name,
            query=[1.0, 0.0, 0.0, 0.0],
            query_filter=kb_filter,
            limit=10,
            with_payload=True,
        )
        assert {p.payload["knowledge_base_id"] for p in res.points} == {kb_a}
        assert len(res.points) == 2

        # Sparse query returns kb_a only
        sres = await client.query_points(
            collection_name=col_name,
            query=models.SparseVector(indices=[1], values=[1.0]),
            using="sparse-text",
            query_filter=kb_filter,
            limit=10,
            with_payload=True,
        )
        assert {p.payload["knowledge_base_id"] for p in sres.points} == {kb_a}

        # Prune trailing chunk >= 1 for doc-1 (mirrors F-11)
        await client.delete(
            collection_name=col_name,
            points_selector=models.FilterSelector(
                filter=models.Filter(
                    must=[
                        models.FieldCondition(
                            key="document_id", match=models.MatchValue(value=doc_id)
                        ),
                        models.FieldCondition(key="chunk_index", range=models.Range(gte=1)),
                    ]
                )
            ),
        )
        after = await client.query_points(
            collection_name=col_name,
            query=[1.0, 0.0, 0.0, 0.0],
            query_filter=kb_filter,
            limit=10,
            with_payload=True,
        )
        assert [p.payload["chunk_index"] for p in after.points] == [0]
    finally:
        await client.close()
