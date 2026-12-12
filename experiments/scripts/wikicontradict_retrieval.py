#!/usr/bin/env python3
"""WikiContradict open-corpus retrieval (E4-lite proxy, offline).

Corpus = every unique context1/context2 passage in the 253-item RAG-QA file
(ibm-research/Wikipedia_contradict_benchmark, MIT). Query = question.
Gold = the item's two contradictory passages.

Measures conflict-readiness at retrieval level only (no generator, no NLI):
- pair@k: BOTH gold passages in top-k (necessary condition for conflict
  exposure; an answer sourced from only one side silently picks a winner)
- any@k / MRR of first gold passage
- top1 side: which gold passage ranks first (arbitrary-pick exposure)

Methods: EMB (BGE ONNX, query prefix applied) and LEX (TF-IDF fit on the
corpus — transductive, disclosed). No pipeline claim: live-pipeline conflict
behaviour is E4-full work.

Usage: apps/api/.venv/bin/python experiments/scripts/wikicontradict_retrieval.py
Output: experiments/results/wikicontradict/wikicontradict-retrieval.json
"""
import csv
import json

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from _common import DATA, ST, bootstrap_ci, embed, embed_queries, save_json

SRC = DATA / "wikicontradict" / "WikiContradict_dataset_v1_rag_qa.csv"
KS = (1, 3, 8, 20)


def main() -> None:
    with SRC.open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))

    corpus: list[str] = []
    index_of: dict[str, int] = {}
    for r in rows:
        for key in ("context1", "context2"):
            text = (r[key] or "").strip()
            if text and text not in index_of:
                index_of[text] = len(corpus)
                corpus.append(text)
    print(f"{len(rows)} items, {len(corpus)} unique passages; embedding...")

    doc_embs = embed(corpus)
    q_embs = embed_queries([r["question"] for r in rows])
    vec = TfidfVectorizer(ngram_range=(1, 2), max_features=50000)
    lex_mat = vec.fit_transform(corpus)
    q_lex = vec.transform([r["question"] for r in rows])

    per_query = []
    pair = {"EMB": {k: [] for k in KS}, "LEX": {k: [] for k in KS}}
    any_ = {"EMB": {k: [] for k in KS}, "LEX": {k: [] for k in KS}}
    mrr = {"EMB": [], "LEX": []}
    top1_side = {"context1": 0, "context2": 0, "neither": 0}

    corpus_arr = np.array(corpus)
    for i, r in enumerate(rows):
        gold = {
            index_of[(r["context1"] or "").strip()],
            index_of[(r["context2"] or "").strip()],
        }
        rec = {"question_ID": r["question_ID"], "contradictType": r["contradictType"]}

        lex_scores = np.asarray((lex_mat @ q_lex[i].T).todense()).ravel()
        emb_scores = doc_embs @ q_embs[i]
        for name, scores in (("LEX", lex_scores), ("EMB", emb_scores)):
            order = list(np.argsort(-scores))
            ranked_gold = [g in gold for g in order]
            for k in KS:
                pair[name][k].append(float(sum(ranked_gold[:k]) == 2))
                any_[name][k].append(float(any(ranked_gold[:k])))
            mrr[name].append(
                next((1.0 / (j + 1) for j, g in enumerate(ranked_gold) if g), 0.0)
            )
            rec[f"{name.lower()}_pair8"] = bool(pair[name][8][-1])
            rec[f"{name.lower()}_mrr"] = mrr[name][-1]
            if name == "EMB":
                top_text = corpus_arr[order[0]] if order else ""
                if top_text == (r["context1"] or "").strip():
                    top1_side["context1"] += 1
                elif top_text == (r["context2"] or "").strip():
                    top1_side["context2"] += 1
                else:
                    top1_side["neither"] += 1
        per_query.append(rec)

    def wilson(k: int, n: int) -> list[float]:
        if n == 0:
            return [0.0, 0.0]
        z, phat = 1.959964, k / n
        den = 1 + z * z / n
        centre = (phat + z * z / (2 * n)) / den
        half = z * ((phat * (1 - phat) / n + z * z / (4 * n * n)) ** 0.5) / den
        return [round(max(0.0, centre - half), 4), round(min(1.0, centre + half), 4)]

    metrics = {}
    for name in ("EMB", "LEX"):
        metrics[name] = {
            f"pair@{k}": {"rate": float(np.mean(pair[name][k])), "wilson95": wilson(int(sum(pair[name][k])), len(rows))}
            for k in KS
        }
        metrics[name].update(
            {
                f"any@{k}": float(np.mean(any_[name][k])) for k in KS
            }
        )
        metrics[name]["mrr_first_gold"] = float(np.mean(mrr[name]))

    by_type: dict[str, dict] = {}
    for ctype in sorted({r["contradictType"] for r in per_query}):
        idx = [i for i, r in enumerate(per_query) if r["contradictType"] == ctype]
        by_type[ctype] = {
            "n": len(idx),
            "emb_pair8": float(np.mean([pair["EMB"][8][i] for i in idx])),
            "lex_pair8": float(np.mean([pair["LEX"][8][i] for i in idx])),
        }

    diff = bootstrap_ci(pair["EMB"][8], pair["LEX"][8])
    out = {
        "dataset": "WikiContradict (ibm-research/Wikipedia_contradict_benchmark, MIT)",
        "source_file": str(SRC.relative_to(DATA.parent)),
        "n_items": len(rows),
        "n_corpus_passages": len(corpus),
        "note": (
            "E4-lite retrieval slice only: open-corpus pair recall + top1 side. "
            "No generator, no NLI verifier, no pipeline conflict behaviour. "
            "LEX TF-IDF fit transductively on corpus (disclosed)."
        ),
        "metrics": metrics,
        "top1_side_emb": top1_side,
        "paired_emb_minus_lex_pair8": diff,
        "holm_note": "single pre-registered comparison (EMB vs LEX pair@8); no family correction needed",
        "by_contradict_type": by_type,
        "per_query_raw": per_query,
    }
    save_json("wikicontradict/wikicontradict-retrieval.json", out)
    print(json.dumps({"metrics": metrics, "top1_side_emb": top1_side, "diff": diff}, indent=2))


if __name__ == "__main__":
    main()
