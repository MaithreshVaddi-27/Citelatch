---
title: 'CiteLatch: Claim-Level Verification and Selective Abstention in Local Retrieval-Augmented Generation'
tags:
  - Python
  - React
  - retrieval-augmented generation
  - claim verification
  - selective abstention
  - local LLM
  - reproducibility
authors:
  - name: Vaddi Maithresh
    orcid: 0000-0000-0000-0000 # [AUTHOR TO CONFIRM]
    affiliation: 1
  - name: Pandem Varun Sai
    orcid: 0000-0000-0000-0000 # [AUTHOR TO CONFIRM]
    affiliation: 1
  - name: Sutrave Aakash
    orcid: 0000-0000-0000-0000 # [AUTHOR TO CONFIRM]
    affiliation: 1
  - name: Sriramula Srishanth
    orcid: 0000-0000-0000-0000 # [AUTHOR TO CONFIRM]
    affiliation: 1
  - name: Challa Sundeep Babu
    orcid: 0000-0000-0000-0000 # [AUTHOR TO CONFIRM]
    corresponding: true
    affiliation: 1
  - name: P. Kirankumar
    orcid: 0000-0000-0000-0000 # [AUTHOR TO CONFIRM]
    corresponding: true
    affiliation: 1
affiliations:
  - name: Department of Computer Science and Engineering, Keshav Memorial Institute of Technology, Hyderabad, India
    index: 1
date: 25 December 2026
bibliography: paper.bib
---

# Summary

<!-- PARKED 2026-12-26: Q1 selected TMLR (Paper B) and JORS (Paper A). JOSS is NOT Scopus-indexed and is ineligible until ~2027-02-27 (6-month rule). Preserved for reference only. -->

CiteLatch is an open-source, local-first retrieval-augmented generation (RAG) workbench that makes evidence retrieval, claim-level verification, bounded retries, and selective abstention transparent and reproducible. It combines a FastAPI and LangGraph backend, torch-free ONNX Runtime embeddings (`BAAI/bge-small-en-v1.5`), embedded or remote Qdrant vector storage, MongoDB 7+ persistence, a React 18 web interface, and a standard-I/O Model Context Protocol (MCP) server. CiteLatch runs end-to-end on local quantized language models via MLX (Apple Silicon), Ollama, or `llama.cpp` / Llama App without cloud API keys, and offers optional opt-in Gemini support.

# Statement of need

Retrieval-augmented generation reduces ungrounded fluency [@lewis2020rag], yet systems that verify and filter drafts introduce a measurement blind spot: abstaining on difficult questions alters the subset of evaluated answers. Researchers, auditors, and engineers working on selective question answering need local, reproducible tooling that records why a draft was delivered, retried, or withheld alongside SHA-256 provenance digests for retrieved evidence.

Existing frameworks focus on pipeline orchestration rather than claim-level auditability or hardware-constrained local evaluation. CiteLatch fills this gap by providing:

- **One-server-at-a-time local execution** (`scripts/serve.py llm`) suited to 8 GB laptops, defaulting to MLX (`mlx-community/Llama-3.2-3B-Instruct-4bit`) on Apple Silicon and Ollama (`granite4.2:3b`) elsewhere.
- **Explicit claim verification and abstention traces**, separating retrieval failures, low claim coverage, evidence conflicts, truncation, and prompt-scaffolding echoes.
- **Reproducible evaluation harnesses** and automated quality gates (`pytest` with 78% coverage floor, 134 frontend Vitest tests, mypy ratchet, Ruff, and CI checks across Linux, macOS, and Windows).

CiteLatch is distinct from Ge et al.'s metadata-governed *TrustRAG* [@ge2026trustrag]; older internal archives used the temporary name TrustRAG before rebranding to CiteLatch.

# Software design

The pipeline executes eight stages: *Query → Route → Hybrid Retrieve → Grounded Generate → Decompose → Verify → Audit (SHA-256) → Recover or Abstain*. Hybrid retrieval combines dense ONNX embeddings with sparse lexical matching and Reciprocal Rank Fusion (optional ONNX cross-encoder reranking is disabled by default). At configuration version `1.39`, MLX small models use a plain-text system prompt with an explicit end-of-sentence `[Segment 1]` rule and `<premise>`/`<query>` user fences to suppress XML template echoing observed on WikiContradict [@hou2024wikicontradict]; `llama.cpp` (reverted from plain-text in `1.37`) and Ollama keep the compact XML prompt; Gemini uses the full XML prompt. Default recovery allows one retry (`max_recovery_attempts: 1`, lowered in `1.38`). Browser sessions use HTTP-only cookie JWT authentication with CSRF protection on cookie-authenticated writes and tenant-scoped database queries.

# Research impact statement

CiteLatch has been exercised on a frozen 27-query policy fixture (`baseline_v1.jsonl`, complete clean 3-provider `config 1.39` baseline in `experiments/results/baseline-freeze-20261225/`: Ollama `22/27`, `cit 0.7632 (19/19)`; MLX `22/27`, `cit 1.0000 (16/19)`; Llama App `20/27`, `cit 1.0000 (2/19)`), a 10-item WikiContradict pilot (`v1.34`–`v1.35`), and historical paired pilots over ASQA [@stelmakh2022asqa], WikiContradict [@hou2024wikicontradict], RAGTruth [@niu2024ragtruth], HaluEval-QA [@li2023halueval], and FEVER [@thorne2018fever]. All retained counts, scripts, checksums (`SHA256SUMS`), and limits are published in the repository (`docs/final-audit/evaluation-report-2026-12-24.md`) without claiming superiority or human-validated factual accuracy.

# AI usage disclosure

*[AUTHOR TO CONFIRM: Disclose any generative AI tools used during software development, documentation, or manuscript drafting per JOSS policy.]*

# Acknowledgements

*[AUTHOR TO CONFIRM institutional acknowledgements and funding status.]*

# References
