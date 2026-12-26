#!/usr/bin/env python3
"""Score locked Q7 (`q7.v1`) paired blinded human annotations reproducibly.

Replaces the legacy CSV `score_annotations.py` (kept intact for history), which
approximated per-system precision from Slot A only and lacked Krippendorff's
alpha, exact McNemar, Holm-Bonferroni, Wilson CIs, and paired bootstrap CIs.

Computes:
  1. Pre-adjudication inter-rater reliability (R1 vs R2):
     - Nominal: raw agreement, Cohen's kappa, PABAK, bootstrap 95% CI
     - Ordinal (`claim_support`): quadratic-weighted kappa + Krippendorff's alpha
  2. Post-adjudication, de-blinded paired outcomes (ALL assigned items retained):
     - Overlap counts (`both`, `arm_a_only`, `arm_b_only`, `neither`)
     - H1: `delivery_appropriateness` 2x2, exact McNemar, Cohen's h, paired bootstrap CI
     - H2: ordinal `claim_support` delta on jointly delivered subset (+ dropped n)
     - H3: abstention audit (justified refusal vs over-abstention) with Wilson 95% CI
     - H4: `conflict_handling == MENTIONS_BOTH` exact McNemar on CONFLICTING items
     - H5: automated verifier vs human `delivery_appropriateness` confusion matrix (when present)
     - Holm-Bonferroni step-down across primary contrasts (H1, H4)
"""

from __future__ import annotations

import argparse
import json
import math
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np

CLAIM_SUPPORT_ORDER = {
    "CONTRADICTED": 0,
    "UNSUPPORTED": 1,
    "PARTIAL": 2,
    "SUPPORTED": 3,
}
DEFAULT_SEED = 42
DEFAULT_RESAMPLES = 10_000


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [
        json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()
    ]


def wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> list[float] | None:
    if n == 0:
        return None
    p = k / n
    denom = 1 + (z * z) / n
    center = (p + (z * z) / (2 * n)) / denom
    half = z * math.sqrt((p * (1 - p) + (z * z) / (4 * n)) / n) / denom
    return [round(max(0.0, center - half), 4), round(min(1.0, center + half), 4)]


def exact_mcnemar(a_only: int, b_only: int) -> float:
    """Two-sided exact binomial McNemar p-value on discordant counts."""
    n = a_only + b_only
    if n == 0:
        return 1.0
    k = min(a_only, b_only)
    tail = sum(math.comb(n, i) for i in range(k + 1)) * (0.5**n)
    return min(1.0, 2.0 * tail)


def cohens_h(p1: float, p2: float) -> float:
    p1 = min(1.0, max(0.0, p1))
    p2 = min(1.0, max(0.0, p2))
    return round(2.0 * (math.asin(math.sqrt(p1)) - math.asin(math.sqrt(p2))), 4)


def holm_adjust(p_values: dict[str, float]) -> dict[str, float]:
    """Holm-Bonferroni step-down adjusted p-values."""
    if not p_values:
        return {}
    m = len(p_values)
    ordered = sorted(p_values.items(), key=lambda kv: kv[1])
    adjusted: dict[str, float] = {}
    running_max = 0.0
    for idx, (name, p) in enumerate(ordered):
        cand = min(1.0, (m - idx) * p)
        running_max = max(running_max, cand)
        adjusted[name] = round(running_max, 6)
    return adjusted


def _kappa_point(pairs: list[tuple[str, str]]) -> tuple[float | None, float]:
    n = len(pairs)
    if n == 0:
        return None, 0.0
    po = sum(1 for a, b in pairs if a == b) / n
    ca = Counter(a for a, _ in pairs)
    cb = Counter(b for _, b in pairs)
    pe = sum((ca.get(k, 0) / n) * (cb.get(k, 0) / n) for k in set(ca) | set(cb))
    kappa = None if abs(1.0 - pe) < 1e-12 else (po - pe) / (1.0 - pe)
    return kappa, po


def cohens_kappa(
    pairs: list[tuple[str, str]],
    *,
    seed: int = DEFAULT_SEED,
    n_resamples: int = DEFAULT_RESAMPLES,
) -> dict[str, Any]:
    n = len(pairs)
    if n == 0:
        return {"n": 0, "agreement": None, "kappa": None, "kappa_ci95": None, "pabak": None}
    kappa, po = _kappa_point(pairs)
    rng = np.random.default_rng(seed)
    boot_vals: list[float] = []
    for _ in range(n_resamples):
        idxs = rng.integers(0, n, size=n)
        bk, _ = _kappa_point([pairs[int(i)] for i in idxs])
        if bk is not None:
            boot_vals.append(bk)
    ci95 = (
        [
            round(float(np.quantile(boot_vals, 0.025)), 4),
            round(float(np.quantile(boot_vals, 0.975)), 4),
        ]
        if boot_vals
        else None
    )
    k_cats = max(2, len({a for a, _ in pairs} | {b for _, b in pairs}))
    pabak = (k_cats * po - 1.0) / (k_cats - 1.0) if k_cats > 1 else None
    return {
        "n": n,
        "agreement": round(po, 4),
        "kappa": round(kappa, 4) if kappa is not None else None,
        "kappa_ci95": ci95,
        "pabak": round(pabak, 4) if pabak is not None else None,
    }


