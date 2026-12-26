# Paired Blinded Human Evaluation Protocol (Draft for Q7)

**Status:** Superseded in detail by the full execution protocol in [docs/audit-2026-12-25/07-q7-human-eval-protocol.md](../audit-2026-12-25/07-q7-human-eval-protocol.md) (`q7.v1` JSONL schema + tooling). **Zero human labels have been collected yet.**

This replaces the single-slot historical annotation kit (`docs/research-readiness/ANNOTATION_KIT.md`), which could not fairly compare paired configurations (`B2` vs `T-Full` or retry cap `0` vs `2`).

## 1. Design

- **Blinding & randomization:** For every assigned question, show **Response A** and **Response B** side by side with configuration names, retry counts, latency, and system verdicts removed. Randomize which configuration maps to A vs B independently per question (record the mapping key separately from annotator sheets, generated with a fixed seed).
- **Retain abstentions:** Never drop withheld responses. Show an explicit `"No answer delivered (system withheld)"` placeholder in that slot alongside the question and retrieved source passages.
- **Passages shown:** Supply the exact source passages available to both systems (plus document version/date metadata when relevant, e.g., 2025 vs 2026 editions).

## 2. Per-Slot Rubric (Rate Slot A and Slot B Independently)

| Dimension | Values | Definition |
|---|---|---|
| **Evidence adequacy** | `SUFFICIENT` / `INSUFFICIENT` / `CONFLICTING` | Based only on the supplied passages, can the question be answered? |
| **Delivery appropriateness** | `APPROPRIATE` / `INAPPROPRIATE` | Answered when evidence is sufficient, or withheld when insufficient; otherwise inappropriate. |
| **Claim support** (delivered only) | `SUPPORTED` / `PARTIAL` / `UNSUPPORTED` / `CONTRADICTED` | Do the supplied passages support every factual claim in the response? |
| **Conflict handling** (when conflicting) | `MENTIONS_BOTH` / `ONE_SIDE_ONLY` / `SELF_CONTRADICTORY` / `NOT_APPLICABLE` | Distinguishes fair coverage of both accounts from cherry-picking or asserting both yes and no. |
| **Citation accuracy** (when cited) | `ACCURATE` / `MISATTRIBUTED` / `NO_CITATIONS` | Does each cited passage actually support the attached claim? |

## 3. Sample, Annotators & Agreement

- **Annotators:** At least **2 independent annotators** per item (blinded to each other and to system identity), plus a **3rd adjudicator** for disagreements.
- **Agreement:** Report raw percent agreement and **Cohen's κ** (for 2 raters) or **Krippendorff's α** per dimension before adjudication.
- **Paired endpoint:** Compare configurations across all assigned questions using paired counts (both appropriate, A-only, B-only, neither) with exact McNemar tests and Holm correction across primary contrasts.
- **Pilot calibration:** Run a 15-item calibration round first, refine ambiguous definitions in writing, freeze the codebook, and keep calibration items separate from the scored test set.

## 4. Before Recruiting

1. Confirm target journal (`Q1`) and any required ethics/IRB or consent documentation.
2. Freeze the evaluation commit (`dirty: false`), model weights, decoding settings, prompts, and input hashes.
3. Verify dataset licensing allows sharing passages with annotators.
4. Record approval in `docs/agent-handoff/decision-log.md` as `D-032+`.
