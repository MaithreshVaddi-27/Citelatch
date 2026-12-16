"""R04 D1. Emit the summary and ordered source bootstrap draws as JSON."""

import hashlib
import json
from pathlib import Path

import numpy as np

data = Path(__file__).resolve().parents[1] / "ragtruth"
raw = (data / "ragtruth-test-predictions.jsonl").read_bytes()
if (
    hashlib.sha256(raw).hexdigest()
    != "2b4c1bf5625c03b82d1ac2a8742c6b99571987d2aae2c33a2ec4e062468af85d"
):
    raise ValueError("Unexpected prediction file")
rows = [json.loads(line) for line in raw.splitlines()]
sources, group = np.unique([row["source_id"] for row in rows], return_inverse=True)
scores = np.array([row["emb"] for row in rows])
positive = np.array([bool(row["label_types"]) for row in rows])
assert np.isfinite(scores).all()
assert (len(rows), positive.sum(), len({r["id"] for r in rows}), len(sources)) == (
    19999,
    1681,
    2700,
    450,
)

# Count lower-scoring negatives and give half credit to equal scores.
neg = np.flatnonzero(~positive)
neg = neg[np.argsort(scores[neg])]
left = np.searchsorted(scores[neg], scores[positive], side="left")
right = np.searchsorted(scores[neg], scores[positive], side="right")
pos_group, neg_group = group[positive], group[neg]


def auc(weights):
    pos = weights[pos_group]
    cumulative = np.r_[0, weights[neg_group].cumsum()]
    pairs = int(pos.sum()) * int(cumulative[-1])
    if not pairs:
        raise ValueError("Single-class draw")
    return int(pos @ (cumulative[left] + cumulative[right])) / (2 * pairs)


n = len(sources)
point = auc(np.ones(n, dtype=np.int64))
reference = json.loads((data / "ragtruth-detection.json").read_bytes())
assert abs(point - reference["methods"]["EMB"]["auroc"]) < 1e-12
rng = np.random.Generator(np.random.PCG64(42))
draws = [auc(np.bincount(rng.integers(n, size=n), minlength=n)) for _ in range(10000)]
print(
    json.dumps(
        {
            "auroc": point,
            "ci95": np.quantile(draws, [0.025, 0.975], method="linear").tolist(),
            "bootstrap_sd": float(np.std(draws, ddof=1)),
            "draws": draws,
        },
        indent=2,
    )
)