def quadratic_weighted_kappa(pairs: list[tuple[int, int]], k: int = 4) -> float | None:
    n = len(pairs)
    if n == 0:
        return None
    denom_sq = float((k - 1) ** 2)
    observed = sum(((a - b) ** 2) / denom_sq for a, b in pairs) / n
    ca = Counter(a for a, _ in pairs)
    cb = Counter(b for _, b in pairs)
    expected = sum(
        (ca[i] / n) * (cb[j] / n) * (((i - j) ** 2) / denom_sq) for i in range(k) for j in range(k)
    )
    if abs(expected) < 1e-12:
        return None
    return round(1.0 - (observed / expected), 4)


def krippendorff_alpha_ordinal(pairs: list[tuple[int, int]]) -> float | None:
    """Krippendorff's alpha (ordinal metric) for complete two-rater pairs."""
    n = len(pairs)
    if n == 0:
        return None
    all_vals = [v for p in pairs for v in p]
    cats = sorted(set(all_vals))
    if len(cats) <= 1:
        return None
    counts = Counter(all_vals)
    total = len(all_vals)

    def d_ord_sq(c1: int, c2: int) -> float:
        if c1 == c2:
            return 0.0
        lo, hi = (c1, c2) if c1 < c2 else (c2, c1)
        mid = sum(counts[c] for c in cats if lo < c < hi)
        s = mid + (counts[lo] + counts[hi]) / 2.0
        return s * s

    d_o = sum(d_ord_sq(a, b) for a, b in pairs) / n
    d_e = sum(
        counts[c1] * counts[c2] * d_ord_sq(c1, c2) for c1 in cats for c2 in cats if c1 != c2
    ) / (total * (total - 1))
    if abs(d_e) < 1e-12:
        return None
    return round(1.0 - (d_o / d_e), 4)


def paired_bootstrap_mean_ci(
    diffs: list[float],
    *,
    seed: int = DEFAULT_SEED,
    n_resamples: int = DEFAULT_RESAMPLES,
) -> tuple[float | None, list[float] | None]:
    if not diffs:
        return None, None
    arr = np.asarray(diffs, dtype=float)
    mean_val = float(arr.mean())
    rng = np.random.default_rng(seed)
    idxs = rng.integers(0, len(arr), size=(n_resamples, len(arr)))
    means = arr[idxs].mean(axis=1)
    return round(mean_val, 4), [
        round(float(np.quantile(means, 0.025)), 4),
        round(float(np.quantile(means, 0.975)), 4),
    ]


