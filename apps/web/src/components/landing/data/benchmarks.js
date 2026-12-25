/**
 * CiteLatch — landing page content.
 *
 * Every string on the marketing page lives here so the components stay
 * presentational and the copy can be reviewed in one place.
 *
 * Split by section. Each module owns one export; `data/index.js` re-exports
 * them for the components that want a single import.
 *
 * Benchmark figures carry their provenance in the `note` field. CiteLatch's
 * own numbers are measured on the internal reliability fixture documented in
 * `docs/evaluation/`. Do not add a number without a source.
 */

/**
 * The benchmark sets.
 */
export const BENCHMARK_TABS = [
  { id: 'accuracy', label: 'Grounding' },
  { id: 'speed', label: 'Latency' },
  { id: 'coverage', label: 'Coverage' },
]

/**
 * The measured tables.
 *
 * Every figure below is read from one committed run of the evaluation harness:
 *
 *   experiments/results/baseline-freeze-20261225/baseline-20261225-v139/
 *     citelatch_ollama_granite42_3b_20261225_v139_1.39_20261225T052239199252Z.json
 *
 * That run is the frozen 27-query baseline (`baseline_v1.jsonl`), config 1.39,
 * commit 9fbcb8f, Ollama `granite4.2:3b`, against the disposable fixture KB
 * `6b2dfab7cdef68b0d6f4b03b`, at top_k 8. There are no competitor figures
 * here: every number is ours, and the caption names the exact run.
 */
const SOURCE =
  'Frozen 27-query baseline (baseline_v1.jsonl) · config 1.39 · commit 9fbcb8f (per MANIFEST.json) · Ollama granite4.2:3b · top_k 8 · KB 6b2dfab7cdef68b0d6f4b03b.'

const RUN_LINK = {
  href: 'https://github.com/MaithreshVaddi-27/Citelatch/blob/baseline-v1.39-freeze/experiments/results/baseline-freeze-20261225/baseline-20261225-v139/citelatch_ollama_granite42_3b_20261225_v139_1.39_20261225T052239199252Z.json',
  linkText: 'Raw run JSON',
}

const METHODOLOGY = {
  href: 'https://github.com/MaithreshVaddi-27/Citelatch/blob/baseline-v1.39-freeze/docs/evaluation/methodology.md',
  linkText: 'Read the methodology',
}

export const BENCHMARKS = {
  accuracy: {
    id: 'accuracy',
    title: 'Retrieval and citation metrics on the frozen fixture',
    desc:
      'How well the retriever placed the gold evidence across the 24 queries with positive judgments, plus citation correctness across all 19 completed answers.',
    note: `${SOURCE} Retrieval eval uses top_k 8; generation context carried up to 3 segments (lean tier).`,
    runLink: RUN_LINK,
    link: METHODOLOGY,
    lowerIsBetter: false,
    metrics: [
      {
        label: 'Recall@8',
        value: 95.8,
        suffix: '%',
        width: '95.8%',
        lead: true,
        note: '24 eligible queries (3 excluded)',
      },
      {
        label: 'Hit rate@8',
        value: 100,
        suffix: '%',
        width: '100%',
        note: '24 of 24 eligible queries',
      },
      {
        label: 'MRR@8',
        value: 97.2,
        suffix: '%',
        width: '97.2%',
        note: '24 eligible queries',
      },
      {
        label: 'Citation correctness',
        value: 76.3,
        suffix: '%',
        width: '76.3%',
        note: '19 of 19 completed answers scored',
      },
    ],
  },
  speed: {
    id: 'speed',
    title: 'End-to-end latency per query',
    desc:
      'Observed terminal time for the whole loop: retrieval, generation, claim decomposition, NLI audit, and up to one recovery attempt. Longer bars are slower.',
    note: `${SOURCE} Observed terminal time across all 27 queries on an 8 GB Apple M2 (5 s polling granularity, --poll-interval 5.0).`,
    runLink: RUN_LINK,
    link: METHODOLOGY,
    lowerIsBetter: true,
    metrics: [
      {
        label: 'Fastest query',
        value: 5059,
        suffix: ' ms',
        width: '8.4%',
        note: 'minimum',
      },
      {
        label: 'Median query',
        value: 15114,
        suffix: ' ms',
        width: '25.1%',
        lead: true,
        note: 'p50',
      },
      {
        label: '95th percentile',
        value: 38699,
        suffix: ' ms',
        width: '64.3%',
        note: 'p95',
      },
      {
        label: 'Slowest query',
        value: 60157,
        suffix: ' ms',
        width: '100%',
        note: 'maximum',
      },
    ],
  },
  coverage: {
    id: 'coverage',
    title: 'Outcome match by query class',
    desc:
      'The share of queries whose outcome matched the dataset expectation — answered where an answer existed, withheld where evidence did not support one. Not human-judged factual accuracy.',
    note: `${SOURCE} Each class is scored against the expected outcome recorded in baseline_v1.jsonl; q011 matched as completed despite missing "14 days", and q013/q014 reached 50% recall.`,
    runLink: RUN_LINK,
    link: METHODOLOGY,
    lowerIsBetter: false,
    metrics: [
      {
        label: 'All classes',
        value: 81.5,
        suffix: '%',
        width: '81.5%',
        lead: true,
        note: '22 of 27 queries',
      },
      {
        label: 'Conflicting',
        value: 100,
        suffix: '%',
        width: '100%',
        note: '3 of 3 queries',
      },
      {
        label: 'Missing evidence',
        value: 100,
        suffix: '%',
        width: '100%',
        note: '2 of 2 queries',
      },
      {
        label: 'Factual',
        value: 85.7,
        suffix: '%',
        width: '85.7%',
        note: '12 of 14 queries',
      },
      {
        label: 'Temporal',
        value: 66.7,
        suffix: '%',
        width: '66.7%',
        note: '2 of 3 queries',
      },
      {
        label: 'Adversarial',
        value: 60,
        suffix: '%',
        width: '60%',
        note: '3 of 5 queries',
      },
    ],
  },
}
