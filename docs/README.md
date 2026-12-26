# CiteLatch documentation

New here? [Install CiteLatch](../README.md#installation), [start the workbench](../README.md#3-verify-and-launch) and [try two questions](../README.md#via-the-playground-ui). One question has a clear answer. The other asks for information the document leaves out.

## Run and operate the application

| I want to… | Start here |
|---|---|
| Pick a model for my machine | [Provider choices](../README.md#supported-llm-providers) and [model settings](architecture/production-config-guide.md) |
| Fix a startup or connection problem | [Troubleshooting](deployment/onboarding-troubleshooting.md) and [Gemini access](deployment/onboarding-troubleshooting.md#gemini-access) |
| Interpret activity and reliability | [Dashboard](../README.md#read-the-dashboard) and [release audit](archive/agent-handoff/r07-release-manifest.md) |
| Understand memory use and response time | [Performance guide](deployment/performance-guide.md) and [measured provider checks](engineering/backend-model-readiness-2026-12-18.md) |
| Configure a deployment | [Environment and Compose](deployment/README.md), [deployment checklist](deployment/deployment-guide.md) and [rollback procedure](deployment/deployment-runbook.md) |
| Review a trust boundary | [Security controls](security/security-controls.md), [threat model](security/threat-model.md) and [private reporting](../SECURITY.md) |

## Change the product

- [Contributing](../CONTRIBUTING.md) covers tests and change review. The [tool guide](../scripts/README.md) explains which commands can start services or write data.
- [System architecture](architecture/architecture.md) maps the components. Follow the [project walkthrough](architecture/project-guide.md), [retrieval reference](architecture/rag-architecture.md) and [worked explanations](architecture/rag-deep-dive.md) for more detail.
- The [specification](architecture/specifications.md) describes intended behavior. Verify shipped defaults against [model policy](../apps/api/config/models.yaml), [environment settings](../.env.example) and [ports](../config/ports.yaml). The [architecture decisions](architecture/decision-log.md) explain earlier choices.
- [Design guidance](design/README.md) links the [design system](design/dark-luxury/README.md) and [web implementation notes](../apps/web/DESIGN.md).
- The [roadmap](roadmap.md) lists open work. The [engineering log](engineering/backend-changelog-and-recommendations.md) and [benchmark snapshots](engineering/benchmark-results/) preserve past observations.

## Evaluate a change

Use the [application baseline](evaluation/methodology.md) for the 27-question fixture. The [separate API harness](../apps/api/scripts/eval/README.md) uses 33 probes and different scoring. Read the [consolidated multi-dataset evaluation report](final-audit/evaluation-report-2026-12-24.md) for the latest Dec 23–24 results across all local providers and retained external benchmarks, or the earlier [December 18 results](engineering/backend-model-readiness-2026-12-18.md) alongside the [reviewed data](engineering/benchmark-results/backend-2026-12-18.json). Retrieving a source, answering a question and citing it correctly are separate outcomes.

## Research and archive

Start with the [2026-12-25/26 product & publication audit](audit-2026-12-25/README.md) (`config 1.39`, `Q1` ratified **TMLR** / **JORS**, `Q7` protocol) and the earlier [final audit](final-audit/README.md) snapshot (`2026-12-24`). Historical multi-revision reports, logs, and pilot notes live in the [archive](archive/README.md): [agent handoff](archive/agent-handoff/README.md), [research readiness](archive/research-readiness/), and [initial research audits](archive/research/README.md). For active research protocols, read the [experiment matrix](archive/agent-handoff/r04-experiment-matrix.md) and [experiment guide](../experiments/README.md).

The [journal manuscript draft](research-paper/CiteLatch_Research_Paper.pdf) (8 pp.) studies retry budgets and abstention. See the [source](research-paper/main.tex), [evidence and submission checklist](research-paper/REMAINING_WORK.md), [Zenodo data checklist](research-paper/ZENODO_CHECKLIST.md), and [venue strategy](research-paper/submissions/VENUE_STRATEGY.md).

Some source datasets and pilot records remain private or local-only. Keep archived records intact and cite their revision when quoting older numbers.
