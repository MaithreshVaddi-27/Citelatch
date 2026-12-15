"""Evidence and completion checks shared by the fixture and scoped runners."""

import json
import random
import sys
from collections import Counter
from pathlib import Path
from tempfile import NamedTemporaryFile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/eval"))
from freeze_manifest import build_manifest, generator_files, mlx_snapshot, sha256_file  # noqa: E402


def sample_indices(size, n, seed):
    if not 0 < n <= size:
        raise ValueError(f"Cannot sample {n} of {size}")
    return sorted(random.Random(seed).sample(range(size), n))  # noqa: S311 - reproducible draw


def make_manifest(arm, env, ids, inputs, seed, model, weights=None, *, verifier=None):
    if not ids or len(set(ids)) != len(ids) or None in ids:
        raise ValueError("Expected a non-empty list of unique item IDs")
    freeze = build_manifest(seed=seed, generator_weights=weights or mlx_snapshot(model))
    if not all(f["present"] for f in freeze["prompts"] + freeze["onnx_weights"]):
        raise ValueError("Missing prompt or ONNX artifact")
    if verifier:
        if verifier == model:
            raise ValueError("Expected a distinct MLX verifier")
        revision = mlx_snapshot(verifier)
        files = generator_files(revision)
        generator_hashes = {f["sha256"] for f in freeze["generator_weights"]}
        if any(
            f["path"].endswith(".safetensors") and f["sha256"] in generator_hashes for f in files
        ):
            raise ValueError("MLX verifier shares weights with the generator")
        freeze["verifier"] = {"model": verifier, "revision": revision.name, "files": files}
    return {
        "arm": arm,
        "env": env,
        "model": model,
        "freeze": freeze,
        "inputs": {p.name: sha256_file(p) for p in inputs},
        "expected_ids": ids,
        "expected_n": len(ids),
        "actual_n": 0,
        "complete": False,
    }


def write_manifest(path, manifest):
    # A killed writer must leave the preceding checkpoint readable.
    with NamedTemporaryFile("w", dir=path.parent, delete=False, encoding="utf-8") as tmp:
        json.dump(manifest, tmp, indent=2, allow_nan=False)
    Path(tmp.name).replace(path)


def progress(manifest, rows, key):
    expected = manifest["expected_ids"]
    if (
        len(expected) != manifest["expected_n"]
        or len(set(expected)) != len(expected)
        or not expected
    ):
        raise ValueError("Invalid expected sample")
    ids = [r[key] for r in rows]
    if len(ids) != len(set(ids)) or not set(ids).issubset(expected):
        raise ValueError("Duplicate or unexpected item IDs")
    counts = Counter(r.get("status", "error") for r in rows)
    valid = all(
        r.get("status") in ("completed", "abstained")
        and not any(
            r.get(k)
            for k in ("error", "detail_error", "timed_out", "submission_error", "observation_error")
        )
        for r in rows
    )
    manifest.update(
        actual_n=len(rows),
        status_counts=dict(counts),
        complete=valid and len(ids) == len(expected),
        missing_ids=sorted(set(expected) - set(ids)),
    )
    return valid


def check_snapshot(manifest, snapshot):
    if (
        not snapshot
        or snapshot.get("llm_model") != manifest["model"]
        or snapshot.get("llm_provider") != "mlx"
    ):
        raise ValueError("Missing or mismatched generator snapshot")
    verifier = manifest["freeze"].get("verifier")
    if verifier and (
        snapshot.get("verification_provider") != "mlx"
        or snapshot.get("verification_model") != verifier["model"]
        or verifier["model"] == manifest["model"]
    ):
        raise ValueError("Missing or mismatched MLX verifier snapshot")
    version = manifest["freeze"]["configs"].get("summary", {}).get("config_version")
    if version is not None and str(snapshot.get("config_version")) != str(version):
        raise ValueError("Server config version mismatch")
    if manifest["env"] and snapshot.get("temporal_filter_enabled") != (
        manifest["env"].get("TEMPORAL_FILTER_ENABLED", "1") == "1"
    ):
        raise ValueError("Server arm mismatch: temporal filter")
    if manifest.setdefault("server_snapshot", snapshot) != snapshot:
        raise ValueError("Server configuration changed during run")
    fields = {"RECOVERY_MAX_ATTEMPTS": "max_recovery_attempts"}
    for name, value in manifest["env"].items():
        # Historical snapshots predate both the provider policy and fused switch.
        if name == "FUSED_DECOMPOSE_VERIFY" and "fused_decompose_verify" not in snapshot:
            continue
        field = fields.get(name, name.lower())
        if snapshot.get(field) != int(value):
            raise ValueError(f"Server arm mismatch: {name}")


