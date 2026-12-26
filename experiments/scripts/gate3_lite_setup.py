#!/usr/bin/env python3
"""Gate-3-lite pilot setup: register a throwaway user, create a KB, ingest the
fixture corpus (apps/api/tests/eval/fixtures/corpus/), wait until indexed.

Writes {kb_id, token, email} JSON to the path given as argv[1] (keep it out of
the repo — it contains a live JWT). The baseline runner then consumes it:

  apps/api/.venv/bin/python scripts/eval/run_baseline_eval.py \
      --kb-id <id> --token <token> --dataset apps/api/tests/eval/datasets/baseline_v1.jsonl \
      --out-dir experiments/results/gate3-lite/<config> --llm-provider ollama --llm-model <model>

Uses only stdlib (urllib) so it runs under any interpreter.
"""

import json
import secrets
import sys
import time
import urllib.request
import uuid
from pathlib import Path

BASE = "http://127.0.0.1:8000/api/v1"
REPO = Path(__file__).resolve().parent.parent.parent
CORPUS = REPO / "apps/api/tests/eval/fixtures/corpus"
TERMINAL_OK = {"completed", "degraded"}


def call(method, path, token=None, body=None, raw=None, ctype=None):
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    req = urllib.request.Request(BASE + path, data=data, method=method)
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    if body is not None:
        req.add_header("Content-Type", "application/json")
    if ctype:
        req.add_header("Content-Type", ctype)
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.loads(resp.read().decode())


def upload(kb_id, token, path: Path):
    boundary = uuid.uuid4().hex
    payload = path.read_bytes()
    head = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{path.name}"\r\n'
        "Content-Type: application/octet-stream\r\n\r\n"
    ).encode()
    raw = head + payload + f"\r\n--{boundary}--\r\n".encode()
    return call(
        "POST",
        f"/knowledge-bases/{kb_id}/documents",
        token=token,
        raw=raw,
        ctype=f"multipart/form-data; boundary={boundary}",
    )


def main() -> int:
    out_path = Path(sys.argv[1])
    email = f"gate3-{int(time.time())}@example.com"
    password = secrets.token_urlsafe(18)
    auth = call(
        "POST",
        "/auth/register",
        body={"email": email, "password": password, "full_name": "Gate3 Lite"},
    )
    call("POST", "/auth/login", body={"email": email, "password": password})
    login = call("POST", "/auth/login", body={"email": email, "password": password})
    token = login["access_token"]

    kb = call(
        "POST",
        "/knowledge-bases",
        token=token,
        body={"name": "gate3-lite-fixture", "description": "Gate-3 identical-budget pilot corpus"},
    )
    kb_id = kb.get("id") or kb.get("_id")
    print(f"KB {kb_id} created for {email} (register resp keys: {sorted(auth)[:5]})")

    doc_ids = []
    for path in sorted(CORPUS.iterdir()):
        if path.is_file():
            doc = upload(kb_id, token, path)
            doc_ids.append(doc.get("id") or doc.get("_id"))
            print(f"uploaded {path.name} -> {doc_ids[-1]}")

    deadline = time.time() + 600
    while time.time() < deadline:
        docs = call("GET", f"/knowledge-bases/{kb_id}/documents", token=token)
        items = docs if isinstance(docs, list) else docs.get("documents") or docs.get("items") or []
        statuses = {d.get("id") or d.get("_id"): d.get("ingestion_status") for d in items}
        if doc_ids and all(statuses.get(d) in TERMINAL_OK for d in doc_ids):
            print("indexed:", statuses)
            break
        if any(statuses.get(d) == "failed" for d in doc_ids):
            print("INGESTION FAILED:", statuses)
            return 1
        time.sleep(3)
    else:
        print("TIMEOUT waiting for indexing")
        return 1

    # Password persisted so pilots can re-login when the 60-min JWT expires
    # mid-campaign (observed live: ablation leg died at q008).
    out_path.write_text(
        json.dumps({"kb_id": kb_id, "token": token, "email": email, "password": password}),
        encoding="utf-8",
    )
    print(f"wrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
