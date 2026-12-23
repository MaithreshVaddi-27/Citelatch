# P04 · E2 local feasibility results · EVAL addendum draft

**2026-12-13 · Collection complete. Both coverage criteria failed.** T-Full-local delivered answers to 83 of 120 ASQA questions. B2 delivered 117. The 34-question difference equals 28.3 percentage points. Under the [approved protocol](p04-e2-preparation.md) and D-015, this pilot supports a feasibility report only.

## Observations

All 480 assignments reached a recorded terminal outcome. An answer counts as delivered when the API status is `completed`. An abstention remains in the denominator, including when the API gives a failure diagnosis. The intervals describe each arm's delivery proportion, independently of answer quality.

| Arm | Delivered | Abstained | Delivery | Wilson 95% interval | Evidence |
|---|---:|---:|---:|---:|---|
| B1 | 112 | 8 | 93.3% | 87.4–96.6% | [Manifest](../../../experiments/results/e2-local-p04-ec7311a/B1-records.manifest.json) |
| B2 | 117 | 3 | 97.5% | 92.9–99.1% | [Manifest](../../../experiments/results/e2-local-p04-ec7311a/B2-records.manifest.json) |
| B3 | 51 | 69 | 42.5% | 34.0–51.4% | [Manifest](../../../experiments/results/e2-local-p04-ec7311a/B3-records.manifest.json) |
| T-Full-local | 83 | 37 | 69.2% | 60.4–76.7% | [Manifest](../../../experiments/results/e2-local-p04-ec7311a/T-Full-local-records.manifest.json) |

[Paired coverage](../../../experiments/results/e2-local-p04-ec7311a/coverage.json) shows 83 answered by both, 34 by B2 alone, zero by T-Full-local alone and three by neither. Joint delivery missed the minimum of 96 by 13 questions. T-Full-local could lose at most six answers relative to B2. It lost 34.

For the 34 questions answered only by B2, the T-Full-local API attributed 24 abstentions to low evidence coverage, five to evidence conflict, four to verification being unavailable and one to verification failure. All three shared abstentions had a degenerate generation diagnosis. These are system labels. They cannot establish that a withheld answer was wrong or that the retrieved evidence conflicted. The non-study fixture also showed a verbatim claim receiving a neutral verdict. Review the 24 low-coverage cases and five verification availability or failure cases before another sweep. Preserve the current thresholds and evidence.

## Scope and checks

- Local MLX on the 8 GiB host. One Llama-3.2-3B-Instruct-4bit generator at temperature zero. B3 and T-Full-local used that model for two-step verification. B1 and B2 disabled verification. Recovery was available only in T-Full-local. Differences across multiple settings preclude a single-factor explanation.
- The [preflight](../../../experiments/results/e2-local-p04-ec7311a/preflight.json) specifies the seed-42 ASQA draw, source and merged-document hashes, tier limits and model revision. Each arm used the same 120 indexed KBs in the same order. The run used sequential execution and shared cached resources. It provides no controlled performance comparison.
- The [run directory](../../../experiments/results/e2-local-p04-ec7311a) preserves the raw JSONL files alongside the four manifests. The four separate fixture files and historical 5/5/21 fragments contributed zero study rows. The development tree was dirty. Keep the artifacts local. A clean release freeze and separate verifier remain open.
- B2 delivered a single tied confidence level. Its verification-disabled path assigns a fixed score. A matched confidence ranking is unavailable. The failed coverage rule also precludes quality comparisons here. No STR-EM, cosine, bootstrap or Holm result is claimed. Official ALCE and human factuality remain unevaluated.

## Recheck the pairing

From the repository root, the following read-only check reproduces the decision from the raw outcomes. It uses the repository's manifest validation before joining on the frozen sample IDs.

```sh
PYTHONPATH=experiments/scripts apps/api/.venv/bin/python - <<'PY'
import json
from collections import Counter
from pathlib import Path
from arm_manifest import read_arms

p = Path("experiments/results/e2-local-p04-ec7311a")
plan = json.loads((p / "preflight.json").read_bytes())
specs = [f"{a}={p}/{a}-records.jsonl" for a in plan["planned_arms"]]
arms, full = read_arms(specs, "sample_idx", Path(plan["source"]))
flags = {}
for name, rows in arms.items():
    assert len(rows) == len(plan["sample"]) == 120
    for row, item in zip(rows, plan["sample"], strict=True):
        assert all(row[k] == v for k, v in item.items())
    flags[name] = {r["sample_id"]: r["status"] == "completed" for r in rows}
    assert len(flags[name]) == 120
    print(name, sum(flags[name].values()))
b, t = flags["B2"], flags[full]
pairs = Counter((b[i], t[i]) for i in b)
assert pairs == {(True, True): 83, (True, False): 34, (False, False): 3}
print("Eligible", pairs[True, True] >= 96 and sum(b.values()) - sum(t.values()) <= 6)
PY
```
