#!/usr/bin/env python3
"""E3-scoped generation (LOCAL): RAGTruth-QA subset through the live pipeline.

Seeded sample (seed 42, default n=100) of RAGTruth QA *test* sources.
Per item: fresh KB with the item's source_info text (gate3 pattern), one
analysis via MLX. Arm chosen by server env preset (run_experiment.py),
verified before any API call -- same guard as e2_scoped_generation.py.

Endpoints are proxies (LOCAL-SCOPED-EVAL-PLAN.md): char Span-F1 vs human
labels is NOT computed on new generations (gold spans index the original
dataset responses). Records persist answer/claims/provenance for
e3_scoped_scoring.py (unsupported-claim rate + EMB support proxy).

Usage (repo root, server running with arm env):
  apps/api/.venv/bin/python experiments/scripts/e3_scoped_generation.py \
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
from _common import DATA, _to_text  # noqa: E402
from run_experiment import check_server_env  # noqa: E402

BASE = "http://127.0.0.1:8000/api/v1"
SEED, N_ITEMS = 42, 100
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


def _source_text(source_record) -> str:
    info = source_record.get("source_info") if isinstance(source_record, dict) else None
    if isinstance(info, dict):
        return str(info.get("passages") or "")
    return _to_text(info)


def _question(source_record) -> str:
    info = source_record.get("source_info") if isinstance(source_record, dict) else None
    return str(info.get("question") or "") if isinstance(info, dict) else ""


def refresh_token(creds: dict) -> str:
    """Fresh JWT via persisted password, cached 50 min in the creds dict
    (per-item login trips the auth rate limiter; JWT lives ~60 min)."""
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
    """Reuse a KB from a previous arm run (same eval user): ingest once."""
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


def qa_test_items() -> tuple[dict, list[dict]]:
    # Schema (verified vs gate3_ragtruth_qa.py): response.jsonl has no
    # task_type/question; both live on source_info records.
    src = {}
    for line in open(DATA / "ragtruth" / "source_info.jsonl"):
        d = json.loads(line)
        src[d["source_id"]] = d
    seen: dict[str, dict] = {}
    for line in open(DATA / "ragtruth" / "response.jsonl"):
        d = json.loads(line)
        rec = src.get(d.get("source_id")) or {}
        if d.get("split") == "test" and rec.get("task_type") == "QA":
            seen.setdefault(d["source_id"], {
                "source_id": d["source_id"],
                "question": _question(rec),
                "source_text": _source_text(rec),
            })
    return src, sorted(seen.values(), key=lambda x: x["source_id"])


def run_item(token, item):
    kb_id = find_or_create_kb(token, f"e3-rt-{item['source_id']}", "E3-scoped RAGTruth-QA generation")
    if not ensure_ingested(token, kb_id, "source.txt", (item["source_text"] or "").encode()):
        return {"source_id": item["source_id"], "error": "ingestion failed"}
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
            print(f"[{item['source_id']}] detail fetch failed: {exc}", flush=True)
    da = detail.get("analysis") or {}
    return {
        "source_id": item["source_id"],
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
    _, all_items = qa_test_items()
    sample_idx = sorted(random.Random(SEED).sample(range(len(all_items)), n_items))
    sample = [all_items[i] for i in sample_idx]
    out_path = Path(sys.argv[4]) if len(sys.argv) > 4 else \
        Path(__file__).resolve().parent.parent / "results" / "e3scoped" / f"{arm}-records.jsonl"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out_path.exists():
        for line in out_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                done.add(json.loads(line)["source_id"])
    with out_path.open("a", encoding="utf-8") as out:
        for item in sample:
            if item["source_id"] in done:
                continue
            rec = run_item(refresh_token(creds), item)
            rec["arm"] = arm
            out.write(json.dumps(rec) + "\n")
            out.flush()
            print(f"[{item['source_id']}] arm={arm} status={rec.get('status')}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
