#!/usr/bin/env python3
"""E2-scoped generation (LOCAL): ALCE ASQA subset through the live pipeline.

Seeded subset (seed 42, default n=120) of asqa_eval_gtr_top100 (948 items).
Per item: fresh KB with ONE merged document (top-10 GTR docs, `## DOC k`
separators), one analysis via MLX (models.yaml budgets). The arm is NOT
chosen here: the running server must already carry the arm preset env
(experiments/scripts/run_experiment.py ARM_PRESETS; restart server per arm).
This script verifies shell env vs preset and refuses to run on mismatch.

Records (JSONL, checkpointed by sample_idx): answer, claims, segment
provenance, served contexts, status/diagnosis/reliability -- everything
e2_scoped_scoring.py needs offline. Scoped pilot, NOT official ALCE n=400:
subset + local proxy scoring, labelled as such (LOCAL-SCOPED-EVAL-PLAN.md).

Usage (from repo root, server running with arm env):
  apps/api/.venv/bin/python experiments/scripts/e2_scoped_generation.py \
      <creds.json> <arm> [n] [out.jsonl]
"""

import json
import random
import sys
import time
import urllib.request
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import DATA  # noqa: E402
from run_experiment import check_server_env  # noqa: E402

BASE = "http://127.0.0.1:8000/api/v1"
SEED, N_ITEMS = 42, 120
TERMINAL = {"completed", "abstained", "failed"}
MLX_MODEL = "mlx-community/Llama-3.2-3B-Instruct-4bit"


def call(method, path, token=None, body=None, raw=None, ctype=None, timeout=300):
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    req = urllib.request.Request(BASE + path, data=data, method=method)
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    if body is not None:
        req.add_header("Content-Type", "application/json")
    if ctype:
        req.add_header("Content-Type", ctype)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode())


def upload(kb_id, token, filename, payload_bytes):
    boundary = uuid.uuid4().hex
    head = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'
        "Content-Type: application/octet-stream\r\n\r\n"
    ).encode()
    raw = head + payload_bytes + f"\r\n--{boundary}--\r\n".encode()
    return call("POST", f"/knowledge-bases/{kb_id}/documents", token=token, raw=raw,
                ctype=f"multipart/form-data; boundary={boundary}")


def refresh_token(creds: dict) -> str:
    """Fresh JWT via persisted password, cached 50 min in the creds dict.
    Per-item login trips the auth rate limiter (429 observed 2026-12-13);
    the stored token expires ~60 min, so reuse until near expiry."""
    if creds.get("email") and creds.get("password"):
        now = time.time()
        if creds.get("_token_at") and now - creds["_token_at"] < 3000 and creds.get("token"):
            return creds["token"]
        login = call("POST", "/auth/login", body={"email": creds["email"], "password": creds["password"]})
        creds["token"] = login["access_token"]
        creds["_token_at"] = now
        return creds["token"]
    return creds["token"]


def find_or_create_kb(token, name, description):
    """Reuse a KB from a previous arm run (same eval user) instead of
    re-ingesting per arm: ingest once, analyze under every arm preset."""
    kbs = call("GET", "/knowledge-bases?limit=500", token=token)
    for kb in kbs if isinstance(kbs, list) else []:
        if kb.get("name") == name:
            return kb.get("id") or kb.get("_id")
    created = call("POST", "/knowledge-bases", token=token, body={"name": name, "description": description})
    return created.get("id") or created.get("_id")


def ensure_ingested(token, kb_id, filename, payload_bytes) -> bool:
    """Upload unless a completed doc with this filename already exists."""
    docs = call("GET", f"/knowledge-bases/{kb_id}/documents", token=token)
    items = docs if isinstance(docs, list) else docs.get("documents") or []
    doc_id = None
    for d in items:
        if d.get("filename") == filename:
            if d.get("ingestion_status") in ("completed", "degraded"):
                return True
            doc_id = d.get("id") or d.get("_id")
            break
    if doc_id is None:
        doc = upload(kb_id, token, filename, payload_bytes)
        doc_id = doc.get("id") or doc.get("_id")
    deadline = time.time() + 600
    while time.time() < deadline:
        docs = call("GET", f"/knowledge-bases/{kb_id}/documents", token=token)
        items = docs if isinstance(docs, list) else docs.get("documents") or []
        status = next((d.get("ingestion_status") for d in items
                       if (d.get("id") or d.get("_id")) == doc_id), None)
        if status in ("completed", "degraded"):
            return True
        if status == "failed":
            return False
        time.sleep(3)
    return False


