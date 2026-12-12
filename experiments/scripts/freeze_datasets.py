#!/usr/bin/env python3
"""Freeze the local experiment datasets: SHA-256 + size per file, per-dataset summary.

Gate 2 reproducibility artifact. Datasets under experiments/data/ are gitignored
(human downloads), so this manifest is the versioned record of exactly which
bytes produced any result in experiments/results/. Regenerate deliberately after
any dataset change; never edit by hand.

Output: experiments/results/dataset-freeze-manifest.json
"""
import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

# Provenance/licence as recorded in experiments/README.md (2026-12-09 survey).
# "unverified" = mirror/API licence fields were empty or unaudited.
PROVENANCE = {
    "ragtruth": {"source": "RAGTruth official release", "licence": "MIT (verified at source)"},
    "halueval": {"source": "HaluEval official release", "licence": "MIT (verified at source)"},
    "alce": {"source": "ALCE data tar (Stanford)", "licence": "MIT (verified at source)"},
    "rgb": {
        "source": "RGB benchmark (AAAI 2024)",
        "licence": "Other/NOASSERTION via API (prior survey: CC BY-NC-SA 4.0, unverified)",
    },
    "ragbench": {
        "source": "RAGBench via datasets-server API (sampled rows)",
        "licence": "empty via API (unverified)",
    },
    "timeqa": {
        "source": "HF mirror hugosousa/TimeQA (unaudited)",
        "licence": "unverified",
    },
    "hotpotqa-mrqa": {
        "source": "lucadiliello/hotpotqa validation parquet via HF (MRQA-2019 format)",
        "licence": "untagged on mirror (unverified) — see E1 script provenance note",
    },
    "wikicontradict": {
        "source": "ibm-research/Wikipedia_contradict_benchmark (HF; via arXiv:2406.13805 ibm.biz link)",
        "licence": "MIT (verified on dataset card 2026-12-12)",
    },
    "freshqa": {
        "source": "freshllms/freshqa README-linked Google Sheet, sheet 1 export",
        "licence": "Apache-2.0 (repo LICENSE); canonical sheet unconfirmed",
    },
    "auxiliary": {
        "source": (
            "HF mirrors copenlu/fever_gold_evidence, lucadiliello/hotpotqa, "
            "NQ-open (unaudited)"
        ),
        "licence": "unverified",
    },
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> int:
    datasets = {}
    for ds_dir in sorted(p for p in DATA.iterdir() if p.is_dir()):
        files = []
        for path in sorted(ds_dir.rglob("*")):
            if path.is_file():
                files.append(
                    {
                        "path": str(path.relative_to(DATA)),
                        "bytes": path.stat().st_size,
                        "sha256": sha256_file(path),
                    }
                )
        datasets[ds_dir.name] = {
            **PROVENANCE.get(ds_dir.name, {"source": "unknown", "licence": "unknown"}),
            "n_files": len(files),
            "total_bytes": sum(f["bytes"] for f in files),
            "files": files,
        }
    out = {
        "manifest_version": "1.0",
        "generated_at": datetime.now(UTC).isoformat(),
        "data_root": "experiments/data (gitignored; this manifest is the versioned record)",
        "datasets": datasets,
    }
    dest = ROOT / "results" / "dataset-freeze-manifest.json"
    dest.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    for name, ds in datasets.items():
        print(f"{name}: {ds['n_files']} files, {ds['total_bytes']} bytes")
    print(f"wrote {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