def run_scoped(path, manifest, key, run_item):
    """Resume only matching, intact checkpoints. Leave failed runs for inspection."""
    path.parent.mkdir(parents=True, exist_ok=True)
    sidecar = path.with_suffix(".manifest.json")
    rows = []
    if path.exists() or sidecar.exists():
        if not (path.is_file() and sidecar.is_file()):
            raise ValueError("Unpaired records/manifest. Use a fresh output path.")
        previous = json.loads(sidecar.read_text())
        for field in ("arm", "env", "inputs", "expected_ids", "model"):
            if previous[field] != manifest[field]:
                raise ValueError(f"Resume mismatch: {field}")
        for field in (
            "git",
            "environment",
            "qdrant_schema",
            "seed",
            "configs",
            "prompts",
            "onnx_weights",
            "generator_weights",
            "generator_revision",
            "verifier",
            "harness",
        ):
            if previous["freeze"].get(field) != manifest["freeze"].get(field):
                raise ValueError(f"Resume mismatch: {field}")
        if previous["records_sha256"] != sha256_file(path):
            raise ValueError("Record digest mismatch")
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        if not progress(previous, rows, key) or any(r["arm"] != previous["arm"] for r in rows):
            raise ValueError("Cannot resume a failed or mixed arm")
        manifest = previous
    else:
        path.touch(exist_ok=False)
        manifest["records_sha256"] = sha256_file(path)
        write_manifest(sidecar, manifest)

    done = {row[key] for row in rows}
    with path.open("a", encoding="utf-8") as out:
        for item_id in manifest["expected_ids"]:
            if item_id in done:
                continue
            row = run_item(item_id)
            if row[key] != item_id:
                raise ValueError("Item identity mismatch")
            row["arm"] = manifest["arm"]
            if row.get("status") in ("completed", "abstained"):
                try:
                    check_snapshot(manifest, row.get("config_snapshot"))
                except ValueError as exc:
                    row["error"] = str(exc)
            out.write(json.dumps(row, allow_nan=False) + "\n")
            out.flush()
            rows.append(row)
            valid = progress(manifest, rows, key)
            manifest["records_sha256"] = sha256_file(path)
            write_manifest(sidecar, manifest)
            print(f"[{item_id}] arm={manifest['arm']} status={row.get('status')}", flush=True)
            if not valid:
                print(row.get("error") or "Missing or failed analysis detail", file=sys.stderr)
                return 2
    return 0 if manifest["complete"] else 2


def read_arms(specs, key, dataset=None):
    """Validate all arms before invoking any scorer."""
    arms = {}
    reference = None
    verifiers = []
    for spec in specs:
        arm, _, filename = spec.partition("=")
        path = Path(filename)
        stamp = json.loads(path.with_suffix(".manifest.json").read_text())
        if arm in arms or stamp["arm"] != arm or not stamp["complete"]:
            raise ValueError(f"Invalid or incomplete arm: {arm}")
        if sha256_file(path) != stamp["records_sha256"]:
            raise ValueError("Record digest mismatch")
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        if (
            stamp["actual_n"] != len(rows)
            or not progress(stamp, rows, key)
            or not stamp["complete"]
            or any(r["arm"] != arm for r in rows)
        ):
            raise ValueError("Incomplete or mixed arm")
        for row in rows:
            check_snapshot(stamp, row.get("config_snapshot"))
        if dataset and stamp["inputs"].get(dataset.name) != sha256_file(dataset):
            raise ValueError("Scoring dataset differs from generation")
        freeze = stamp["freeze"]
        if stamp["env"].get("VERIFICATION_ENABLED") == "1":
            verifiers.append(freeze.get("verifier"))
            if verifiers[-1] != verifiers[0]:
                raise ValueError("Verified arms use different verifier freezes")
        identity = (
            stamp["inputs"],
            stamp["expected_ids"],
            stamp["model"],
            freeze.get("environment"),
            {k: v for k, v in stamp["server_snapshot"].items() if k.startswith("onnx_")},
            freeze["git"]["commit"],
            freeze.get("harness"),
            freeze.get("generator_revision"),
            {row[key]: (row.get("kb_id"), row.get("document_sha256")) for row in rows},
            freeze["seed"],
            freeze["configs"],
            freeze["prompts"],
            freeze["generator_weights"],
            freeze["onnx_weights"],
        )
        if reference is not None and identity != reference:
            raise ValueError("Arms do not share a frozen sample and model configuration")
        reference = identity
        arms[arm] = rows
    full = arms.keys() & {"T-Full", "T-Full-local"}
    if "B2" not in arms or len(full) != 1:
        raise ValueError("Expected B2 and exactly one T-Full or T-Full-local arm")
    return arms, full.pop()