def score_q7(
    r1_rows: list[dict[str, Any]],
    r2_rows: list[dict[str, Any]],
    adjudicated_rows: list[dict[str, Any]],
    key_rows: list[dict[str, Any]],
    *,
    arm_baseline: str,
    arm_treatment: str,
    seed: int = DEFAULT_SEED,
    n_resamples: int = DEFAULT_RESAMPLES,
) -> dict[str, Any]:
    """Compute pre-adjudication IRR and post-adjudication paired endpoints."""

    def _index_unique(rows: list[dict[str, Any]], label: str) -> dict[str, dict[str, Any]]:
        out: dict[str, dict[str, Any]] = {}
        for row in rows:
            iid = str(row["item_id"])
            if iid in out:
                raise ValueError(f"Duplicate item_id '{iid}' in {label}.")
            out[iid] = row
        return out

    r1 = _index_unique(r1_rows, "r1")
    r2 = _index_unique(r2_rows, "r2")
    if set(r1) != set(r2):
        missing_r1 = len(set(r2) - set(r1))
        missing_r2 = len(set(r1) - set(r2))
        raise ValueError(
            f"Unpaired rater inputs: {missing_r1} missing from r1, {missing_r2} missing from r2."
        )
    shared_rater_ids = sorted(r1)

    # 1. Pre-adjudication IRR
    irr: dict[str, Any] = {}
    ev_pairs = [(r1[i]["evidence_adequacy"], r2[i]["evidence_adequacy"]) for i in shared_rater_ids]
    irr["evidence_adequacy"] = cohens_kappa(ev_pairs, seed=seed, n_resamples=n_resamples)

    for dim in ("delivery_appropriateness", "citation_accuracy", "conflict_handling"):
        pairs: list[tuple[str, str]] = []
        for i in shared_rater_ids:
            for slot in ("slot_a", "slot_b"):
                va = r1[i][slot].get(dim)
                vb = r2[i][slot].get(dim)
                if va and vb and not va.startswith("NA") and not vb.startswith("NA"):
                    pairs.append((str(va), str(vb)))
        irr[dim] = cohens_kappa(pairs, seed=seed, n_resamples=n_resamples)

    ord_pairs: list[tuple[int, int]] = []
    for i in shared_rater_ids:
        for slot in ("slot_a", "slot_b"):
            va = r1[i][slot].get("claim_support")
            vb = r2[i][slot].get("claim_support")
            if va in CLAIM_SUPPORT_ORDER and vb in CLAIM_SUPPORT_ORDER:
                ord_pairs.append((CLAIM_SUPPORT_ORDER[va], CLAIM_SUPPORT_ORDER[vb]))
    irr["claim_support_ordinal"] = {
        "n": len(ord_pairs),
        "quadratic_weighted_kappa": quadratic_weighted_kappa(ord_pairs),
        "krippendorff_alpha_ordinal": krippendorff_alpha_ordinal(ord_pairs),
    }

    # 2. De-blinded adjudicated outcomes (Slot A/B resolved independently!)
    key = _index_unique(key_rows, "deblinding_key")
    _ = _index_unique(adjudicated_rows, "adjudicated")
    both_del = treat_only_del = base_only_del = neither_del = 0
    h1_both = h1_treat_only = h1_base_only = h1_neither = 0
    h2_diffs: list[float] = []
    h3_justified = h3_over_abst = h3_direct_justified = 0
    h4_both = h4_treat_only = h4_base_only = h4_neither = 0
    verifier_cm: Counter[tuple[str, str]] = Counter()
    n_scored = 0

    for adj in adjudicated_rows:
        item_id = str(adj["item_id"])
        k = key.get(item_id)
        if not k:
            raise ValueError(f"Missing deblinding_key entry for adjudicated item '{item_id}'.")
        n_scored += 1
        if k["slot_a_arm"] == arm_treatment and k["slot_b_arm"] == arm_baseline:
            t_slot, b_slot = adj["final_slot_a"], adj["final_slot_b"]
            t_del, b_del = bool(k["slot_a_delivered"]), bool(k["slot_b_delivered"])
            t_verdict = k.get("slot_a_automated_verdict")
        elif k["slot_b_arm"] == arm_treatment and k["slot_a_arm"] == arm_baseline:
            t_slot, b_slot = adj["final_slot_b"], adj["final_slot_a"]
            t_del, b_del = bool(k["slot_b_delivered"]), bool(k["slot_a_delivered"])
            t_verdict = k.get("slot_b_automated_verdict")
        else:
            raise ValueError(
                f"Arm mismatch in deblinding_key for '{item_id}': "
                f"got ({k['slot_a_arm']}, {k['slot_b_arm']}), "
                f"expected ({arm_baseline}, {arm_treatment})."
            )

        # Overlap counts (always reported first)
        if t_del and b_del:
            both_del += 1
        elif t_del and not b_del:
            treat_only_del += 1
        elif not t_del and b_del:
            base_only_del += 1
        else:
            neither_del += 1

        # H1: delivery appropriateness across ALL assigned items
        t_ok = t_slot.get("delivery_appropriateness") == "APPROPRIATE"
        b_ok = b_slot.get("delivery_appropriateness") == "APPROPRIATE"
        if t_ok and b_ok:
            h1_both += 1
        elif t_ok:
            h1_treat_only += 1
        elif b_ok:
            h1_base_only += 1
        else:
            h1_neither += 1

        # H2: claim support ordinal delta on jointly delivered subset
        t_cs = t_slot.get("claim_support")
        b_cs = b_slot.get("claim_support")
        if t_del and b_del and t_cs in CLAIM_SUPPORT_ORDER and b_cs in CLAIM_SUPPORT_ORDER:
            h2_diffs.append(float(CLAIM_SUPPORT_ORDER[t_cs] - CLAIM_SUPPORT_ORDER[b_cs]))

        # H3: abstention audit on baseline-only deliveries (derived rule + direct label)
        ev_adeq = adj.get("final_evidence_adequacy")
        if not t_del and b_del:
            if t_ok:
                h3_direct_justified += 1
            if ev_adeq == "INSUFFICIENT" or b_cs in ("UNSUPPORTED", "CONTRADICTED"):
                h3_justified += 1
            else:
                h3_over_abst += 1

        # H4: conflict handling on CONFLICTING items
        if ev_adeq == "CONFLICTING":
            t_mb = t_slot.get("conflict_handling") == "MENTIONS_BOTH"
            b_mb = b_slot.get("conflict_handling") == "MENTIONS_BOTH"
            if t_mb and b_mb:
                h4_both += 1
            elif t_mb:
                h4_treat_only += 1
            elif b_mb:
                h4_base_only += 1
            else:
                h4_neither += 1

        # H5: automated verifier vs human adjudicated claim_support / adequacy
        if t_verdict:
            human_label = (
                "APPROPRIATE"
                if t_slot.get("delivery_appropriateness") == "APPROPRIATE"
                else "INAPPROPRIATE"
            )
            verifier_cm[(str(t_verdict), human_label)] += 1

    h1_p = exact_mcnemar(h1_treat_only, h1_base_only)
    h4_p = exact_mcnemar(h4_treat_only, h4_base_only)
    holm_p = holm_adjust({"H1_delivery_appropriateness": h1_p, "H4_conflict_mentions_both": h4_p})
    h2_mean, h2_ci = paired_bootstrap_mean_ci(h2_diffs, seed=seed, n_resamples=n_resamples)

    p_treat_ok = (h1_both + h1_treat_only) / n_scored if n_scored else 0.0
    p_base_ok = (h1_both + h1_base_only) / n_scored if n_scored else 0.0
    h3_n = h3_justified + h3_over_abst

    return {
        "schema_version": "q7.v1",
        "arms": {"baseline": arm_baseline, "treatment": arm_treatment},
        "n_scored": n_scored,
        "pre_adjudication_irr": irr,
        "overlap": {
            "both_delivered": both_del,
            "treatment_only": treat_only_del,
            "baseline_only": base_only_del,
            "neither": neither_del,
        },
        "H1_delivery_appropriateness": {
            "both_appropriate": h1_both,
            "treatment_only": h1_treat_only,
            "baseline_only": h1_base_only,
            "neither": h1_neither,
            "treatment_rate": round(p_treat_ok, 4),
            "baseline_rate": round(p_base_ok, 4),
            "cohens_h": cohens_h(p_treat_ok, p_base_ok),
            "p_exact_mcnemar": round(h1_p, 6),
            "p_holm": holm_p.get("H1_delivery_appropriateness"),
        },
        "H2_shared_claim_support_ordinal": {
            "n_joint": len(h2_diffs),
            "dropped_baseline_only": base_only_del,
            "mean_delta_treatment_minus_baseline": h2_mean,
            "bootstrap_ci95": h2_ci,
        },
        "H3_abstention_audit_baseline_only": {
            "n": h3_n,
            "justified_refusal": h3_justified,
            "over_abstention": h3_over_abst,
            "justified_rate": round(h3_justified / h3_n, 4) if h3_n else None,
            "justified_wilson95": wilson_ci(h3_justified, h3_n),
            "adjudicator_direct_justified": h3_direct_justified,
            "adjudicator_direct_rate": round(h3_direct_justified / h3_n, 4) if h3_n else None,
        },
        "H4_conflict_mentions_both": {
            "n_conflicting": h4_both + h4_treat_only + h4_base_only + h4_neither,
            "both": h4_both,
            "treatment_only": h4_treat_only,
            "baseline_only": h4_base_only,
            "neither": h4_neither,
            "p_exact_mcnemar": round(h4_p, 6),
            "p_holm": holm_p.get("H4_conflict_mentions_both"),
        },
        "H5_verifier_confusion_matrix": {
            f"{v}__{h}": count for (v, h), count in sorted(verifier_cm.items())
        },
        "bootstrap": {"seed": seed, "resamples": n_resamples},
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Score locked Q7 (q7.v1) human annotations.")
    parser.add_argument("--r1", type=Path, required=True)
    parser.add_argument("--r2", type=Path, required=True)
    parser.add_argument("--adjudicated", type=Path, required=True)
    parser.add_argument("--key", type=Path, required=True)
    parser.add_argument("--arm-baseline", default="B2")
    parser.add_argument("--arm-treatment", default="T-Full")
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--resamples", type=int, default=DEFAULT_RESAMPLES)
    args = parser.parse_args()

    result = score_q7(
        load_jsonl(args.r1),
        load_jsonl(args.r2),
        load_jsonl(args.adjudicated),
        load_jsonl(args.key),
        arm_baseline=args.arm_baseline,
        arm_treatment=args.arm_treatment,
        seed=args.seed,
        n_resamples=args.resamples,
    )
    text = json.dumps(result, indent=2) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
