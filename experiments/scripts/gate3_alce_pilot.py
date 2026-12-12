#!/usr/bin/env python3
"""Gate-3-lite ALCE (ASQA) citation pilot — proxy scoring, labelled exploratory.

Design (identical budgets for every item):
- Items: first 20 ASQA eval items by sorted sample_id (deterministic
  convenience sample — labelled as such, NOT a random draw).
- Per item: fresh KB with the item's top-10 retrieved passages (gtr_top100
  ranking truncated to 10 to bound ingest cost — labelled truncation),
  one analysis via the HTTP API with the selected local provider/model.
- Scoring is PROXY, not official ALCE metrics: citation support uses the
  frozen negated-EMB detector tuned on RAGTruth train-QA (threshold read
  from ragtruth-qa-summary.json), NOT the official NLI entailment scorer.
  Answer recall = fraction of ASQA qa_pairs whose any short-answer alias
  appears in our answer. Unsupported-rate and hit-rate are reported
  separately and never conflated with official ALCE P/R numbers.

Requires the API stack + gate3_lite_setup creds file. Checkpointed:
completed sample_ids in the records JSONL are skipped on rerun.

Usage (from repo root):
  apps/api/.venv/bin/python experiments/scripts/gate3_alce_pilot.py <creds.json> [provider] [model]
"""

import json
import sys
import tarfile
import time
import urllib.request
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import embed, split_sentences

BASE = "http://127.0.0.1:8000/api/v1"
HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data" / "alce" / "ALCE-data.tar"
RESULTS = HERE.parent / "results" / "gate3-lite"
RECORDS = RESULTS / "alce-pilot-records.jsonl"
SUMMARY = RESULTS / "alce-pilot-summary.json"
THRESHOLD_FILE = RESULTS / "ragtruth-qa-summary.json"
MODEL = "mlx-community/Llama-3.2-3B-Instruct-4bit"
PROVIDER = "mlx"
N_ITEMS = 20
TOP_DOCS = 10
TERMINAL = {"completed", "abstained", "failed"}


def call(method, path, token=None, body=None, raw=None, ctype=None, timeout=180):
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    req = urllib.request.Request(BASE + path, data=data, method=method)  # noqa: S310 — loopback BASE constant
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    if body is not None:
        req.add_header("Content-Type", "application/json")
    if ctype:
        req.add_header("Content-Type", ctype)
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 — loopback BASE constant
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


def load_items():
    with tarfile.open(DATA) as tf:
        member = tf.getmember("ALCE-data/asqa_eval_gtr_top100.json")
        data = json.loads(tf.extractfile(member).read())
    return sorted(data, key=lambda r: str(r.get("sample_id")))[:N_ITEMS]


def passages_text(item):
    parts = []
    for i, doc in enumerate(item.get("docs", [])[:TOP_DOCS], start=1):
        parts.append(f"Passage {i}: {doc.get('title', '')}\n{doc.get('text', '')}")
    return "\n\n".join(parts)


def unsupported_rate(text, source_text, threshold):
    sents = [s for s in split_sentences(text or "") if s.strip()]
    if not sents:
        return {"n_sentences": 0, "unsupported_rate": None}
    src_sents = split_sentences(source_text) or [source_text]
    src_embs = embed(src_sents)
    sent_embs = embed(sents)
    flagged = sum(1 for v in sent_embs if -float((src_embs @ v).max()) >= threshold)
    return {"n_sentences": len(sents), "unsupported_rate": round(flagged / len(sents), 4)}


def short_answer_hit_rate(answer, item):
    pairs = item.get("qa_pairs") or []
    if not pairs:
        return {"n_pairs": 0, "hit_rate": None}
    lowered = (answer or "").lower()
    hits = 0
    for pair in pairs:
        aliases = [str(a).lower() for a in pair.get("short_answers") or []]
        if aliases and any(a in lowered for a in aliases):
            hits += 1
    return {"n_pairs": len(pairs), "hit_rate": round(hits / len(pairs), 4)}


