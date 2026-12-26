"""Local scoped generation with shared ingestion, authentication and provenance."""

import hashlib
import json
import os
import sys
import time
import urllib.request
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "apps/api"))
from app.config import get_model_config

BASE = "http://127.0.0.1:8000/api/v1"
TERMINAL = {"completed", "abstained", "failed"}


def call(method, path, token=None, body=None, raw=None, ctype=None, timeout=300):
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    req = urllib.request.Request(BASE + path, data=data, method=method)  # noqa: S310 - loopback
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    if body is not None:
        req.add_header("Content-Type", "application/json")
    if ctype:
        req.add_header("Content-Type", ctype)
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 - fixed loopback API
        return json.loads(resp.read().decode())


def upload(kb_id, token, filename, payload_bytes):
    boundary = uuid.uuid4().hex
    head = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'
        "Content-Type: application/octet-stream\r\n\r\n"
    ).encode()
    raw = head + payload_bytes + f"\r\n--{boundary}--\r\n".encode()
    return call(
        "POST",
        f"/knowledge-bases/{kb_id}/documents",
        token=token,
        raw=raw,
        ctype=f"multipart/form-data; boundary={boundary}",
    )


def refresh_token(creds: dict) -> str:
    """Fresh JWT via persisted password, cached 50 min in the creds dict.
    Per-item login trips the auth rate limiter (429 observed 2026-12-13);
    the stored token expires ~60 min, so reuse until near expiry."""
    if creds.get("email") and creds.get("password"):
        now = time.time()
        if creds.get("_token_at") and now - creds["_token_at"] < 3000 and creds.get("token"):
            return creds["token"]
        login = call(
            "POST", "/auth/login", body={"email": creds["email"], "password": creds["password"]}
        )
        creds["token"] = login["access_token"]
        creds["_token_at"] = now
        return creds["token"]
    return creds["token"]


def find_or_create_kb(token, name, description):
    """Reuse a KB from a previous arm run (same eval user) instead of
    re-ingesting per arm: ingest once, analyze under every arm preset."""
    skip = 0
    while True:
        kbs = call("GET", f"/knowledge-bases?limit=500&skip={skip}", token=token)
        for kb in kbs:
            if kb.get("name") == name:
                return kb["id"]
        if len(kbs) < 500:
            break
        skip += len(kbs)
    created = call(
        "POST", "/knowledge-bases", token=token, body={"name": name, "description": description}
    )
    return created.get("id") or created.get("_id")


def ensure_ingested(token, kb_id, filename, payload_bytes, timeout) -> bool:
    """Only analyze a KB containing exactly the expected, fully indexed document."""
    path = f"/knowledge-bases/{kb_id}/documents"
    digest = hashlib.sha256(payload_bytes).hexdigest()
    docs = call("GET", path, token=token)
    if docs == []:
        doc_id = upload(kb_id, token, filename, payload_bytes)["id"]
        docs = call("GET", path, token=token)
    elif len(docs) == 1:
        doc_id = docs[0]["id"]
    else:
        return False
    deadline = time.monotonic() + timeout
    while len(docs) == 1:
        doc = docs[0]
        if (
            doc.get("id") != doc_id
            or doc.get("knowledge_base_id") != kb_id
            or doc.get("filename") != filename
            or doc.get("content_hash") != digest
        ):
            return False
        status = doc.get("ingestion_status")
        if status == "completed":
            return (doc.get("chunk_count") or 0) > 0
        if status not in ("pending", "processing") or time.monotonic() >= deadline:
            return False
        time.sleep(3)
        docs = call("GET", path, token=token)
    return False


def mlx_model():
    return get_model_config().llm_model_for("mlx")


def mlx_verifier(env):
    verifier = os.environ.get("MLX_VERIFICATION_MODEL", "").strip()
    if env.get("VERIFICATION_ENABLED") == "1" and not verifier:
        raise ValueError("Verified arms require MLX_VERIFICATION_MODEL")
    return verifier


def run_item(creds, name, description, filename, text, question, model, timeout=600):
    token = refresh_token(creds)
    payload = text.encode()
    digest = hashlib.sha256(payload).hexdigest()
    kb_id = find_or_create_kb(token, f"{name}-{digest[:16]}", description)
    if not ensure_ingested(token, kb_id, filename, payload, timeout):
        return {"error": "ingestion failed"}
    start = time.monotonic()
    created = call(
        "POST",
        "/analyses",
        token=token,
        body={
            "knowledge_base_id": kb_id,
            "query": question,
            "llm_provider": "mlx",
            "llm_model": model,
        },
    )
    acceptance_ms = round((time.monotonic() - start) * 1000)
    analysis_id = created.get("id") or created.get("_id") or created.get("analysis_id")
    analysis, status = {}, "timeout"
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        analysis = call("GET", f"/analyses/{analysis_id}", token=token)
        status = str(analysis.get("status") or "unknown")
        if status in TERMINAL:
            break
        time.sleep(3)

    terminal_ms = round((time.monotonic() - start) * 1000)
    detail = {}
    if status in TERMINAL:
        detail = call("GET", f"/analyses/{analysis_id}/detail", token=token)
    da = detail.get("analysis") or {}
    answer = da.get("answer_cited") or da.get("answer") or analysis.get("answer") or ""
    contexts = [
        str(s.get("text") or "")
        for s in (detail.get("segment_provenance") or [])
        if isinstance(s, dict)
    ]
    return {
        "question": question,
        "document_sha256": digest,
        "config_snapshot": da.get("config_snapshot"),
        "detail_error": not da
        or (status == "completed" and (not answer.strip() or not any(contexts))),
        "acceptance_ms": acceptance_ms,
        "observed_terminal_ms": terminal_ms,
        "timed_out": status not in TERMINAL,
        "token_usage": da.get("token_usage"),
        "stage_timings": [
            {"event": ev.get("event"), "latency_ms": ev["data"]["latency_ms"]}
            for ev in detail.get("trace") or []
            if (ev.get("data") or {}).get("latency_ms") is not None
        ],
        "kb_id": kb_id,
        "analysis_id": analysis_id,
        "status": status,
        "reliability": analysis.get("reliability"),
        "diagnosis": analysis.get("diagnosis"),
        "answer": answer,
        "claims": detail.get("claims") or [],
        "segment_provenance": detail.get("segment_provenance"),
        "served_contexts": contexts,
    }
