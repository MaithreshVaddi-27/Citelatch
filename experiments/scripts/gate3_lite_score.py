#!/usr/bin/env python3
"""Score Gate-3-lite pilot artifacts (run_baseline_eval.py outputs).

Per config: outcome distribution, retrieval recall@k / hit-rate (runner-computed),
gold-keyword hit rate on the delivered answer (transparent proxy, NOT FActScore),
latency (acceptance/observed-terminal ms) median+p95, token usage totals when
recorded. Rates carry Wilson 95% CIs (n is tiny by design — this is a pilot).

Usage: gate3_lite_score.py <results-root> <dataset.jsonl> <out.json>
"""

import json
import math
import statistics
import sys
from collections import Counter
from pathlib import Path


def wilson(k: int, n: int, z: float = 1.96):
    if n == 0:
        return [None, None]
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return [round(max(0.0, centre - half), 4), round(min(1.0, centre + half), 4)]


def pct(values, q):
    vals = sorted(v for v in values if isinstance(v, (int, float)))
    if not vals:
        return None
    idx = min(len(vals) - 1, math.ceil(q * len(vals)) - 1)
    return round(float(vals[idx]), 1)


def score_config(artifact_path: Path, gold: dict, gold_snippets: dict):
    art = json.loads(artifact_path.read_text(encoding="utf-8"))
    queries = art.get("queries") or []
    outcomes = Counter(q.get("outcome") for q in queries)
    # Snippet-overlap retrieval recall: runner identity-based recall@k is null
    # on this corpus (gold document names don't resolve to chunk ids), so fall
    # back to text overlap between gold snippets and served contexts.
    snip_hits = snip_n = 0
    for q in queries:
        ctxs = (q.get("evaluation_sample") or {}).get("retrieved_contexts")
        snippets = [s for s in gold_snippets.get(q.get("query_id"), []) if s]
        if not ctxs or not snippets:
            continue
        snip_n += 1
        joined = " ".join(str(c) for c in ctxs).lower()
        snip_hits += int(any(s.lower()[:60] in joined for s in snippets))
    kw_all = kw_any = kw_scored = 0
    for q in queries:
        resp = ((q.get("evaluation_sample") or {}).get("response") or "").lower()
        keywords = [str(k).lower() for k in gold.get(q.get("query_id"), [])]
        if not resp or not keywords:
            continue
        kw_scored += 1
        hits = [k in resp for k in keywords]
        kw_any += int(any(hits))
        kw_all += int(all(hits))
    agg = art.get("aggregate") or {}
    token_totals = {}
    for q in queries:
        usage = q.get("token_usage") or {}
        if isinstance(usage, dict):
            for key, val in usage.items():
                if isinstance(val, (int, float)):
                    token_totals[key] = token_totals.get(key, 0) + val
    return {
        "config": art.get("config_name") or artifact_path.parent.name,
        "artifact": str(artifact_path),
        "n_queries": len(queries),
        "outcomes": dict(outcomes),
        "outcome_match_rate": agg.get("outcome_match_rate"),
        "recall_at_k_mean": agg.get("recall_at_k"),
        "hit_rate_at_k_mean": agg.get("hit_rate_at_k"),
        "snippet_overlap_recall": {
            "k": snip_hits,
            "n": snip_n,
            "rate": round(snip_hits / snip_n, 4) if snip_n else None,
            "wilson95": wilson(snip_hits, snip_n),
            "note": "gold snippet (first 60 chars, case-insensitive) present in served contexts",
        },
        "keyword_hit_any": {
            "k": kw_any,
            "n": kw_scored,
            "rate": round(kw_any / kw_scored, 4) if kw_scored else None,
            "wilson95": wilson(kw_any, kw_scored),
        },
        "keyword_hit_all": {
            "k": kw_all,
            "n": kw_scored,
            "rate": round(kw_all / kw_scored, 4) if kw_scored else None,
            "wilson95": wilson(kw_all, kw_scored),
        },
        "acceptance_ms": {
            "median": pct([q.get("acceptance_ms") for q in queries], 0.5),
            "p95": pct([q.get("acceptance_ms") for q in queries], 0.95),
        },
        "observed_terminal_ms": {
            "median": pct([q.get("observed_terminal_ms") for q in queries], 0.5),
            "p95": pct([q.get("observed_terminal_ms") for q in queries], 0.95),
        },
        "token_totals_recorded": token_totals or None,
    }