def run_item(token, item):
    sample_id = str(item.get("sample_id"))
    question = str(item.get("question") or "")
    passages = passages_text(item)
    kb = call(
        "POST",
        "/knowledge-bases",
        token=token,
        body={"name": f"gate3-alce-{sample_id}", "description": "ALCE ASQA pilot per-item KB"},
    )
    kb_id = kb.get("id") or kb.get("_id")
    doc = upload(kb_id, token, f"passages-{sample_id}.txt", passages.encode())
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
            return {"sample_id": sample_id, "error": "ingestion failed"}
        time.sleep(3)
    created = call(
        "POST",
        "/analyses",
        token=token,
        body={
            "knowledge_base_id": kb_id,
            "query": question,
            "llm_provider": PROVIDER,
            "llm_model": MODEL,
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
    if status in TERMINAL:
        try:
            detail = call("GET", f"/analyses/{analysis_id}/detail", token=token)
            da = detail.get("analysis") or {}
            answer = (
                da.get("answer_cited")
                or analysis.get("answer_cited")
                or da.get("answer")
                or analysis.get("answer")
                or ""
            )
        except Exception as exc:  # record and continue the pilot
            print(f"[{sample_id}] detail fetch failed: {exc}")
    threshold = json.loads(THRESHOLD_FILE.read_text(encoding="utf-8"))["detector"][
        "threshold_negated_emb"
    ]
    return {
        "sample_id": sample_id,
        "question": question[:200],
        "kb_id": kb_id,
        "analysis_id": analysis_id,
        "status": status,
        "verdict_status": analysis.get("verdict_status"),
        "n_docs_ingested": min(TOP_DOCS, len(item.get("docs") or [])),
        "answer": answer[:4000],
        "unsupported": unsupported_rate(answer, passages, threshold),
        "short_answer": short_answer_hit_rate(answer, item),
        "n_citation_refs": answer.count("[Segment"),
    }


def main() -> int:
    global MODEL, PROVIDER
    if len(sys.argv) > 2:
        PROVIDER = sys.argv[2]
    if len(sys.argv) > 3:
        MODEL = sys.argv[3]
    creds = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    token = creds["token"]
    print(f"provider={PROVIDER} model={MODEL}")

    done: set[str] = set()
    if RECORDS.exists():
        for line in RECORDS.read_text(encoding="utf-8").splitlines():
            if line.strip():
                done.add(str(json.loads(line).get("sample_id")))
    items = load_items()
    print(f"items={len(items)} already_done={len(done)}")

    for item in items:
        sample_id = str(item.get("sample_id"))
        if sample_id in done:
            continue
        record = run_item(token, item)
        with RECORDS.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record) + "\n")
        print(
            f"[{sample_id}] status={record.get('status')} "
            f"unsupported={record.get('unsupported')} short={record.get('short_answer')}"
        )

    records = [
        json.loads(line)
        for line in RECORDS.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    ok = [r for r in records if not r.get("error")]

    def mean(key_path):
        vals = []
        for r in ok:
            cur = r
            for k in key_path:
                cur = (cur or {}).get(k)
            if isinstance(cur, (int, float)):
                vals.append(cur)
        return round(sum(vals) / len(vals), 4) if vals else None

    summary = {
        "design": (
            f"{N_ITEMS} deterministic ASQA items (sorted sample_id), top-{TOP_DOCS} docs/item, "
            f"{PROVIDER}/{MODEL} identical budgets"
        ),
        "scoring": (
            "PROXY (negated-EMB detector frozen from RAGTruth train-QA; "
            "short-answer alias hit) — not official ALCE P/R"
        ),
        "n_items": len(records),
        "status_counts": {s: sum(1 for r in ok if r.get("status") == s) for s in TERMINAL},
        "mean_unsupported_proxy": mean(["unsupported", "unsupported_rate"]),
        "mean_short_answer_hit": mean(["short_answer", "hit_rate"]),
    }
    SUMMARY.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("wrote", SUMMARY)
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
