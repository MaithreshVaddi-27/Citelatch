#!/usr/bin/env python3
"""E4-full (scoped): live-pipeline conflict behaviour on WikiContradict.

Seeded sample (seed 42, n=30) of the 253-item RAG-QA file. Per item: fresh KB
containing only merged_context (the two contradictory passages), one analysis
via the HTTP API (MLX Llama-3.2-3B, models.yaml budgets). Scores the DELIVERED
answer lexically: both gold answers present / exactly one side / neither, plus
pipeline outcome (completed/abstained/failed) and diagnosis. Lexical presence
is a weak proxy (short answers like "No."/"Yes." collide with common words) —
labelled as such; human judgement is E5 work.

Requires the API stack + MLX server. Checkpointed: completed question_IDs in
the records JSONL are skipped on rerun. JWT is read from the creds file and
never printed.

Usage (from repo root):
  apps/api/.venv/bin/python experiments/scripts/e4_wikicontradict_live.py <creds.json> [n]
"""

import csv
import json
import re
import sys
import time
import urllib.request
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import DATA  # noqa: E402

BASE = "http://127.0.0.1:8000/api/v1"
RESULTS = Path(__file__).resolve().parent.parent / "results" / "e4"
RECORDS = RESULTS / "wikicontradict-live-records.jsonl"
SEED, N_ITEMS = 42, 30
TERMINAL = {"completed", "abstained", "failed"}


def call(method, path, token=None, body=None, raw=None, ctype=None, timeout=180):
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
    return call(
        "POST",
        f"/knowledge-bases/{kb_id}/documents",
        token=token,
        raw=raw,
        ctype=f"multipart/form-data; boundary={boundary}",
    )


def present(needle: str, text: str) -> bool:
    n = re.sub(r"[^a-z0-9 ]", " ", (needle or "").lower()).strip()
    t = re.sub(r"[^a-z0-9 ]", " ", (text or "").lower())
    return bool(n) and re.search(rf"(?<![a-z0-9]){re.escape(n)}(?![a-z0-9])", t) is not None


def run_item(token, row):
    kb = call(
        "POST",
        "/knowledge-bases",
        token=token,
        body={"name": f"e4-wc-{row['question_ID']}", "description": "E4 WikiContradict live pilot"},
    )
    kb_id = kb.get("id") or kb.get("_id")
    doc = upload(kb_id, token, "merged.txt", (row["merged_context"] or "").encode())
    doc_id = doc.get("id") or doc.get("_id")
    deadline = time.time() + 300
    while time.time() < deadline:
        docs = call("GET", f"/knowledge-bases/{kb_id}/documents", token=token)
        items = docs if isinstance(docs, list) else docs.get("documents") or []
        status = next(
            (d.get("ingestion_status") for d in items if (d.get("id") or d.get("_id")) == doc_id),
            None,
        )
        if status in ("completed", "degraded"):
            break
        if status == "failed":
            return {"question_ID": row["question_ID"], "error": "ingestion failed"}
        time.sleep(3)
    created = call(
        "POST",
        "/analyses",
        token=token,
        body={
            "knowledge_base_id": kb_id,
            "query": row["question"],
            "llm_provider": "mlx",
            "llm_model": "mlx-community/Llama-3.2-3B-Instruct-4bit",
        },
    )
    analysis_id = created.get("id") or created.get("_id") or created.get("analysis_id")
    analysis, status = {}, "timeout"
    deadline = time.time() + 300
    while time.time() < deadline:
        analysis = call("GET", f"/analyses/{analysis_id}", token=token)
        status = str(analysis.get("status") or "unknown")
        if status in TERMINAL:
            break
        time.sleep(3)
    answer = ""
    detail: dict = {}
    if status in TERMINAL:
        try:
            detail = call("GET", f"/analyses/{analysis_id}/detail", token=token)
            da = detail.get("analysis") or {}
            answer = da.get("answer") or analysis.get("answer") or ""
        except Exception as exc:  # noqa: BLE001 - record and continue
            print(f"[{row['question_ID']}] detail fetch failed: {exc}")
    a1, a2 = present(row["answer1"], answer), present(row["answer2"], answer)
    return {
        "question_ID": row["question_ID"],
        "contradictType": row["contradictType"],
        "question": (row["question"] or "")[:200],
        "answer1": row["answer1"],
        "answer2": row["answer2"],
        "kb_id": kb_id,
        "analysis_id": analysis_id,
        "status": status,
        "reliability": analysis.get("reliability"),
        "diagnosis": analysis.get("diagnosis"),
        "answer": answer[:4000],
        "both_present": bool(a1 and a2),
        "one_side_only": bool(a1 ^ a2),
        "neither_present": bool(not a1 and not a2),
    }


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    creds = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    token = creds["token"]
    n_items = int(sys.argv[2]) if len(sys.argv) > 2 else N_ITEMS
    src = DATA / "wikicontradict" / "WikiContradict_dataset_v1_rag_qa.csv"
    with src.open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    import random

    sample = sorted(random.Random(SEED).sample(range(len(rows)), n_items))
    items = [rows[i] for i in sample]

    RESULTS.mkdir(parents=True, exist_ok=True)
    done = set()
    if RECORDS.exists():
        for line in RECORDS.read_text(encoding="utf-8").splitlines():
            if line.strip():
                done.add(json.loads(line)["question_ID"])
    with RECORDS.open("a", encoding="utf-8") as out:
        for row in items:
            if row["question_ID"] in done:
                continue
            rec = run_item(token, row)
            out.write(json.dumps(rec) + "\n")
            out.flush()
            print(
                f"[{row['question_ID']}] {rec.get('status')} both={rec.get('both_present')} "
                f"one={rec.get('one_side_only')} neither={rec.get('neither_present')}",
                flush=True,
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
