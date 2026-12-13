#!/usr/bin/env python3
"""RGB retrieval ranking (proxy): LEX vs EMB vs EMB+RERANK over positive+negative pools.

Usage: apps/api/.venv/bin/python experiments/scripts/rgb_retrieval.py [--only refine|fact|all]
Output: experiments/results/rgb/rgb-retrieval-{refine,fact}.json
Caveat: RGB pools were constructed by retrieving positives for the query — LEX perfection
is a suspected pool-construction artifact (see experiments/EVALUATION_COMPARISON.md).
CE pairs use (query, document) order and one batched predict (2026-12-13);
earlier runs fed (document, query) — treat pre-fix rerank numbers as suspect.
"""
import argparse, json
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from _common import DATA, ST, bootstrap_ci, cross_encoder, embed, embed_queries, save_json

def run_rgb(filename, label):
    recs = [json.loads(l) for l in open(DATA / "rgb" / filename) if l.strip()]
    passages = [p for r in recs for p in r["positive"] + r["negative"]]
    vec = TfidfVectorizer(ngram_range=(1, 2), max_features=50000); vec.fit(passages)
    print(f"[rgb:{label}] {len(recs)} queries, {len(passages)} passages; embedding...", flush=True)
    doc_embs = embed(passages); q_embs = embed_queries([r["query"] for r in recs])
    lex = vec.transform(passages); qlex = vec.transform([r["query"] for r in recs])
    ce = cross_encoder()
    mrr = {k: [] for k in ["LEX", "EMB", "EMB+RERANK"]}
    hits = {k: {1: [], 3: [], 5: []} for k in mrr}; ans_hit1 = {k: [] for k in mrr}

    # Pass 1: LEX/EMB orders + collect CE pairs for one batched predict.
    staged, all_pairs, off = [], [], 0
    for i, r in enumerate(recs):
        np_, nn_ = len(r["positive"]), len(r["negative"])
        idx = list(range(off, off + np_ + nn_)); off += np_ + nn_
        ispos = np.zeros(len(idx), bool); ispos[:np_] = True
        pool = r["positive"] + r["negative"]
        gold_answers = [a.lower() for grp in r["answer"] for a in (grp if isinstance(grp, list) else [grp])]
        lex_scores = (lex[idx] @ qlex[i].T).toarray()[0]
        lex_order = list(np.argsort(-lex_scores))
        emb_scores = doc_embs[idx] @ q_embs[i]
        emb_order = list(np.argsort(-emb_scores))
        top20 = emb_order[:20]
        staged.append((r, pool, ispos, gold_answers, lex_order, emb_order, top20, len(all_pairs)))
        all_pairs.extend((r["query"], pool[j]) for j in top20)  # CE: (query, document)
    print(f"[rgb:{label}] scoring {len(all_pairs)} CE pairs (batched)...", flush=True)
    ce_scores = np.concatenate(
        [np.asarray(ce.predict(all_pairs[s:s + 1024])) for s in range(0, len(all_pairs), 1024)]
    ) if all_pairs else np.array([])

    # Pass 2: metrics in original per-query order.
    for pos, (r, pool, ispos, gold_answers, lex_order, emb_order, top20, pstart) in enumerate(staged):
        def rank_metrics(order, key):
            ranked_pos = [ispos[j] for j in order]
            for k in (1, 3, 5): hits[key][k].append(float(any(ranked_pos[:k])))
            mrr[key].append(next((1.0 / (j + 1) for j, p in enumerate(ranked_pos) if p), 0.0))
            top_text = pool[order[0]].lower() if order else ""
            ans_hit1[key].append(float(any(a in top_text for a in gold_answers)))
        rank_metrics(lex_order, "LEX")
        rank_metrics(emb_order, "EMB")
        rs = ce_scores[pstart:pstart + len(top20)] if top20 else np.array([])
        rank_metrics([top20[j] for j in np.argsort(-rs)] + emb_order[20:], "EMB+RERANK")
    out = {"dataset": filename, "subset_label": label, "n_queries": len(recs),
           "note": "primary=refine; candidate pool = positive+negative passages as given; no generator; BGE query prefix applied; CE (query,document) batched (fixed 2026-12-13)",
           "metrics": {},
           "per_query_raw": [
               {
                   "query_index": idx,
                   "lex_hit3": bool(hits["LEX"][3][idx]),
                   "emb_hit3": bool(hits["EMB"][3][idx]),
                   "rerank_hit3": bool(hits["EMB+RERANK"][3][idx]),
                   "lex_mrr": mrr["LEX"][idx],
                   "emb_mrr": mrr["EMB"][idx],
                   "rerank_mrr": mrr["EMB+RERANK"][idx],
               }
               for idx in range(len(recs))
           ]}
    for k in mrr:
        out["metrics"][k] = {f"recall@{kk}": float(np.mean(hits[k][kk])) for kk in (1, 3, 5)}
        out["metrics"][k]["mrr"] = float(np.mean(mrr[k])); out["metrics"][k]["answer_in_top1_passage"] = float(np.mean(ans_hit1[k]))
    out["paired_emb_minus_lex_mrr"] = bootstrap_ci(mrr["EMB"], mrr["LEX"])
    out["paired_rerank_minus_emb_mrr"] = bootstrap_ci(mrr["EMB+RERANK"], mrr["EMB"])
    out["mcnemar_hit3_emb_vs_lex"] = ST.mcnemar_test([bool(x) for x in hits["EMB"][3]], [bool(x) for x in hits["LEX"][3]])
    save_json(f"rgb/rgb-retrieval-{label}.json", out)
    return out

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--only", default="all", choices=["refine", "fact", "all"])
    a = ap.parse_args()
    if a.only in ("refine", "all"): run_rgb("rgb_en_refine.json", "refine")
    if a.only in ("fact", "all"): run_rgb("en_fact.json", "fact")
    print("done:", a.only)
