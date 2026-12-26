# CiteLatch: Claim-Level Verification and Selective Abstention in Local Retrieval-Augmented Generation

**Target venue:** *Journal of Open Research Software* (JORS, Ubiquity Press — software meta-paper track)  
**Status:** **ACTIVE PAPER A CANDIDATE (`Q1` ratified 2026-12-26) — DRAFT TEMPLATE.** Replace all `[AUTHOR TO CONFIRM]` / `[PENDING]` fields, stage Zenodo archive via [../../ZENODO_CHECKLIST.md](../../ZENODO_CHECKLIST.md), and verify current Ubiquity Press template, APC (~£350–400 / ~$490 USD / waiver policy), Scopus Sources status, and license rules before submission.  
**Config version:** `1.39` (`app 0.1.0`) · **Reference snapshot:** commit `e7f902d` (`feature/citelatch-rebrand`; no GitHub release/tag; Zenodo DOI `[PENDING]`)

---

## Title
CiteLatch: Claim-Level Verification and Selective Abstention in Local Retrieval-Augmented Generation

## Authors
1. Vaddi Maithresh — Department of Computer Science and Engineering, Keshav Memorial Institute of Technology, Hyderabad, India (`maithreshvaddi16@gmail.com`, ORCID: `[AUTHOR TO CONFIRM]`)
2. Pandem Varun Sai — Same affiliation (`varunsaip2005@gmail.com`, ORCID: `[AUTHOR TO CONFIRM]`)
3. Sutrave Aakash — Same affiliation (`aakash123ash@gmail.com`, ORCID: `[AUTHOR TO CONFIRM]`)
4. Sriramula Srishanth — Same affiliation (`Srishanthsriramula4@gmail.com`, ORCID: `[AUTHOR TO CONFIRM]`)
5. Challa Sundeep Babu *(Corresponding Author)* — Assistant Professor, Same affiliation (`sundeepchallakmit@gmail.com`, ORCID: `[AUTHOR TO CONFIRM]`)
6. P. Kirankumar *(Corresponding Author)* — Assistant Professor, Same affiliation (`kirankumar99511@gmail.com`, ORCID: `[AUTHOR TO CONFIRM]`)

## Abstract
CiteLatch is an open-source, local-first retrieval-augmented generation (RAG) research workbench for auditing claim-level verification, bounded recovery retries, and selective abstention without cloud API dependencies. Built on FastAPI, LangGraph, torch-free ONNX Runtime (`BAAI/bge-small-en-v1.5`), Qdrant, MongoDB 7+, React 18, and an MCP stdio server, CiteLatch executes quantized 3B language models locally via MLX, Ollama, or `llama.cpp`. For each query, it logs retrieved passages, SHA-256 source digests, decomposed claims, verifier explanations, retries, and abstention decisions. It ships versioned evaluation harnesses (`baseline_v1.jsonl` and `experiments/scripts/`), rescued byte-identical baseline artifacts across `config 1.33`–`1.39` with SHA-256 checksums, and explicit reporting of `citation_correctness` denominators alongside delivery coverage.

## Keywords
retrieval-augmented generation; selective abstention; claim verification; local LLM; reproducibility; research software

---

## (1) Overview

### Introduction
Systems that verify LLM drafts and abstain on unsupported claims introduce a measurement hazard: comparing configurations solely on delivered answers creates selection bias when abstention sets differ. CiteLatch provides a single-machine research workbench that makes retrieval, claim-level NLI verification, retry budgets, and abstention reasons observable and reproducible with local quantized models. CiteLatch is independent of Ge et al.'s metadata-governed *TrustRAG* (EMNLP 2026); older internal runs used the temporary name TrustRAG prior to rebranding.

