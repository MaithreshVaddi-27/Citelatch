# P05 — Ablations & statistical evaluation · Model: GPT-6.3 Astra

CRAFT: Context=E6 design + statistics.py · Role=statistician · Action=single-factor ablations+tamper study · Format=stats artifacts · Target=Gate-5 evidence.

TOON:
objective: E6 (a)-(f) single-factor on frozen E2 subset + (g) tamper-injection catch-rate/FP; recovery 0/1/2 sweep; paired bootstrap B=10k + Holm artifacts + effect sizes (OR/Cohen's h) + power analysis.
allowed: [experiments/scripts/*scoring*.py, arm presets, experiments/results/<ablation-dirs>/, apps/api/tests/eval/]
prohibited: [multi-factor arms, post-hoc direction flips as primary, deleting null results]
deps: [P04]
acceptance: [each arm differs by one factor (preset diff shown), Holm artifact per family on disk, nulls reported as nulls]
verification: [scorer rerun from raw reproduces tables, `pytest tests/eval/ -q --no-cov`]
deliverables: [ablation raw+stats artifacts, claim-map update draft, execution-log entry]
stop: [P04 outputs missing/incomplete — do not ablate fragments]
