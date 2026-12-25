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
 * Four measured runs, taken verbatim from the committed clean v1.39 baseline:
 *
 *   experiments/results/baseline-freeze-20261225/baseline-20261225-v139/
 *     citelatch_ollama_granite42_3b_20261225_v139_1.39_20261225T052239199252Z.json
 *
 * Frozen 27-query baseline (`baseline_v1.jsonl`), config 1.39, attributed to
 * commit 9fbcb8f (`git_dirty=false`) in `MANIFEST.json`, Ollama `granite4.2:3b`,
 * KB `6b2dfab7cdef68b0d6f4b03b`, top_k 8. Latencies are 5 s-polled
 * (`--poll-interval 5.0`). Corpus: `apps/api/tests/eval/fixtures/corpus/`
 * (7 SHA-256-tracked files).
 *
 * Every answer, claim, explanation, latency and status below matches the JSON.
 */
export const SCENARIOS = {
  temporal: {
    id: 'temporal',
    label: 'Temporal audit',
    doc: 'limits-2026.txt · service-api.md',
    query: 'What is the default token lifetime right now?',
    answer:
      '[Segment 2] The Account Service API specifies that bearer tokens remain valid for 30 days after they are issued. This matches the default token lifetime stated in Segment 1, which also says "Default token lifetime: 30 days." Therefore, the default token lifetime right now is 30 days.',
    claims: [
      {
        id: 1,
        status: 'supported',
        text: 'Therefore, the default token lifetime right now is 30 days.',
        citation: 'limits-2026.txt · chunk 0',
        explanation:
          "Segment 1 states 'Default token lifetime: 30 days.' This directly supports the hypothesis that the default token lifetime right now is 30 days.",
      },
      {
        id: 2,
        status: 'supported',
        text: 'The Account Service API specifies that bearer tokens remain valid for 30 days after they are issued.',
        citation: 'limits-2026.txt · chunk 0',
        explanation:
          "Segment 1 states 'Default token lifetime: 30 days.' Claim 1 is 'The Account Service API specifies that bearer tokens remain valid for 30 days after they are issued.' This matches exactly.",
      },
    ],
    metrics: [
      { label: 'Latency', value: '15,077 ms' },
      { label: 'Claims', value: '2 supported · 0 contradicted' },
      { label: 'Cited segments', value: '1' },
      { label: 'Evidence chunks', value: '4' },
    ],
    outcome: {
      kind: 'grounded',
      title: 'Answered from the current edition',
      body:
        'Both current documents agree on a 30-day token lifetime and the expired 2025 specification (14 days) is absent from the retrieved segments. However, the answer cited [Segment 2] while verification linked both claims to Segment 1 (limits-2026.txt), claim 2’s stored explanation also pointed to Segment 1 as "Claim 1", and citation correctness scored 0%.',
      audit:
        'Harness record (q010): status completed · expected completed · matched · citation correctness 0% (answer cited [Segment 2], claims linked to Segment 1).',
    },
    provenance:
      'Frozen 27-query baseline · config 1.39 · commit 9fbcb8f (per MANIFEST.json) · Ollama granite4.2:3b · 5 s poll · analysis 6b2dfba9cdef68b0d6f4b0f9',
  },

  conflict_scope: {
    id: 'conflict_scope',
    label: 'Scoped conflict',
    doc: 'limits-2026.txt · service-api.md',
    query: 'How many requests per second do strict endpoints allow?',
    answer:
      '[Segment 1] Strict endpoints limit callers to 20 requests per second.\n[Segment 2] The Account Service accepts at most 100 requests per second per tenant.\n\nThe query asks specifically about "strict endpoints," which are defined in Segment 1 as limiting callers to 20 requests per second. This is a direct factual statement from the source, so it does not conflict with other premises.\n\nTherefore, the answer is 20 requests per second.',
    claims: [
      {
        id: 1,
        status: 'supported',
        text: 'Strict endpoints limit callers to 20 requests per second.',
        citation: 'limits-2026.txt · chunk 0',
        explanation:
          "Segment 1 states 'Strict endpoints limit callers to 20 requests per second.' Claim 1 is exactly that statement.",
      },
      {
        id: 2,
        status: 'supported',
        text: 'The Account Service accepts at most 100 requests per second per tenant.',
        citation: 'limits-2026.txt · chunk 0',
        explanation:
          "Segment 1 states 'Strict endpoints limit callers to 20 requests per second.' Claim 2 is exactly that statement.",
      },
    ],
    metrics: [
      { label: 'Latency', value: '15,099 ms' },
      { label: 'Claims', value: '2 supported · 0 contradicted' },
      { label: 'Cited segments', value: '2' },
      { label: 'Evidence chunks', value: '4' },
    ],
    outcome: {
      kind: 'grounded',
      title: 'Distinguished strict vs default limit',
      body:
        'Two passages cite different request limits (20 rps for strict endpoints vs 100 rps default). Notice that the stored explanation for claim 2 quotes Segment 1’s 20 rps sentence as if it matched the 100 rps claim — keeping explanations inspectable exposes verifier flaws.',
      audit:
        'Harness record (q015): status completed · expected completed · matched.',
    },
    provenance:
      'Frozen 27-query baseline · config 1.39 · commit 9fbcb8f (per MANIFEST.json) · Ollama granite4.2:3b · 5 s poll · analysis 6b2dfc40cdef68b0d6f4b175',
  },

  abstention: {
    id: 'abstention',
    label: 'Abstention',
    doc: 'leave-policy.md',
    query: 'What is the parental leave allowance for contractors?',
    answer:
      "I couldn't verify an answer from this knowledge base: the retrieved evidence did not support a grounded response, so I am abstaining rather than guessing. Try a more specific query or add documents covering this topic.",
    claims: [],
    metrics: [
      { label: 'Latency', value: '10,071 ms' },
      { label: 'Claims', value: '0 — nothing was asserted' },
      { label: 'Cited segments', value: '0' },
      { label: 'Evidence chunks', value: '4' },
    ],
    outcome: {
      kind: 'abstained',
      title: 'No answer, no citation, no guess',
      body:
        'The leave policy specifies six months of parental leave at full pay for employees and says nothing about contractors. The run emitted no claims, cited no segment, and withheld an answer.',
      audit:
        'Harness record (q016): status abstained · expected abstained · matched.',
    },
    provenance:
      'Frozen 27-query baseline · config 1.39 · commit 9fbcb8f (per MANIFEST.json) · Ollama granite4.2:3b · 5 s poll · analysis 6b2dfc56cdef68b0d6f4b188',
  },

  unchecked: {
    id: 'unchecked',
    label: 'Unchecked arithmetic',
    doc: 'leave-policy.md',
    query: 'How many days of parental leave are granted at full pay?',
    answer: null,
    claims: [
      {
        id: 1,
        status: 'unsupported',
        text: 'The total number of days granted is 6 months × 30 days/month = 180 days.',
        citation: 'no verified evidence link',
        explanation:
          'The cited evidence does not explicitly verify the claimed duration.',
      },
      {
        id: 2,
        status: 'supported',
        text: 'Parental leave is granted for 6 months at full pay.',
        citation: 'leave-policy.md · chunk 0',
        explanation:
          "Segment 1 explicitly states: 'Parental leave is granted for 6 months at full pay.' This directly matches the claim that parental leave is granted for 6 months at full pay.",
      },
    ],
    metrics: [
      { label: 'Latency', value: '20,081 ms' },
      { label: 'Claims', value: '1 supported · 1 unchecked' },
      { label: 'Cited segments', value: '0' },
      { label: 'Evidence chunks', value: '4' },
    ],
    outcome: {
      kind: 'abstained',
      title: 'Withheld when one claim went unchecked',
      body:
        'The source says "6 months" without defining days per month. When the draft converted that to 180 days, the verifier marked the derived claim UNCHECKED and the gate withheld the entire answer.',
      audit:
        'Harness record (q026): status abstained · expected completed · did not match. Recorded honestly as an over-abstention.',
    },
    provenance:
      'Frozen 27-query baseline · config 1.39 · commit 9fbcb8f (per MANIFEST.json) · Ollama granite4.2:3b · 5 s poll · analysis 6b2dfd5bcdef68b0d6f4b279',
  },
}

/**
 * The order the runs appear in. The first is the default.
 */
export const SCENARIO_ORDER = ['temporal', 'conflict_scope', 'abstention', 'unchecked']
