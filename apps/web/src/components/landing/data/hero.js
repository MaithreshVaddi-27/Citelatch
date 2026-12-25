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
 * The hero copy and its measurement footnote.
 */
export const HERO = {
  headline: ['Check what', 'your sources', 'support.'],
  lede:
    'Ask a question about your documents. CiteLatch checks individual claims against the passages it finds and can retry or abstain when evidence is weak.',
  note: {
    text: 'In an earlier unversioned 33-question gemma3-1b probe (no config_version/commit/timestamp), retrieval recall was 96.3% (26 of 27 answerable), answer accuracy was 37.0% (10 of 27), with 16 abstentions and 1 wrong completed answer (21 total abstentions out of 33).',
    href: 'https://github.com/MaithreshVaddi-27/Citelatch/blob/baseline-v1.39-freeze/docs/engineering/benchmark-results/eval_accuracy_gemma3_1b.json',
    linkText: 'View the probe JSON',
  },
}

/**
 * Two claims taken verbatim from the committed clean v1.39 Ollama baseline:
 * experiments/results/baseline-freeze-20261225/baseline-20261225-v139/
 *   citelatch_ollama_granite42_3b_20261225_v139_1.39_20261225T052239199252Z.json
 *
 * The document reference and SHA-256 root hash match
 * `apps/api/tests/eval/fixtures/corpus/`.
 */
export const HERO_RECORDS = [
  {
    index: 'q010 · claim 1 of 2',
    claim: 'Therefore, the default token lifetime right now is 30 days.',
    citation: 'limits-2026.txt · chunk 0',
    hash: '5fda135a24cc248e…31835c3b09',
    status: 'supported',
    metric: { label: 'config', value: '1.39' },
    conflict:
      'Claim verified as SUPPORTED against Segment 1 (limits-2026.txt), though the answer text cited [Segment 2] — q010 citation correctness scored 0%.',
    sealed: true,
  },
  {
    index: 'q026 · claim 1 of 2',
    claim: 'The total number of days granted is 6 months × 30 days/month = 180 days.',
    citation: 'leave-policy.md · unlinked',
    hash: '3b6256bb26e29da7…096511dbdd',
    status: 'unsupported',
    metric: { label: 'state', value: 'UNCHECKED' },
    conflict:
      'The source says "Parental leave is granted for 6 months at full pay." without defining days per month. The derived figure was withheld as UNCHECKED.',
    sealed: true,
  },
]