def merged_doc(item: dict, top_k: int = 10) -> str:
    parts = []
    for k, doc in enumerate((item.get("docs") or [])[:top_k], start=1):
        parts.append(f"## DOC {k}\n{doc.get('title', '')}\n{doc.get('text', '')}")
    return "\n\n".join(parts)


def run_item(token, sample_idx, item):
    kb_id = find_or_create_kb(token, f"e2-asqa-{sample_idx}", "E2-scoped ASQA generation")
    if not ensure_ingested(token, kb_id, "docs.txt", merged_doc(item).encode()):
        return {"sample_idx": sample_idx, "error": "ingestion failed"}
    created = call("POST", "/analyses", token=token, body={
        "knowledge_base_id": kb_id, "query": item["question"],
        "llm_provider": "mlx", "llm_model": MLX_MODEL})
    analysis_id = created.get("id") or created.get("_id") or created.get("analysis_id")
    analysis, status = {}, "timeout"
    deadline = time.time() + 600
    while time.time() < deadline:
        analysis = call("GET", f"/analyses/{analysis_id}", token=token)
        status = str(analysis.get("status") or "unknown")
        if status in TERMINAL:
            break
        time.sleep(3)
    detail: dict = {}
    if status in TERMINAL:
        try:
            detail = call("GET", f"/analyses/{analysis_id}/detail", token=token)
        except Exception as exc:  # noqa: BLE001
            print(f"[{sample_idx}] detail fetch failed: {exc}", flush=True)
    da = detail.get("analysis") or {}
    return {
        "sample_idx": sample_idx,
        "sample_id": item.get("sample_id"),
        "question": item["question"],
        "kb_id": kb_id,
        "analysis_id": analysis_id,
        "status": status,
        "reliability": analysis.get("reliability"),
        "diagnosis": analysis.get("diagnosis"),
        "answer": da.get("answer_cited") or da.get("answer") or analysis.get("answer") or "",
        "claims": detail.get("claims") or [],
        "segment_provenance": detail.get("segment_provenance"),
        "served_contexts": [str(s.get("text") or "") for s in (detail.get("segment_provenance") or []) if isinstance(s, dict)],
    }


def main() -> int:
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    creds = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    arm = sys.argv[2]
    n_items = int(sys.argv[3]) if len(sys.argv) > 3 else N_ITEMS
    mismatches = check_server_env(arm)
    if mismatches:
        print(f"REFUSING arm={arm}: server-launch env mismatch:\n" + "\n".join(mismatches))
        return 2
    src = DATA / "alce" / "asqa_eval_gtr_top100.json"
    data = json.loads(src.read_text(encoding="utf-8"))
    items = data["data"] if isinstance(data, dict) else data
    sample_idx = sorted(random.Random(SEED).sample(range(len(items)), n_items))
    out_path = Path(sys.argv[4]) if len(sys.argv) > 4 else \
        Path(__file__).resolve().parent.parent / "results" / "e2scoped" / f"{arm}-records.jsonl"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out_path.exists():
        for line in out_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                done.add(json.loads(line)["sample_idx"])
    with out_path.open("a", encoding="utf-8") as out:
        for idx in sample_idx:
            if idx in done:
                continue
            rec = run_item(refresh_token(creds), idx, items[idx])
            rec["arm"] = arm
            out.write(json.dumps(rec) + "\n")
            out.flush()
            print(f"[{idx}] arm={arm} status={rec.get('status')} ans_len={len(rec.get('answer') or '')}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