### Implementation and architecture
- **Ingestion & storage:** Documents (PDF, DOCX, TXT, MD, CSV, JSON, HTML) are validated, chunked, hashed with SHA-256 in MongoDB 7+, and indexed in per-KB Qdrant collections (384-d BGE-small-en-v1.5 ONNX dense + BM25-style sparse vectors fused via RRF `k=60`; optional MiniLM ONNX reranker disabled by default).
- **Pipeline (`config 1.39`):** *Query → Route → Hybrid Retrieve → SHA-256 & Validity Audit → Grounded Generate → Decompose → Verify → Recover (max 1 retry) or Abstain*.
- **Provider-calibrated prompting:** MLX uses a plain-text system prompt with explicit end-of-sentence `[Segment 1]` guidance and XML user fences; `llama.cpp` (reverted in `1.37`) and Ollama keep compact XML; opt-in Gemini uses full XML.
- **Interfaces:** REST API + SSE live trace, React 18 workbench, CLI launcher (`scripts/serve.py`), and read-only MCP stdio server.

### Quality control
- Automated backend tests (pytest, 78% coverage floor), Ruff lint/format, mypy ratchet (ceiling 0), frontend Vitest/ESLint/Vite build, CSS token-drift and port-sync checks, plus GitHub Actions Security (Bandit, pip-audit, npm audit, gitleaks).
- **Important limitation (honest QC note):** Backend tests heavily mock Mongo/Qdrant/LLM; live end-to-end verification is performed separately via `scripts/eval/run_baseline_eval.py` against `baseline_v1.jsonl` (7 SHA-256-tracked documents, 27 queries).
- **Clean `v1.39` 3-provider baseline (`baseline_v1.jsonl`, 8 GB Apple M2):**
  - Ollama `granite4.2:3b` (`9fbcb8f`): `22/27` match, `3/3` abstentions, `citation_correctness = 0.7632` (`19/19` completed), `p50 = 15.11s`, `p95 = 38.70s`.
  - MLX `Llama-3.2-3B-Instruct-4bit` (`baseline-20261224-v139/`): `22/27` match, `3/3` abstentions, `citation_correctness = 1.0000` (`16/19` completed), `p50 = 10.07s`, `p95 = 28.60s`.
  - Llama App `SmolLM3-3B-GGUF:Q4_K_M` (`9fbcb8f`): `20/27` match, `2/3` abstentions (`q017`), `citation_correctness = 1.0000` (`2/19` completed; 7 exact / 10 prefix literal `[Segment N]`), `p50 = 10.13s`, `p95 = 23.60s`.
- **Checksum verification:** `shasum -a 256 -c experiments/results/baseline-freeze-20261225/SHA256SUMS` (25/25 `OK`).

---

## (2) Availability

- **Operating system:** macOS (Apple Silicon / MLX), Linux, Windows 11.
- **Programming language:** Python 3.11–3.12, JavaScript (React 18 / Node.js 22+).
- **Additional system requirements:** MongoDB 7+; local inference server (Ollama, Llama App/`llama.cpp`, or MLX) recommended ≥8 GB RAM.
- **Dependencies:** Locked in `apps/api/uv.lock` and `apps/web/package-lock.json`.
- **List of contributors:** `[AUTHOR TO CONFIRM exact contribution summary for all six authors.]`
- **Archive:** `[PENDING: Zenodo DOI + versioned release tag.]`
- **Code repository:** `https://github.com/MaithreshVaddi-27/Citelatch` (MIT License).
- **Language:** English.

## (3) Reuse potential
Researchers studying selective QA, RAG verification, abstention trade-offs, and small-model prompting can swap models via `apps/api/config/models.yaml`, run reproducible paired fixtures via `scripts/eval/run_baseline_eval.py`, or call `citelatch_verify_claim` over MCP. Extension points: new LLM providers (`apps/api/app/llm/providers/`), custom chunking strategies, and independent judge profiles (`apps/api/config/evaluation/`). Support channel: GitHub Issues / `sundeepchallakmit@gmail.com`.

## Acknowledgements / Funding / Competing Interests / AI Disclosure
`[AUTHOR TO CONFIRM all required Ubiquity Press / JORS declarations prior to submission.]`
