"""Served-k snippet-hit metrics from saved Gate-3-lite runner artifacts.

Identity recall@k is null in the runner (gold document names do not resolve
to chunk IDs), but `evaluation_sample.retrieved_contexts` preserves the served
order, so gold-snippet hit@{3,8,all} is computable exactly (same 60-char
case-insensitive rule as gate3_lite_score.py). Offline: no servers needed.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GOLD = ROOT / "apps/api/tests/eval/datasets/baseline_v1.jsonl"
OUT = ROOT / "experiments/results/gate3-lite/served-k.json"
LEGS = {
    "gemma3-1b": "gemma3-1b",
    "llamacpp-lfm25": "llamacpp-lfm2.5-1.2b",
    "mlx-llama32-3b": "mlx-llama3.2-3b",
    "mlx-llama32-3b-rerankon": "mlx-llama3.2-3b-rerank-on",
}
KS = (3, 8, None)  # None = all served contexts


def main() -> int:
    gold_snippets = {}
    for line in GOLD.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        gold_snippets[row["id"]] = [g.get("snippet", "") for g in row.get("gold_evidence", []) if g.get("snippet")]
    results = {}
    for leg, dirname in LEGS.items():
        files = sorted((ROOT / "experiments/results/gate3-lite" / dirname).glob("*.json"))
        if not files:
            print(f"{leg}: no artifact")
            continue
        data = json.loads(files[-1].read_text(encoding="utf-8"))
        counts = {str(k): [0, 0] for k in KS}  # k -> [hits, n]
        for q in data["queries"]:
            ctxs = (q.get("evaluation_sample") or {}).get("retrieved_contexts") or []
            snippets = gold_snippets.get(q.get("query_id"), [])
            if not ctxs or not snippets:
                continue
            for k in KS:
                joined = "\n".join(ctxs if k is None else ctxs[:k]).lower()
                counts[str(k)][0] += int(any(s.lower()[:60] in joined for s in snippets))
                counts[str(k)][1] += 1
        results[leg] = {
            f"hit@{k}": {"k": hits, "n": n, "rate": round(hits / n, 4) if n else None}
            for k, (hits, n) in counts.items()
        }
        print(leg, results[leg])
    OUT.write_text(json.dumps(results, indent=1) + "\n", encoding="utf-8")
    print("wrote", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
