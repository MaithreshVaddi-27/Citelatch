# P11 — Manuscript & artifact preparation · Model: GPT-6.3 Astra (Sol drafts tables)

CRAFT: Context=`journal-target-assessment.md` + `docs/research-paper/main.tex` · Role=author · Action=venue-formatted paper · Format=LaTeX+release dir · Target=submittable package.

TOON:
objective: Rewrite main.tex for KBS (or Q1 venue): measurement-primary framing, Ge-differentiation, artifact-traced numbers only, verified refs; versioned release freeze at submission commit.
allowed: [docs/research-paper/main.tex, figs/, REMAINING_WORK.md, release dir docs/research-readiness/releases/<commit>/]
prohibited: [any number without artifact, negated AUROC as primary, "decoupled" without qualifier, unverified ESWA APC/citation invention]
deps: [P10 GO (journal) or GO-WORKSHOP-ONLY (workshop format), Q1]
acceptance: [compile clean, every number traced, refs verified line-by-line, freeze dirty:false @submission commit, limitations state E5/official-ALCE status honestly]
verification: [LaTeX build, number-trace grep vs artifacts, reference DOI/URL check]
deliverables: [submission PDF+source, release manifest, execution-log entry]
stop: [P10 NO-GO — stop; workshop-only GO — use workshop format/length]
