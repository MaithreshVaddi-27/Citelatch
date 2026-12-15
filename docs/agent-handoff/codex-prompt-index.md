# Codex prompt index — run sequentially, one stage at a time

| Prompt | Stage | Model | Depends on | Owner gate |
|---|---|---|---|---|
| `codex-prompts/P00-context-baseline.md` | P00 Context & baseline | **Astra** | — | Q8 (push) |
| `codex-prompts/P01-repository-cleanup.md` | P01 Cleanup (docs honesty) | **GPT-Sol** (Astra reviews diff) | P00 | Q6 |
| `codex-prompts/P02-correctness-security.md` | P02 Correctness & security | **Astra** | P00 | — |
| `codex-prompts/P03-evaluation-infrastructure.md` | P03 Eval infra | **Astra** | P00 | — |
| `codex-prompts/P04-baselines-benchmarks.md` | P04 Baselines | **Astra** | P03 | Q2, Q3, Q4 |
| `codex-prompts/P05-ablations-statistics.md` | P05 Ablations/stats | **Astra** | P04 | — |
| `codex-prompts/P06-core-method.md` | P06 Core RAG method | **Astra** | P05 | Evidence gate |
| `codex-prompts/P07-architecture-reliability.md` | P07 Architecture/perf | **Astra** | P02 | — |
| `codex-prompts/P08-frontend-dx.md` | P08 Frontend/DX | **GPT-Sol** (Astra owns Q5) | P02 | Q5 |
| `codex-prompts/P09-cross-platform-repro.md` | P09 Cross-platform | **GPT-Sol executes, Astra judges** | P03 | — |
| `codex-prompts/P10-final-audit.md` | P10 Final audit (gate) | **Astra** | P04+P05+P09 | Q7 (humans) |
| `codex-prompts/P11-manuscript-artifact.md` | P11 Manuscript | **Astra** (Sol drafts tables) | P10 GO | Q1 |

Routing rule: never route a research-critical decision to Sol to save tokens. Mixed tasks: Astra decides, Sol executes narrow subtasks, Astra re-reviews the diff. Each prompt is self-contained (CRAFT + TOON) — paste exactly one per Codex session, in order, and record the outcome in `execution-log.md`.