def main() -> int:
    root, dataset_path, out_path = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    gold = {}
    gold_snippets = {}
    for line in dataset_path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            gold[row["id"]] = row.get("gold_answer_keywords") or []
            gold_snippets[row["id"]] = [
                g.get("snippet", "")
                for g in (row.get("gold_evidence") or [])
                if isinstance(g, dict)
            ]
    configs = []
    for artifact in sorted(root.rglob("*.json")):
        if artifact.name.startswith(("summary", "auarc")) or any(
            "rejected" in part for part in artifact.parts
        ):
            continue
        try:
            art = json.loads(artifact.read_text(encoding="utf-8"))
        except Exception:
            continue
        if "queries" not in art:
            continue  # aggregate/summary files (ragtruth-qa-summary.json etc.)
        try:
            configs.append(score_config(artifact, gold, gold_snippets))
        except Exception as exc:  # runner aggregate files etc.
            print(f"skip {artifact}: {exc}")
    # Paired comparisons on per-query keyword-hit-any (same queries, same corpus):
    # exact McNemar (binomial) for discordant pairs < 25, chi2-corrected otherwise.
    paired = []
    by_config = {}
    for artifact in sorted(root.rglob("*.json")):
        if artifact.name.startswith("summary") or any(
            "rejected" in part for part in artifact.parts
        ):
            continue
        try:
            art = json.loads(artifact.read_text(encoding="utf-8"))
        except Exception:
            continue
        if "queries" not in art:
            continue
        hits = {}
        for q in art["queries"]:
            resp = ((q.get("evaluation_sample") or {}).get("response") or "").lower()
            keywords = [str(k).lower() for k in gold.get(q.get("query_id"), [])]
            hits[q.get("query_id")] = bool(resp and keywords and any(k in resp for k in keywords))
        by_config[art.get("config_name") or artifact.parent.name] = hits
    names = sorted(by_config)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a_hits, b_hits = by_config[names[i]], by_config[names[j]]
            common = [qid for qid in a_hits if qid in b_hits]
            a_only = sum(1 for qid in common if a_hits[qid] and not b_hits[qid])
            b_only = sum(1 for qid in common if b_hits[qid] and not a_hits[qid])
            discordant = a_only + b_only
            if discordant == 0:
                method, p_value = "exact_binomial", 1.0
            elif discordant < 25:
                from math import comb

                k = min(a_only, b_only)
                p_value = min(1.0, 2 * sum(comb(discordant, x) for x in range(k + 1)) / 2**discordant)
                method = "exact_binomial"
            else:
                stat = (abs(a_only - b_only) - 1) ** 2 / discordant
                p_value = math.erfc(math.sqrt(stat / 2))
                method = "chi2_corrected"
            paired.append(
                {
                    "a": names[i],
                    "b": names[j],
                    "metric": "keyword_hit_any",
                    "n_common": len(common),
                    "a_only": a_only,
                    "b_only": b_only,
                    "discordant": discordant,
                    "method": method,
                    "p_value": round(p_value, 6),
                }
            )
    summary = {"n_configs": len(configs), "configs": configs, "paired_keyword_hit": paired}
    out_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    for c in configs:
        print(
            c["config"],
            "n=",
            c["n_queries"],
            "outcomes=",
            c["outcomes"],
            "kw_any=",
            c["keyword_hit_any"],
            "recall@k=",
            c["recall_at_k_mean"],
        )
    print(f"wrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
